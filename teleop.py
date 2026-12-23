from botblocks import *

keys = KeyboardCounter(pairs=['qa', 'ws', 'ed', 'rf', 'tg', 'yh'],
                       init=[0, -0.7, 0.9, 0, 0, 0])
left = Robot('/users/b4/public/so101', pos=[-0.4, 0, 0])
right = Robot('/users/b4/public/so101', pos=[0.4, 0, 0], rot=[0, 0, 3.141])

@left.loop
def drive(_, env):
    *pose, jaw = keys.get_axes()
    for bot in (left, right):
        bot['arm'].target_all(pose)
        bot['jaw'].target(jaw)

ViewerEnv([Plane(), left, right, keys]).start()
