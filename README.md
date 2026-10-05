# botblocks demos

python scripts for [botblocks.dev/docs/demos](https://botblocks.dev/docs/demos).

follow the [cli setup](https://botblocks.dev/docs/cli), then:

```sh
git clone https://github.com/B44ken/botblocks-demos.git
cd botblocks-demos
botblocks run pickup.py
```

| script | demo |
| --- | --- |
| [pickup.py](pickup.py) | so101 arm moves a cube |
| [teleop.py](teleop.py) | keyboard control of two so101 arms |
| [drive.py](drive.py) | keyboard control of a duckiebot |
| [train.py](train.py) | furuta pendulum reinforcement learning |
| [walk.py](walk.py) | microduck with a pretrained walking policy |
| [navigate.py](navigate.py) | camera-only duckiebot navigation training |

click outside the workspace editor before using keyboard controls. training needs a project you own and `botblocks login`; change `my-project/furuta` in `train.py` before running it. for `navigate.py`, install chrome/chromium and follow the [training and replay commands](https://botblocks.dev/docs/demos#navigate).
