from botblocks import *
import math

furuta = Robot('/users/b4/public/furuta')

@furuta.loop
def reward(bot, env):
    env.reward(-math.cos(bot['encoder'].read()))

GymEnv([Plane(), furuta], subsys=[furuta]).train(n=32, save='~/my-project/furuta')
