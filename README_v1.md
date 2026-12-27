# 小鸟眼中的世界

大理玉洱路，苍山门，初冬。一只小鸟的 108 秒，一个镜头到底，首尾相接，可以无限循环。

画面由自写的 C++ 光线追踪器逐帧渲染，声音由 Python 合成。没有用视频、录音或生成式图像。唯一的现成图像素材是墙面、树皮、石板等表面的 CC0 扫描贴图。

## 时间线

| 秒 | 发生了什么 |
|---|---|
| 0–12 | 逆光的叶子就在眼前。微风把它掀开，露出整条金色的街。小鸟左右看，叶子落了 |
| 13–26 | 起飞，在树冠间穿梭，中途停一下，望向太阳 |
| 27–41 | 俯冲到街面，绕过骑车的人，擦过灯笼和扎染布，看见自己的影子掠过白墙，落在墙头 |
| 43–58 | 又看见那片叶子，时间慢下来。戴红帽的孩子也在伸手够它 |
| 57–66 | 风从苍山门来，一街落叶立起来，成了一道浪 |
| 66–73 | 冲出树冠。几乎无声，只剩太阳和零星的叶子 |
| 73–96 | 回头：玉洱路、苍山门、城墙、雪线和玉带云；向北是三塔，向东是洱海 |
| 97–108 | 落回那根树枝，叶子回来，盖住视野，回到第 0 秒 |

## 目录

- `src/core.h` 数学、噪声、太阳方位（`SUN_AZ`、`SUN_EL`）
- `src/plants.h` 银杏叶与银杏树的生长
- `src/build.h` 白族民居、照壁、苍山门、城墙、三塔
- `src/people.h` 行人、骑车人、孩子
- `src/world.h` 街道布置、风、落叶、叶浪、红嘴鸥
- `src/mats.h` 材质
- `src/flight.h` **飞行、视线、焦点、曝光、时间快慢，全片的「导演台」**
- `src/render.h`、`src/film.cpp` 渲染器与主程序
- `src/bakefar.cpp` 苍山、洱海、天空与云的远景烘焙
- `tools/sound.py` 全部声音；振翅、风声、爪声由 `out/flight.csv` 驱动，与画面同步
- `tools/finish.py` 时间稳定、调色、颗粒、编码
- `tools/contact.py`、`tools/crops.py`、`tools/flicker.py`、`tools/listen.py` 看片与检查用
- `tools/diffflight.py` 比较改动前后的 `flight.csv`，列出需要重渲的帧

## 重新制作

需要 Linux、支持 AVX2 的 CPU、g++、ffmpeg、Python 3（numpy、scipy、opencv-python、Pillow），以及 Embree 4.4 和 Open Image Denoise 2.3.3。用环境变量 `EMB`、`OI` 指向这两个库的目录。

```bash
export EMB=/path/to/embree OI=/path/to/oidn
for f in film bakefar dumpcam; do ./build.sh src/$f.cpp; done
./bin/bakefar 8192 60 4
./render.sh out/final
./bin/dumpcam
python3 tools/sound.py out/sound.wav
python3 tools/finish.py out/final out/film.mp4 --w 1920 --sound out/sound.wav
```

`render.sh` 以 1280×720 由粗到细渲染，已有的帧会跳过，随时可以停下再继续；想重渲某一段，删掉对应的 `.rgb16f` 再运行即可。`finish.py` 把画面放大到 1920×1080。改动几何或太阳后，先删掉 `assets/probes.bin`，它会自动重算。

只看某几个时刻：

```bash
FRAMES=7,38.6,57.5,76.5 ./bin/film out/test 960 540 8 0 0
```

检查飞行路线有没有撞上东西：

```bash
CHECK=1 ./bin/film out/check 480 270 1 0 2591 1
```

## 想改的话

- **飞行路线**：`flight.h` 里的 `K(时间, x, y, 离地高度)`。x 向东，苍山门在 x = −118；y 向北
- **看哪里**：`Z(时间, 方式, 目标, 转头用时)`
- **那片叶子**：`L(时间, x, y, 离地高度)`
- **叶浪**：`world.h` 里的 `waveN`（叶子数量）、`waveT`、`waveV2`
- **调色**：`tools/view.py` 里的 `tm()`

## 真实与虚构

- 地形来自 SRTM 实测高程。苍山 2300 米以上的部分抬高了约 24%，更接近人站在古城里仰望的感受，不是测绘比例。
- 白墙、彩绘檐口、扎染、刷白的树干、苍山门、城墙、三塔方位、冬季的红嘴鸥，依据真实资料。
- 店铺、招牌、行人和每一棵树的位置是创作，不对应现实中的具体店家或个人。
- 树冠比实际更密，风里的落叶远多于日常。

## 素材与授权

- 贴图：[Poly Haven](https://polyhaven.com)，CC0
- 高程：SRTM，经 AWS Terrain Tiles 公开数据集取得
- 招牌字体：马善政楷书、站酷小薇、志莽行书，SIL Open Font License
- 声音与音乐：全部由 `tools/sound.py` 合成，无采样
