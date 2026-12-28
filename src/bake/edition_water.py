"""Embed the film's measured three-height fountain in a portable Blender scene.
From the project root, run Blender in background mode on the editable edition.
SAVE sets the destination. The source cache is only needed for this operation.
"""
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import free_surface


def main():
    scene = bpy.context.scene
    step = int(os.environ.get("CFD_START", "212"))
    level = os.environ.setdefault("CFD_LEVEL", "portrait")
    os.environ.setdefault("CFD_SPRAY", "cfd/drop/" + level)
    os.environ.setdefault("FOAM", ".46")
    os.environ.setdefault("AIR_MIX", ".027")
    os.environ.setdefault("MIST_MIX", ".018")
    free_surface.refresh(step=step)
    info = bpy.data.texts.get("03  九股涌泉.txt") or bpy.data.texts.new("03  九股涌泉.txt")
    info.clear()
    info.write("洛阳二高 · 北门水景\n\n")
    info.write("选中场景的 cam.spring 相机，可以近看九股喷流。\n")
    info.write("在集合「06 · 迎宾广场水景」里搜索「水动力」。反射池与九股水柱各是独立网格，飞滴各是一组点云。\n")
    info.write("点云保存了半径和速度。反射池的 bubbles 属性控制水面白沫。\n\n")
    info.write("这是模拟中的一个瞬间。时间线用于切换相机，水景保持同一时刻。\n")
    info.write("三档喷流由 DualSPHysics 分别求解，初始粒距 2.5 毫米，采样频率 96 Hz。\n")
    info.write("池面的毛细重力波来自落水冲击和风。喷嘴口径、水压和池深按画面估算。\n")
    info.write("互动版可开关喷泉、调整风力、观察雨滴和水波。连续运动见短片。\n\n")
    info.write("喷头    高度档    缓存序号    飞滴数\n")
    verts = drops = 0
    for j, kind in enumerate(free_surface.names, 1):
        jet = bpy.data.objects[f"水动力 · {j:02d}"]
        cloud = bpy.data.objects[f"水动力 · 细滴 {j:02d}"]
        label = {"high": "高", "medium": "中", "low": "低"}[kind]
        jet["高度档"] = label
        cloud["高度档"] = label
        cloud["step"] = jet["step"]
        verts += len(jet.data.vertices)
        drops += len(cloud.data.points)
        info.write(f"{j:02d}　　　{label}　　　{jet['step']:04d}　　　{len(cloud.data.points):,}\n")
        jet.active_material.diffuse_color = (.28, .55, .68, 1)
        cloud.active_material.diffuse_color = (.62, .81, .9, 1)
    pool = bpy.data.objects["水动力 · 反射池"]
    pool.active_material.diffuse_color = (.16, .39, .48, 1)
    pool["step"] = step
    scene["喷泉水景"] = "池面与九股喷流的单帧模拟，详见文本「03  九股涌泉.txt」。"
    camera = bpy.data.objects.get("cam.spring")
    if camera and "图集编号" in camera:
        scene["喷泉机位"] = int(camera["图集编号"])
    print("LIQUID sources", level, step, "vertices", verts,
          "pond", len(pool.data.vertices), "drops", drops, flush=True)
    if verts < 100000 or drops < 1000:
        raise RuntimeError("Missing spray or sheet geometry")
    bpy.context.view_layer.update()
    out = Path(os.environ.get("SAVE", "校园水景.blend")).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)


if __name__ == "__main__":
    main()
