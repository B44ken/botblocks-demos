from botblocks import *
import math, time

furuta = Robot('public/furuta')

@furuta.loop
def reward(bot, env):
    env.reward(-math.cos(bot['encoder'].read()))

gym = GymEnv([Plane(), furuta], subsys=[furuta])
gym.train(n=32, save='my-project/furuta')
