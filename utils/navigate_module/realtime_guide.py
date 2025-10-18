import math
import time
# import sys
# sys.path.append('C:\\Users\\yzh\\Desktop\\Multimodal-Blind-guide-System-master')
from utils.navigate_module.walk_polyline import path_planning
from utils.speech_module.text2speech import text2speech
from utils.navigate_module.getSelfGPS import getSelfGPS
from utils.getRootPath import getRootPath



walk_type_dict = {
    0: "普通道路",
    1: "人行横道",
    3: "地下通道",
    4: "过街天桥",
    20: "阶梯",
    21: "斜坡",
    22: "桥",
    23: "隧道"
}


def step_end(self_gps, end_gps):
    allow_dis = 10  # 人到转弯点20m范围内就认为该进入下一路段了
    coords = self_gps.split(",")
    self_longitude = float(coords[0])
    self_latitude = float(coords[1])

    coords1 = end_gps.split(",")
    end_longitude = float(coords1[0])
    end_latitude = float(coords1[1])

    dis_longitude = end_longitude - self_longitude
    dis_latitude = end_latitude - self_latitude
    dis_longitude = dis_longitude * 100000
    dis_latitude = dis_latitude * 100000
    dis = math.sqrt(dis_latitude * dis_latitude + dis_longitude * dis_longitude)
    if (dis < allow_dis):
        return True
    else:
        return False


def save_gps21(cur_gps):
    with open(getRootPath() + '\\1.txt', 'w', encoding='utf-8') as file:
        file.write(cur_gps)


def save_global_instruction22(global_instruction):
    with open(getRootPath() + '\\2.txt', 'w', encoding='utf-8') as file:
        file.write(global_instruction)

def realtime_guide(destination):
    distance, duration, guide_steps = path_planning(destination)
    str1 = "完成路径规划，准备出发，全程" + distance + "米，请注意安全。"
    save_global_instruction22(str1)
    save_gps21(getSelfGPS())
    print(str1)
    text2speech(str1)

    for step in guide_steps:
        walk_type_name = walk_type_dict.get(step.walk_type, "未知类型")
        if step.road == []:
            road_name = "未知道路名"
        else:
            road_name = step.road
        str2 = "进入新的路段，当前路段的指令为" + step.ins + "当前道路类型为" + walk_type_name + "。当前道路的名称为" + road_name
        save_global_instruction22(str2)
        print(str2)
        text2speech(str2)
        gps_points = step.pol.split(";")
        end_gps = gps_points[-1]

        while not step_end(getSelfGPS(), end_gps):
            str3 = "请继续沿当前道路行走，需要转弯时会进行提示。"
            save_global_instruction22(str3)
            save_gps21(getSelfGPS())
            print(str3)
            text2speech(str3)
            time.sleep(5)

        if step.assi_act == "到达目的地":
            text2speech("导航结束，成功到达目的地，请注意安全")
            save_global_instruction22("导航结束，成功到达目的地，请注意安全")
        else:
            try:
                str4 = "即将进入下一路段，请注意周围环境，准备" + step.act
                save_global_instruction22(str4)
                print(str4)
                text2speech(str4)
            except TypeError:
                pass

    


if __name__ == '__main__':
    # origin:106.138608,38.498910,destination:106.140500,38.497580
    realtime_guide('宁夏大学信息工程学院')
