# botblocks demos

python scripts for [botblocks.dev/docs/demos](https://botblocks.dev/docs/demos). follow the [cli setup](https://botblocks.dev/docs/cli), then:

```bash
git clone https://github.com/B44ken/botblocks-demos
cd botblocks-demos
botblocks run teleop.py
```

- ([teleop.py](teleop.py)) keyboard control of two so101 arms
- ([drive.py](drive.py)) keyboard control of a duckiebot
- ([train.py](train.py)) furuta pendulum reinforcement learning
  - requires `botblocks login`; saves to your `~/my-project`, so create that first or change `save=`
- ([walk.py](walk.py)) microduck with a pretrained walking policy
