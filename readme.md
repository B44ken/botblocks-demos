# botblocks demos

python scripts for [botblocks.dev/docs/demos](https://botblocks.dev/docs/demos). follow the [cli setup](https://botblocks.dev/docs/cli), then:

```bash
git clone https://github.com/B44ken/botblocks-demos
cd botblocks-demos
botblocks run pickup.py
```

- ([pickup.py](pickup.py)) so101 arm moves a cube
- ([teleop.py](teleop.py)) keyboard control of two so101 arms
- ([drive.py](drive.py)) keyboard control of a duckiebot
- ([train.py](train.py)) furuta pendulum reinforcement learning
  - requires `botblocks login`, change `my-project/furuta` to something unique
- ([walk.py](walk.py)) microduck with a pretrained walking policy
- ([navigate.py](navigate.py)) camera-only duckiebot navigation training
  - follow the [training and replay commands](https://botblocks.dev/docs/demos#navigate)
