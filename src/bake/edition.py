"""Make the editable .blend portable. Only run for the release copy.
Camera cuts are timeline markers, so there is no startup handler or embedded code.
"""
import bpy,os,json
from pathlib import Path
from picks import exposure

def prepare(sc,views):
    ids={v['id'] for v in views}
    for cam in list(bpy.data.objects):
        if cam.name.startswith('cam.') and cam.name[4:] not in ids:
            bpy.data.objects.remove(cam,do_unlink=True)
    sc.render.fps=24;sc.render.filepath='//出图/丰李-'
    sc.render.use_file_extension=True
    sc.render.use_persistent_data=False
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='16'
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
    sc.unit_settings.length_unit='METERS'
    sc.frame_start=1;sc.frame_end=len(views);sc.timeline_markers.clear()
    sc.render.resolution_percentage=100
    sc['快速使用']='每个整数帧对应一个相机。选帧后按 F12 渲染。场景说明和机位表可从文本编辑器查看。'
    sc['帧范围']=f'1 至 {len(views)}，各帧对应校园图集的同一编号。'
    sc['场景说明']='校区轮廓、建筑、设备依公开资料近似建模。校内的陈设、光影与季节为推测和模拟。'
    sc['运行方式']='使用 Blender 自带的时间线标记切换机位。此文件可以离线编辑。'
    # The photographic views switch at integer frame positions. Each cut has
    # its own exposure and focus. The film moves are supplied separately.
    dims=len(str(len(views)))
    txt=bpy.data.texts.new('01  打开校园.txt')
    txt.write('洛阳市第二高级中学 · 丰李校区\n\n')
    txt.write('在时间线选择一帧，按 F12 出图。每帧对应图集里的一个编号。\n')
    txt.write('场景使用米制。北门中轴为平面原点，往校园深处是 +Y，往运动场是 +X。\n')
    txt.write('场景相机可自由移动和调整焦距。时间线标记切换相机和曝光，默认使用晴昼。\n')
    txt.write('机位表在「02  校园机位.txt」中。室内细节与楼层多依据清单和图像推测。\n')
    txt.write('先用实体模式查看模型。树木和草地在工作视口中隐藏，最终渲染会显示。\n')
    txt.write('需要编辑植被时，打开大纲视图中「03 · 绿化」集合的眼睛图标。\n')
    txt.write('在实例中单独改动一个小件，可先将该对象实例实化。许多桌椅共享同一组网格。\n')
    txt.write('交互在同目录上一级的「自由漫游.html」中体验。短片和四种天气的生成脚本在源码包中。\n')
    txt.write('如需更快预览，可将渲染分辨率调到 25%，把采样上限调到 16。\n')
    txt.write('最终工程以 Blender '+bpy.app.version_string+' 保存。所有贴图均已打包。')
    t=bpy.data.texts.new('02  校园机位.txt')
    t.write('编号 · 校园图集标题  /  相机名字  /  取景说明\n\n')
    for i,v in enumerate(views,1):
        o=bpy.data.objects['cam.'+v['id']]
        m=sc.timeline_markers.new(str(i).zfill(dims)+'　'+v['title'],frame=i);m.camera=o
        o['图集编号']=i;o['区域']=v['area'];o['进入方式']='步行' if v['mode']=='walk' else '空中'
        o.data.passepartout_alpha=.982
        o.data.dof.focus_distance=max(.08,(o.location[0]-v['target'][0])**2+(o.location[1]-v['target'][1])**2+(o.location[2]-v['target'][2])**2)**.5
        o.data.dof.use_dof=False
        val=round(exposure(v,'day'),2);o['参考曝光']=val
        sc.view_settings.exposure=val
        sc.view_settings.keyframe_insert(data_path='exposure',frame=i,group='拍摄曝光')
        t.write(f"{i:0{dims}d}　{v['title']}   /   {o.name}\n  {v.get('note','')}\n\n")
    sc.frame_set(1);sc.camera=bpy.data.objects['cam.'+views[0]['id']]
    # Normal viewport navigation stays responsive on a laptop. Layer
    # collection eye switches leave the Cycles render graph intact.
    for layer in sc.view_layers:
        for child in layer.layer_collection.children:
            if child.name.startswith('03 · 绿化'):child.hide_viewport=True
    for w in bpy.data.screens:
        for a in w.areas:
            sp=a.spaces.active
            if a.type=='VIEW_3D':
                sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.shading.show_specular_highlight=True
                sp.region_3d.view_camera_zoom=10.
                sp.camera=sc.camera
            elif a.type=='TEXT_EDITOR':sp.text=txt
    # No external file look-ups are required on the recipient's machine.
    bpy.ops.file.pack_all()
    n=0
    for im in bpy.data.images:
        if im.source!='FILE' or im.type in ('RENDER_RESULT','COMPOSITING'):continue
        if not im.packed_file:raise RuntimeError('Unpacked texture '+im.name)
        fn=Path(im.filepath_raw).name
        im.filepath_raw='//贴图/'+fn;n+=1
    sc['内嵌图像数']=n
    print(f'EDITION cameras={len(views)} packed={n} first={sc.camera.name} fonts={len(bpy.data.fonts)}',flush=True)
