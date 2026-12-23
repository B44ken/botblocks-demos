from botblocks import *

duck = Robot('/users/b4/public/microduck')
policy = OnnxInference('/users/b4/public/microduck.onnx', pred_len=14, inp_len=61)
keys = Keyboard()

trained = policy.session.get_modelmeta().custom_metadata_map
servos = [duck[name] for name in trained['joint_names'].split(',')]
scale = float(trained['action_scale'])

@duck.loop(0.02)
def walk(bot, env):
    if 'r' in keys.new_down(): env.reset(wait=True)
    command = [0.4 * (('w' in keys) - ('s' in keys)),   # forward
               0.3 * (('q' in keys) - ('e' in keys)),   # sideways
               1.0 * (('a' in keys) - ('d' in keys))]   # turn

    seen = [*bot['imu'].ang_vel(), *bot['imu'].gravity(),
            *[s.read() for s in servos], *[s.velocity() for s in servos]]
    # the model's last ten inputs are head and body poses, left at zero
    for servo, angle in zip(servos, policy.predict([*seen, *policy.prev, *command])):
        servo.target(scale * angle)

print('w/s: forward, back · a/d: turn · q/e: sidestep · r: reset', flush=True)
MujocoEnv([Plane(), duck, keys]).start()
