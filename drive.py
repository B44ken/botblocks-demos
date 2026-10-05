from botblocks import *

duckie = Robot().load('public/duckiebot')
keys = Keyboard()

@duckie.loop
def _(bot, env):
    forward = .7 if 'w' in keys else -.7 if 's' in keys else 0
    turn = .3 if 'd' in keys else -.3 if 'a' in keys else 0
    bot['drive'].power(forward, turn)

MujocoEnv([Plane(), Box(pos=[0.2, 0, 0], size=0.06), duckie, keys]).start()
