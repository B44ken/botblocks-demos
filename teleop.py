from botblocks import *

keys = KeyboardCounter(init=[0, -0.7, 0.9, 0, 0, 0],
                       pairs=['qa', 'ws', 'ed', 'rf', 'tg', 'yh'])
left = Robot(pos=[-0.4, 0, 0]).load('public/so101')
right = Robot(pos=[0.4, 0, 0], rot=[0, 0, 3.141]).load('public/so101')

@left.loop
def drive(_, env):
    pose = keys.get_axes()
    for bot in [left, right]:
        bot['arm'].target_all(pose[:-1])
        bot['jaw'].target(pose[-1])

ViewerEnv([Plane(), left, right, keys]).start()
