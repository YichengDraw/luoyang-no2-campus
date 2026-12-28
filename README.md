# 风过丰李 · 洛阳二高三维校园

[在线体验](https://yichengdraw.github.io/luoyang-no2-campus/) · [完整工程和 4K 影片](https://github.com/YichengDraw/luoyang-no2-campus/releases/latest) · [建模依据](https://yichengdraw.github.io/luoyang-no2-campus/建模依据.html)

洛阳市第二高级中学丰李校区的非官方三维重建。短片从北门上空进入校园。播放时可从当前镜头跳进全景或自由漫游。校园尺寸、房间陈设和灯光有推测成分，寝室开放一间样板间。风场与喷泉结合数值模拟和实时近似。

![校门与连桥](docs/校园图集/预览/cover-gate_wide-gold.webp)

## 在线体验

- 浏览 111 个机位的 444 幅全景和 241 张渲染图。视频网页版为 720p，原片为 4K 双音轨。部分镜头从较低分辨率放大。
- 漫游使用 WASD 移动，鼠标拖动转头，M 打开地图，E 操作物件，Y 调天气与风级，U 调日照，I 摄影，H 切换画质。
- 首页的风向地图可以比较不同地点的水平风速。建模依据页提供实拍对位、双机位喷泉慢放和七组水滴撞击剖面。

## 源码和构建

本仓库提供建模、渲染、交互、流体模拟、测试与网站代码。使用 Python 运行 `python3 -m http.server 8000 -d docs` 可在本机预览网页。

完整构建请下载 Release 中的 `campus-source.zip`，其中包含预计算数据、贴图、字体和依赖。在解压出的 LY2-source 目录按 [构建说明](BUILD.md) 操作。用 Pillow 和 FFmpeg 运行 `python scripts/pages.py 离线交付目录 新网站目录` 可将原始离线成品转成网页版本。网站内容位于 docs，GitHub Pages 从 main 分支部署。

## 许可

原创程序代码采用 [MIT](LICENSE)。第三方库、字体、地图和外部资料遵循各自协议，见 [来源](SOURCES.md) 与 [许可文件](licenses/)。模型、渲染图、影片、声音和校名标识按各自权利归属保留。地图依据 © OpenStreetMap contributors，适用 ODbL 1.0。Contains modified Copernicus Sentinel data 2026.
