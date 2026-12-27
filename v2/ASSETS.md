# 素材清单

其中一小部分已经随仓库保存：建筑与道路数据、高程、招牌贴图、用到的录音、配乐、字体。其余没有放进仓库。`assets.json` 逐个列出路径、大小；下载来的还有 sha256 校验值。
**重建步骤没有从零完整走过一遍**，个别环节可能要手动补。

## 能重新下载（5.42 GB）

| 大小 | 文件数 | 是什么 | 怎么取回 |
|---|---|---|---|
| 3529 MB | 526 | Poly Haven，CC0 | tools/ph.py |
| 780 MB | 162 | Objaverse 目录，只在找模型时用 | tools/obja.py |
| 493 MB | 52 | Objaverse / Sketchfab，CC BY 4.0，逐件见 CREDITS.md | tools/oget.py |
| 313 MB | 3 | Copernicus Sentinel-2 L2A | tools/s2.py |
| 89 MB | 27 | Freesound，CC0，编号即文件名 | tools/freesound.py |
| 84 MB | 2 | Copernicus DEM GLO-30 | 脚本没有记下载地址，按文件名可从官方公开桶取 |
| 82 MB | 8 | Scott Buckley，CC BY 4.0，scottbuckley.com.au | 手动下载 |
| 27 MB | 6 | Overture Maps，ODbL | tools/overture.py |
| 17 MB | 3 | Google Fonts，OFL | 手动下载 |
| 11 MB | 9 | OpenStreetMap 原始导出，ODbL | 现在的脚本不用它；含绘图者用户名，不随仓库分发 |

## 能用脚本重新生成（14.34 GB）

| 大小 | 文件数 | 是什么 | 怎么取回 |
|---|---|---|---|
| 7493 MB | 195 | 由 Microsoft Rocketbox（MIT）算出 | tools/bake_people.py、bake_more.py |
| 2712 MB | 388 | 布料模拟的缓存 | scene/dye.py |
| 1847 MB | 4 | 自己生成的植物 | scene/assets.py、ginkgo2.py、trees2.py、trees3.py |
| 1168 MB | 38 | 由录音解码、混音得到 | tools/sound3.py |
| 664 MB | 33 | 由上面的地理数据算出，或自己画的贴图 | tools/dem.py、ground.py、infill.py 等 |
| 394 MB | 1 | 旧版银杏，现在的镜头已不用 | scene/ginkgo2.py 的早期版本 |
| 58 MB | 36 | 贴图的缩小版，渲染时自动生成 | scene/lib.py |
| 0 MB | 2 | 署名清单 | tools/oget.py、freesound.py |
