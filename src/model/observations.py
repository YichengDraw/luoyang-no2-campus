"""Extra standing camera views for opening the sash and touring the upper lab."""
from geom import view
def build():
    view('sash','推开教室窗',(-46.48,38.742,10.20),(-45.23,42.105,10.449),fov=82,area='求真楼 · 三层',
         note='窗框分格参考实景，开启方向按滑轨模拟。自由漫游里能推开中间的玻璃窗，听见窗外的风声。')
    view('workshop','科学教室',(63.705,40.642,6.0),(63.343,54.58,5.522),fov=79,area='陈冬科技馆 · 二层',
         note='科学桌与上机桌在同一间长教室里。桌面设备参考采购规格，房间位置和摆法按二层空间推测。')
    view('circuit','串联电路',(62.667,75.955,1.80),(63.518,75.936,1.154),fov=65.5,area='物理实验室 · 一层',
         note='合上刀闸，观察两盏灯和电流表。电路按教学原理设计，灯泡按额定电阻 10 Ω 计算，桌面布置为推测。')
    import seminar
    seminar.add_view()
    import studio,scope
    studio.add_views()
    scope.add_view()
    import gym
    gym.add_commencement_view()
    import quarters
    quarters.add_view()
    import science_pair
    science_pair.build()
    import classcard
    classcard.add_views()
    view('faculty','厚德楼 · 教研室',(56.31,28.21,10.20),(54.06,23.48,9.58),fov=81.,area='厚德楼 · 三层',
         note='成对的教研桌带侧书格，后墙布置钢制文件柜。家具参考采购图，房间位置、教研席位和物品摆放按空间推测。')
    import teaching
    teaching.add_vinyl_view()
    view('admin','综合办公室',(60.14,28.20,6.0),(61.78,24.98,5.4),fov=76.,area='厚德楼 · 二层',
         note='单人办公桌、黑椅和白色文件柜参考学校家具清单。席位、楼层和摆法按空间推测。')
    view('commons','开放阅览区',(42.223,25.07,1.80),(51.92,23.58,1.37),fov=73.2,area='厚德楼 · 一层',
         note='八张阅览桌、三十二把椅子和两种高度的书架依据清单布置，房间位置和书架朝向按通行需要安排。')
    import satellite_table
    satellite_table.add_view()
    import faculty_hub
    faculty_hub.build()
    import wellbeing
    wellbeing.add_views()
    import lab_taps
    lab_taps.build()
