from botblocks import Keyboard, MujocoEnv, OnnxInference, Plane, Robot
import time

# pollen's exported ppo policy; joint zero is already rebased to home by the importer.
policy = OnnxInference('public/microduck.onnx', pred_len=14, inp_len=61)
duck = Robot('public/microduck')
keys = Keyboard()
metadata = policy.session.get_modelmeta().custom_metadata_map
servos = [duck[name] for name in metadata['joint_names'].split(',')]
scale = float(metadata['action_scale'])

env = MujocoEnv([Plane(), duck, keys], timestep=.005).start(wait=False, loop=False)
env.drive()
env.step_sim(0)
env.reset(wait=True)
resets = env.resets
print('w/s: forward/back · a/d: steer while walking · q/e: sidestep · release: stop · r: reset', flush=True)

while True:
    started = time.monotonic()
    if 'r' in keys.new_down():
        env.reset(wait=True)
    if env.resets != resets:
        policy.prev.fill(0)
        resets = env.resets

    forward = .4 * (('w' in keys) - ('s' in keys))
    sideways = .3 * (('q' in keys) - ('e' in keys))
    turn = 1.0 * (('a' in keys) - ('d' in keys))
    obs = [*duck['imu'].ang_vel(), *duck['imu'].gravity(),
           *[s.read() for s in servos], *[s.velocity() for s in servos],
           *policy.prev, forward, sideways, turn, *([0.] * 10)]
    action = policy.predict(obs)
    # one policy evaluation per 20 ms of simulation; apply all targets together.
    env.step_sim(4, ctrl=[[f'{duck.id}/{s.name}', scale * a] for s, a in zip(servos, action)])
    time.sleep(max(0., .02 - (time.monotonic() - started)))
