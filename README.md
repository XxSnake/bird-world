# 小鸟眼中的世界

云南大理，玉洱路，苍山门，初冬。观众就是那只小鸟。

一部全部由计算机渲染的短片：地形、道路、建筑轮廓来自公开测绘数据，场景由 Python 脚本搭建，用 Blender 的 Cycles 光线追踪逐帧渲染。没有混入实拍视频，也没有使用生成式图像。

> **进行中。** 第三版（约 2 分钟，4K 成片）正在制作，仓库随阶段更新。画面里还没完成或没通过盲审的部分，说明文档里会如实写明。

| 版本 | 说明 | 文档 |
|---|---|---|
| 第一版 | 自写 C++ 光线追踪器，一镜到底 | [README_v1.md](README_v1.md)，代码在 `src/` |
| 第二、三版 | 实测地理数据 + Cycles，写实质感 | [v2/README.md](v2/README.md)，代码在 `v2/` |

## 从哪里看起

- `v2/scene/`：每个镜头一个脚本，`ascent.py` 是结尾长镜头，`film.py` 是镜头总表
- `v2/tools/`：渲染队列、显影（`camera.py`）、体积雾（`fog.py`、`mist.py`）、剪辑、声音、盲审
- `v2/film/edit*.json`：剪辑表；`v2/looks.json`：每个镜头的显影参数
- `v2/blind/log.jsonl`：全部盲审记录，没通过的轮次也在里面

## 仓库里没有什么

- **大部分素材**（约 20 GB，只随仓库带了约 0.1 GB 小而难找的：建筑道路数据、高程、录音、配乐、字体）：约 5 GB 能从公开来源重新下载，约 14 GB 由脚本从它们生成。清单、来源和校验值见 [v2/ASSETS.md](v2/ASSETS.md)，署名见 [v2/CREDITS.md](v2/CREDITS.md)
- **成片与渲染帧**：单个文件超过 GitHub 限制
- **盲审对照用的真实视频**：不属于本项目，也涉及路人肖像，不分发

因此克隆之后不能直接渲染，要先补齐素材。脚本里的路径按 `/home/user/bird-world` 写死，换位置要一起改。

## 数据来源

© OpenStreetMap contributors（ODbL）、Overture Maps、Copernicus DEM、Copernicus Sentinel-2；模型与贴图作者见署名清单。
