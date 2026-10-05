from botblocks import *
import time

so101 = Robot().load('public/so101')
things = [so101, Plane(), Box(pos=[0.22, -0.1, 0], size=0.03)]

@so101.loop
def _(bot, env):
    bot['jaw'].target(1)
    bot['arm'].lineto([0.2, -0.1, 0.06], aim=[0, 0, -1])
    bot['arm'].lineto([0.2, -0.1, 0.02], aim=[0, 0, -1])
    bot['jaw'].target(0)
    time.sleep(0.5)

    bot['arm'].lineto([0.2, 0.1, 0.06], aim=[0, 0, -1])
    bot['arm'].lineto([0.2, 0.1, 0.02], aim=[0, 0, -1])
    bot['jaw'].target(1)
    time.sleep(0.5)
    # then back...

MujocoEnv(things).start()
