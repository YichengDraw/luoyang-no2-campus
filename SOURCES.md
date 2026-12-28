# 公开资料与工程依赖

原创程序代码采用 [MIT](LICENSE)。第三方库与字体见[许可文件](licenses/)。影像、模型、声音及校名标识的权利归原权利人。© OpenStreetMap contributors，ODbL 1.0。Contains modified Copernicus Sentinel data 2026.

- 学校、建筑与设备的依据收录于 `src/portal/credits.json`，机位说明位于 `dist/views.json`。对位锚点在 `src/portal/markers.json`。照片与清单能支持的范围分别写在各条目的使用说明和限制中。
- 天空与环境材质来自 [Poly Haven](https://polyhaven.com/) 的 CC0 素材。文件名保存了原始资产编号，包括 Kloofendal、Qwantani、White Maple Veneer、Clean Asphalt、Terrazzo Tiles、Chinese Hackberry Bark、Concrete Floor、White Plaster 和 Wood Textured Concrete。草面贴图取自 [ambientCG Grass004](https://ambientcg.com/view?id=Grass004)，CC0。处理脚本在 `src/bake/materials.py`。
- 远景起伏参考 Mapzen / AWS Terrain Tiles 的 Terrarium 切片。原始数据包括 SRTM，详细署名规则见 [Mapzen 地形数据说明](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。地形按校园视距做了压缩和简化。
- 中文字形使用 Ma Shan Zheng、Noto CJK、文鼎简中楷，西文字体还使用 DejaVu Sans Mono。字体及协议在 `assets`、`licenses` 中。
- 页面使用 Three.js、fflate、Rapier、esbuild，自动浏览器测试使用 Playwright。版本由 `package-lock.json` 记录，依赖自带的许可文件随 `node_modules` 保留。Rapier 采用 Apache-2.0。多平台 esbuild 可执行文件来自锁定版本的 npm 软件包。
- 附带的 Linux Node.js 22.24.0 运行时许可证位于 `tools/linux-x64/LICENSE`。Embree 4.4.0 接口头文件由 Intel 及贡献者提供，采用 Apache-2.0，保留原文件头与 `licenses/Apache-2.0.txt`。
- 环境声、拟音和配乐为本项目生成的素材，电影的混音逻辑位于 `src/film/soundtrack.py` 和 `score.py`。网页采用环境音和动态音效。
- 重算高精度离线效果时按需另装 Blender、FFmpeg、CUDA、DualSPHysics 6 或 Basilisk。工程中的风场、轨迹及撞击剖面可以直接读取。

- 校徽图案参考[洛阳二高毕业典礼讲台](https://www.sohu.com/a/896056559_121375869)，外圈使用北门校名题字和英文校名。建校年份见[中国城市报](https://paper.people.com.cn/zgcsb/html/2024-04/08/content_26051284.htm)。
