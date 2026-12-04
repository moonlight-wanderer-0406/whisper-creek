# 林间浅溪 · Whisper Creek

双击 `dist/Whisper Creek.html` 即可进入溪谷，使用支持 WebGL 2 的浏览器打开。网页内含模型、纹理和 Three.js，可断网运行。

## 观景

拖动环视，滚轮或双指缩放，右键拖动平移。点过画布后，也可用方向键平移。左下角的「浅滩 · 11 秒」会切到金色时刻，取景对照原视频中近景叶片掠过前后的浅滩。其余视角可自由搭配午后、金色时刻、蓝调和夜晚。

「漫游」会沿水面前进，抬升至小屋和溪谷上方，然后回到起点，全程约 54 秒。拖动画面或按 Esc 可接管镜头。R 回到起点，H 隐藏或恢复界面。

## 模型与重建

- `blender/Whisper Creek.blend` 保存了可编辑的地形、溪床、树木、岩石、石拱、小屋和水面循环形态键。植物与卵石使用共享网格，修改同一原型会更新对应的实例。
- `assets/creek.glb` 是网页使用的 Blender 导出模型。`assets/textures/` 含表面纹理、水纹法线和按岩石实际水线烘焙的尾流蒙版。
- `source/` 内含建模脚本和浏览器源码。`build_scene.py` 按 Blender 米制坐标建模，`scene.js` 负责镜头、实例批次、阴影与时段切换，`water.js` 负责折射、平面倒影和水纹播放。

在本目录用 PowerShell 重建。第一条命令会按生成脚本重新写入 Blender 源文件和 GLB；手动改过 Blender 模型时，可直接从 Blender 导出 GLB，再运行网页打包步骤。

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' --background --factory-startup --python-exit-code 1 -P source/build_scene.py
npm.cmd ci
npm.cmd run build
```

## 参考与纹理

根据视频画面重建了场景布局和镜头。背坡、拱洞深处和房屋背面的形状依据可见部分补建。[原视频](https://x.com/neviannn/status/2123859318936064193/video/1?t=11)

树叶图集、植被网格、建筑、石形和水纹在本场景中制作。六组表面扫描来自 Poly Haven，按 CC0 提供。[纹理授权](https://polyhaven.com/license) · [草地](https://polyhaven.com/a/aerial_grass_rock) · [河床卵石](https://polyhaven.com/a/dry_river_pebbles) · [岩石](https://polyhaven.com/a/rock_boulder_dry) · [树皮](https://polyhaven.com/a/jolcham_oak_bark_01) · [木板](https://polyhaven.com/a/brown_planks_03) · [石墙](https://polyhaven.com/a/mossy_stone_wall)

## 验证范围

Blender 5.2.2 LTS 重新打开了打包源文件。34 种不同网格共 126,951 个三角面，场景放置了 6,378 个网格对象。网页使用 GPU 实例批次绘制重复植被与石块。源网格检查、小屋和石拱各自的重叠面与悬空部件检查均通过。

资产检查保留了重复纹理 UV、独立构件接缝上的重合顶点、枝条端盖的平面多边形，以及构件内部相贴的面。地形低于零平面。全场景规模超过配对检查阈值，逐三角面交叉检查仅对两座建筑单独执行。

网页在断网的 Chrome 中检查了桌面和手机尺寸、实际触控事件、环视、缩放、平移、镜头复位、四种时段、景深以及完整漫游。手机尺寸由桌面浏览器模拟。`review/` 中三张图片均截自离线网页。
