# 洛阳市第二高级中学丰李校区 · 工程源码

## 先生成可双击打开的漫游

解压整个 `LY2-source`，在含本说明的目录打开终端。包内附有适用于 Linux x86-64 的 Node.js 22 和构建依赖，执行下列命令即可离线打包。macOS 请先装 Node.js 22。

```bash
bash rebuild.sh
```

Windows x64 装好 Node.js 22 后在 PowerShell 执行 `node rebuild.cjs`。其他平台可安装 Node.js 22 后运行 `npm ci` 和 `node rebuild.cjs`。如系统丢失执行权限，可先给所用的 Node.js 和 esbuild 文件加执行权限。

输出为 `delivery/自由漫游.html`，场景、贴图、照明、环境音、风场和水流都在这一个文件中。生成页面只用 CPU。打开页面需支持 WebGL 2 的浏览器。

这版有 **111 个视点，其中 101 个可步行到达**。按 M 看地图，按 E 操作物件。按 Y 可选 12 种天气、0 到 17 级风、来风方向和阵风。按 U 打开洛阳日照面板，选择日期和北京时间，逐分钟拖动或播放到日落。按 I 可调摄影和对焦。窗边与室内灯具共同影响室内亮度，灯具亮度和开关时段依场景设定。

## 目录与修改入口

| 要改的内容 | 文件 |
| --- | --- |
| 校园建筑、教室、家具、道具和机位 | `src/model/build.py` 调用各分区，`src/model/geom.py` 定义构件 |
| 材质、招牌、室内灯具、光照与树木 | `src/bake`、`assets`、`maps` |
| 漫游、物件操作、运动和课堂 | `src/client/main.js`、`render.js`、`physics.js` 及各功能模块 |
| 风向、阵风、雨雪和日照 | `src/weather`、`src/client/airfield.mjs`、`weather.js`、`window_rain.js`、`snowcover.js`、`sunclock.js` |
| 喷泉、水滴、实验台和洗手池 | `src/fluid`、`src/client/hydro.js`、`basin.js`、`tapflow.js`、`tapwater.js` |
| 漫游资源与静态场景 | `web/assets`、`dist` 下的 `scene.gz`、`cycles.bin`、`views.json`、`labels.png` 和光照文件 |
| 可编辑喷泉 | `src/bake/edition_water.py`、`src/bake/free_surface.py`、`cfd/meshes`、`cfd/drop` |
| 图集、入口、天气卡和全景 | `src/atlas`、`src/portal`、`assets/portal`、`gallery.py` |
| 电影、配乐和环境声 | `src/film`、`实时运镜`、`film/edits.json`、`film/audio` 和 `cinema.sh` |
| 照片对位、建模依据和推定范围 | `src/portal/markers.json`、`credits.json` 及各机位的 `note` |

场景使用米。平面原点在北门中轴，朝校内为 +Y，朝运动场为 +X，上方为 +Z。开间与陈设参考公开图像、总平面和设备清单。部分房间的楼层、位置和照片看不到的细节按用途推定。

`manifest.json` 记录场景版本、视点、资源名、文件大小、喷流、风向和水景快照。只改按键、界面或实时着色器时，改完 `src/client` 再运行 `bash rebuild.sh` 即可。

## 准备建模和媒体处理环境

