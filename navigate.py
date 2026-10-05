"""camera-only rover navigation: train ppo, then replay its saved policy."""
import os
import time
from io import BytesIO

import gymnasium as gym
import numpy as np
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecFrameStack, VecTransposeImage
from botblocks import Box, MujocoEnv, Plane, Robot, save_policy
from botblocks.rl.metrics import HostMetrics
from botblocks.wire import get, host


class RoverNavigation(gym.Env):
    # torque commands, including forward arcs and reverse; the policy sees no odometry.
    motors = np.array([[.22, .22], [0., .5], [.5, 0.], [-.5, .5], [.5, -.5], [-.2, -.2]])

    def __init__(self, course=True):
        self.course = course
        self.observation_space = gym.spaces.Box(0, 255, (64, 64, 3), np.uint8)
        self.action_space = gym.spaces.Discrete(len(self.motors))
        self.bot = Robot('public/duckiebot')
        # the stock 0.03 nm wheels cannot turn against this model's rear chassis contact.
        for name in ('left', 'right'):
            self.bot[name].gear = .12
        self.camera = self.bot['camera']
        self.camera.w = self.camera.h = 64
        self.camera.fps = 0  # every simulation step needs a fresh frame
        self.markers = [Box(pos=[-3, i, 0], size=.16, color=c)
                        for i, c in enumerate(['#ff3020', '#ffcc00', '#2080ff'])]
        self.obstacle = Box(pos=[.85, 0, 0], size=.3, color='#303840')
        self.sim = MujocoEnv([Plane(color='#778899'), self.bot, self.obstacle, *self.markers])
        self.started = False

    def image(self):
        return np.asarray(self.camera.snap_img(), dtype=np.uint8)

    def distance(self):
        return float(np.linalg.norm(np.asarray(self.bot.pose.pos[:2]) - self.goals[self.goal]))

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if not self.started:
            self.sim.start(wait=False, loop=False)
            self.sim.drive()
            self.sim.step_sim(0)
            self.started = True
        self.sim.reset(wait=True)
        self.goal = self.t = 0
        side = self.np_random.choice([-1, 1])
        if self.course:
            self.goals = np.array([[.5, side * .35], [1.15, side * .35], [1.7, 0.]])
            self.obstacle.set_pos([.85, 0, .15])
        else:
            self.goals = np.array([[self.np_random.uniform(.45, .75), self.np_random.uniform(-.25, .25)]])
            self.obstacle.set_pos([-3, -3, .15])
        self.color = int(self.np_random.integers(3)) if not self.course else 0
        self.bot.set_pose([0, 0, .034], [0, 0, self.np_random.uniform(-.15, .15)])
        for i, marker in enumerate(self.markers):
            marker.set_pos([*self.goals[0], .08] if i == self.color else [-3, i, .08])
        self.sim.step_sim(40, ctrl=[[f'{self.bot.id}/{n}', 0.] for n in ('left', 'right')])
        self.previous_distance = self.distance()
        return self.image(), {}

    def step(self, action):
        self.sim.step_sim(20, ctrl=[[f'{self.bot.id}/{n}', float(v)]
                                   for n, v in zip(('left', 'right'), self.motors[int(action)])])
        self.t += 1
        distance = self.distance()
        reward = 10 * (self.previous_distance - distance) - .01
        self.previous_distance = distance
        xy = np.asarray(self.bot.pose.pos[:2])
        collision = self.course and bool(np.all(np.abs(xy - [.85, 0]) < .25))
        outside = bool(np.any(np.abs(xy) > 3))
        success = False
        if collision or outside:
            reward -= 5
        elif distance < .24:
            reward += 5
            self.markers[self.color].set_pos([-3, self.color, .08])
            self.goal += 1
            success = self.goal == len(self.goals)
            if not success:
                self.color = self.goal
                self.markers[self.color].set_pos([*self.goals[self.goal], .08])
                self.previous_distance = self.distance()
            self.sim.step_sim(0)
        info = {'is_success': success, 'waypoints': self.goal, 'collision': collision}
        return self.image(), float(reward), success or collision or outside, self.t >= 300, info

    def close(self):
        self.sim._client.ws.close()


def vector_env(env):
    return VecFrameStack(VecTransposeImage(DummyVecEnv([lambda: Monitor(env)])), n_stack=4)


def evaluate(model, env, episodes=10):
    results = []
    for seed in range(1000, 1000 + episodes):
        env.seed(seed)
        obs = env.reset()
        done = [False]
        while not done[0]:
            action, _ = model.predict(obs, deterministic=True)
            obs, _, done, info = env.step(action)
        results.append(info[0])
    return {'success_rate': np.mean([r['is_success'] for r in results]),
            'waypoints': np.mean([r['waypoints'] for r in results]),
            'collision_rate': np.mean([r['collision'] for r in results])}


def main():
    torch.set_num_threads(2)
    mode = os.getenv('ROVER_MODE', 'replay')
    path = os.environ['ROVER_POLICY'] if mode == 'train' else os.getenv('ROVER_POLICY')
    steps = int(os.getenv('ROVER_STEPS', '50000'))
    rover = RoverNavigation(course=mode != 'train')
    env = vector_env(rover)
    try:
        if mode == 'train':
            model = PPO('CnnPolicy', env, seed=7, device='cpu', verbose=1,
                        learning_rate=3e-4, n_steps=512, batch_size=128, n_epochs=4,
                        ent_coef=.01, policy_kwargs={'features_extractor_kwargs': {'features_dim': 128},
                                                    'net_arch': [64]})
            model.learn(total_timesteps=steps // 3, callback=HostMetrics())
            rover.course = True
            model.set_env(env)  # start the course with a fresh episode and image stack
            model.learn(total_timesteps=steps - steps // 3, reset_num_timesteps=False, callback=HostMetrics())
            save_policy(model, path)
        else:
            url = f'{host}/api/asset/{path.removesuffix(".zip")}.zip' if path else f'{host}/demos/navigate.zip'
            model = PPO.load(BytesIO(get(url)), env=env, device='cpu')
        print('held-out evaluation', evaluate(model, env), flush=True)
        if mode == 'eval':
            return
        obs = env.reset()
        while True:
            started = time.monotonic()
            action, _ = model.predict(obs, deterministic=True)
            obs, _, done, info = env.step(action)
            if done[0]:
                print('episode', info[0]['waypoints'], 'waypoints; success:', info[0]['is_success'], flush=True)
            time.sleep(max(0., .1 - (time.monotonic() - started)))
    finally:
        env.close()


if __name__ == '__main__':
    main()
