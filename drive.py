from botblocks import *

duckie = Robot('/users/b4/public/duckiebot')
keys = Keyboard()

@duckie.loop
def drive(bot, env):
    forward = 0.7 * (('w' in keys) - ('s' in keys))
    turn = 0.3 * (('d' in keys) - ('a' in keys))
    bot['drive'].power(forward, turn)

MujocoEnv([Plane(), Box(pos=[0.2, 0, 0], size=0.06), duckie, keys]).start()