以下示例采用 Ubuntu x86-64、Python 3.12 和带 OpenMP 的 g++。使用已有的 Python 环境或按下列命令安装。首次安装 Python 依赖需要软件源或本地 wheel 缓存。以后在新的终端中进入工程根目录执行 `source ./env` 即可使用这个环境。

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
source ./env
```

## 从几何重新计算光照

```bash
bash remodel.sh
```

生成 `delivery/自由漫游-重算.html`，模型、光照和文字图集保存在 `build/new`。`model.json` 可检查各构件。脚本依据障碍物、楼梯和门更新 `src/client/navigation.js` 的步行路径。

- 所有阶段都在 CPU 上完成。用 `NCPU=9 bash remodel.sh` 指定线程数。
- 默认采样间距系数为 1.136，每点采 204 条光线，单独计算灯具可见性和 6 次漫反射。若扩建后触及 24 位表面索引上限，可略增 `PITCH`，例如 `PITCH=1.22 bash remodel.sh`。
- 用新模型重打包可执行 `PROD=build/new bash rebuild.sh delivery/新漫游.html`。后续若都使用新模型，在当前终端执行 `export PROD=build/new`。
- 通用材质和树冠网格分别由 `python src/bake/materials.py`、`python src/bake/plants.py` 生成。实时材质和树枝对应 `python src/bake/webtex.py` 和 `python src/bake/realplants.py`。
- 典型物理操作检查可执行 `bash src/tests/check.sh`。浏览器测试还需安装 Chromium 及其系统依赖。

## 喷泉、风场和降水

```bash
python flow_data.py
```

这一步在 CPU 上把 `air.gz` 拆成风向网格，把 `hydro.gz` 还原为低、中、高三组轨迹，从 `cfd/impacts` 的液气分界面剖面重建雨滴撞水的查找表。程序使用原编码器重新生成数据，在 `build/flow` 逐项核对。最后检查 212 号水景所用的 19 份文件。只检查快照可执行 `python water_snapshot.py`。

- **喷泉的原始模拟**使用 DualSPHysics 6 对低、中、高三档分别求解。初始粒子间距为 2.5 毫米，每秒输出 96 组状态。三个高度档的设计水头为 0.63、0.82 和 1.35 米。九个位置中四角为低档，四边中点为中档，中心为高档。口径、水压和水深依据画面估算。
- **互动喷泉**从每档模拟中提取 4096 条完整轨迹。`cfd/tracks` 内有三份独立数组。网页轨迹按 48 Hz 存放，位置量化步长为 0.05 毫米，叠加局部风、开关过渡、池面波动和飞沫。量化步长只表示数值存储精度。
- **校园风场**在首页的“风向地图”和三维漫游中共用同一份数据。有 16 个来风方向和 9 层高度，漫游时在相邻方向之间插值。风级按开阔地 10 米高处的参考风速换算。室内通风未单独求解。安装 CUDA 开发工具后，可执行 `DEVICE=0 bash wind.sh` 对当前校园模型重算。脚本使用约 0.8 米的求解网格并更新 `web/assets/air.gz`。改变建筑或网格后请换用新的 `OUT_WIND` 目录。
- **雨滴落水**的液面剖面和计算参数见 `cfd/impacts`、`cfd/crowns.json`。重算时用 Basilisk 的 `qcc`，参考 `src/fluid/impact.c`、`micro.sh`、`refine_impact.sh` 和 `capillary.sh`。

### 单独重算喷头的粒子序列

`cfd/low/Jet_Def.xml`、`cfd/medium/Jet_Def.xml` 和 `cfd/high/Jet_Def.xml` 保存三档原始配置。更改参数可用 `src/fluid/gencase.py` 生成新配置。以下示例使用中档的已有配置，需另装 GenCase 和 DualSPHysics，设置其 PATH 及动态库路径。

```bash
mkdir -p build/medium
cp cfd/medium/Jet_Def.xml build/medium/
(cd build/medium && GenCase_linux64 Jet_Def Jet && DualSPHysics6.0_linux64 Jet sim -gpu:0 -sv:binx,info)
python src/fluid/tracks.py build/medium -o build/medium.npy
```

重建逐帧自由液面可先用 `bash src/fluid/compile.sh` 编译网格模块。`pinch.py`、`mesh.py`、`spray.py` 与 `pond.py` 分别处理飞滴分离、喷流表面、空中飞滴及池面波动。`portrait.sh` 和 `establish.sh` 记录片中喷泉的时段、喷口相位与风速，需要提前准备求解序列及中间缓存。工程保留可编辑快照和实时回放所需的全部水流数据。完整粒子序列和高精度逐帧网格体积大，重算连续慢镜时另行生成。

## Blender 场景与可编辑水景

交付目录的 `工程/丰李校区.blend` 可直接打开。选择 `cam.spring` 观察北门喷泉。在“06 · 迎宾广场水景”集合中搜索“水动力”，可分别编辑反射池、九股水柱和九组飞滴。飞滴点云保存速度和半径，池面的 `bubbles` 属性控制白沫。

**将第 212 号快照装入已有的校园工程**，请在源码根目录用 Blender 5.3.1 执行下列命令。把 `旧工程.blend` 换成要读取的本项目场景路径。

```bash
SAVE=校园水景.blend blender -b 旧工程.blend --python-exit-code 20 --python src/bake/edition_water.py
```

脚本默认读取 `cfd/meshes/portrait/pond/0212.npz`，按各喷口相位加载相应的 9 个 `.bin` 和 9 个 `.drop`。各喷口的帧号和路径见 `manifest.json` 的 `water`。另存的 `校园水景.blend` 保留这一瞬间的水面，时间线用于切换相机。连续水流可在漫游和短片中观看。

**换角度拍摄连续 84 帧**，请解压交付目录旁的「喷泉慢镜.zip」。在 Blender 中按其中的「使用说明.md」运行脚本即可逐帧观察。解压目录保留拍摄使用的全部喷泉网格、飞滴和池面。如需复用这部分数据重拍原片的两组喷泉镜头，设定 `WATER` 指向解压后的「喷泉慢镜」文件夹。先按下文构建 `build/campus.blend`，随后执行 `WATER=/path/to/喷泉慢镜 bash cinema.sh water`。

**从几何重新生成场景并拍摄**，需另备支持 OptiX 的 NVIDIA GPU。将 `blender` 加入 PATH 后执行下列命令。

```bash
source ./env
mkdir -p build
SAVE=build/campus.blend bash src/render.sh
FILE=build/campus.blend SHOT=class_front,museum PERIOD=day,gold W=1440 H=960 JPG=96 RENDER=renders/photos bash src/render.sh
FILE=build/campus.blend SHOT=class_front,museum PERIOD=day,gold W=2048 PANO=1 JPG=96 RENDER=renders/panos bash src/render.sh
```

`SHOT` 从 `dist/views.json` 选机位。`day`、`gold`、`blue`、`rain` 表示晴昼、斜阳、暮蓝、雨后。上面用小尺寸作预览。正式照片为 5760 × 3840，全景为 8192 × 4096。`GPU=CUDA` 可以切换渲染后端。

另存带相机标记的独立模型时，执行 `EDITION=1 COMPRESS=1 SAVE=build/editable.blend bash src/render.sh`。随后可用上面的水景命令将快照装入新工程。对位照片见 `src/film/fitted.sh`，窗面雨滴和水台近景可查看 `src/bake/pane_wet.py`、`tap_still.py`。

## 重新构建图集、全景和依据页

把交付主目录作为 `--media`，它应包含“校园图集”“全景校园”和电影。若源码解压到交付目录的 `工程/LY2-source`，在源码根目录执行下列命令。

```bash
source ./env
python gallery.py --media ../.. --out delivery
```

脚本从独立全景文件提取 JPEG，重新生成全景页、图集、天气卡和依据页。依据页的水滴纵剖面使用 `cfd/impacts` 中从 0 开始的 7 组界面数据。原始文件每两个点是一段，坐标依次为竖直位置和离轴距离，单位是米。

“校园图集/水景”保存同一时刻的 72 对喷泉画面和水位场。重新打包时会一起带入。高程取自 720 × 525 的水面，每两个格点保留一个，按微米记录。全量操作需要相应磁盘空间。预览部分机位可以加 `--ids gate_drone,gate_wide,class_front`。使用自己渲染的 `renders/photos` 和 `renders/panos` 时，执行 `python gallery.py --preview`。文件名由机位编号和时段组成，例如 `class_front-day.jpg`。自备图集默认按 Cycles 计，混合渲染可通过 `--types` 提供与 `assets/portal/types.json` 同格式的分类表。

入口为 `delivery/打开校园.html`。同级的 `建模依据.html` 显示来源和照片对位。`delivery/全景校园/全景校园.html` 请与旁边的“全景数据”文件夹一起移动。页面中的工程下载链接指向 `delivery/工程`，整套转交时请保留原来的 Blender 场景和源码压缩包。

### 天气和日照对照图

`assets/portal` 带有 12 张天气卡和 222 张日照图。日照图选取教室讲台、窗边和教学楼三个位置，在 6 月 21 日与 12 月 22 日各拍一组。北京时间从 08:00 到 17:00，每 15 分钟一张。更改光影算法后可用支持 Vulkan 的 Chromium 重拍。`TIMES` 是北京时间零点起的分钟数。拍摄页面由开发模式生成，正式漫游请使用 `bash rebuild.sh`。

```bash
source ./env
DEV=1 HTML=build/scene.html node src/client/pack.cjs
HTML=build/scene.html WEATHER_DIR=build/weather node src/portal/scenes.cjs
HTML=build/scene.html PLACES=class_teacher,class_window,teach_match TIMES="$(seq -s, 480 15 1020)" RENDER=build/sun node src/portal/timeplates.cjs
```

## 拍摄与合成短片

《风过丰李》共 58 个镜头、5760 帧、240 秒，每秒 24 帧。影片使用 Cycles 和实时引擎画面。重建时可选一种拍摄方式，或在剪辑表的对应位置混合二者。原始声音素材位于 `film/audio`。混音和编码需要 FFmpeg、ffprobe 及上述 Python 环境。

```bash
bash cinema.sh list
bash cinema.sh audio
```

第一条列出时间线。第二条从音效和配乐分轨生成 `cinema.wav` 与 `location.wav`，分别对应配乐加环境声、仅环境声。`film/edits.json` 和 `film/chapters.json` 保存镜头与章节信息。

### 用实时引擎生成画面

`实时运镜` 已包含拍摄脚本、镜头表和逐帧相机位置。采集需支持 Vulkan 的 Chromium 和 NVIDIA GPU。首次安装可在源码根目录执行 `node node_modules/playwright/cli.js install chromium`。在本机浏览器缓存齐备后，拍摄即可离线进行。

```bash
bash cinema.sh web pack
bash cinema.sh web sample
bash cinema.sh web render
bash cinema.sh web shutter
bash cinema.sh web noon
bash cinema.sh web inside
```

前四步分别打包拍摄页面、抽帧、渲染完整序列和生成七个短曝光镜头。完整帧在 `build/webcine/frames`，额外的 600 帧在 `build/webcine/shutter`。后两步生成 12 月 22 日上午 09:50 至下午 15:33 的教室延时，以及观摩室、三彩和沙盘特写。详见 `实时运镜/README.md`。

### 用 Cycles 拍摄

`bash cinema.sh sample` 使用上文的 `build/campus.blend`，拍摄实验台水流和窗面雨滴各三张预览，写入 `film/preview`。`bash cinema.sh render` 依次拍摄三组镜头。镜头设计和时间表位于 `src/film/sequence.py`、`insert.py`、`flight.py`，微距水流和雨滴见 `wetcut.py` 和 `wetcut.mjs`。电影使用连续更新的水面。普通重渲采用程序水景，精细慢镜需要连续流体缓存，包内第 212 号快照供静帧与模型编辑。

### 调色、字幕和输出

```bash
bash cinema.sh proofs 111 2110 5698
bash cinema.sh encode
```

`src/film/master.py` 按完整镜头选取图片，优先采用 `build/webcine/noon`、`build/webcine/inside`、`film/jetwide`、`film/solute`、`film/hero`、`film/rest` 的专用序列，再看剪辑表列出的 Cycles 图片、实时短曝光和常规实时图片。设置 `ONLYWEB=1` 可限定为实时引擎。缺少完整画面时，命令会指明待补镜头。

`proofs` 输出指定帧的调色预览。`encode` 分镜处理亮度、色调、片名和片尾，合成含 13 个章节、两条声音轨的 `delivery/丰李校园.mp4`。默认输出 3840 × 2160，可用 `FULL_WIDTH=1920 bash cinema.sh encode` 输出 1080p。片中各镜的光照、采样数、曝光及渲染器选择会影响重建效果。

公开资料和依赖详见 `SOURCES.md` 及 `licenses`。最终大幅照片、全景和影片由交付主目录提供。

