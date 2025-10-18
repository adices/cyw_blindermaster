import json
from utils.navigate_module.getSelfGPS import getSelfGPS
from utils.navigate_module.location import location_search
import requests
from utils.navigate_module.Step import Step


def path_planning(destination):
    # print("获取到用户的目的地为：信息工程学院")
    # print("转换为经纬度坐标为："+location_search(destination))
    # print("成功获取到用户当前坐标："+getSelfGPS())
    path_info = walk_polyline(getSelfGPS(), location_search(destination))
    distance = path_info['distance']
    duration = path_info['duration']
    steps = path_info['steps']
    ret = []
    for step in steps:
        ins = step['instruction']
        ori = step['orientation']
        road = step['road']
        dis = step['distance']
        dur = step['duration']
        pol = step['polyline']
        act = step['action']
        assi_act = step['assistant_action']
        walk_type = step['walk_type']
        ret.append(Step(ins, ori, road, dis, dur, pol, act, assi_act, walk_type))

    return distance, duration, ret


def walk_polyline(origin, destination):
    print("origin:"+origin+",destination:"+destination)
    url = 'https://restapi.amap.com/v3/direction/walking'
    params = {
        'key': '37947cf8bbe3e9d8614cfa138813c820',
        'origin': origin,
        'destination': destination,
    }

    response = requests.get(url, params=params)
    data = response.json()

    # print(data)

    steps = data['route']['paths'][0]
    return steps


if __name__ == '__main__':
    # print(walk_polyline('106.140527,38.497393', '106.138607,38.496658'))
    distance, duration, ret = path_planning('宁夏大学信息工程学院')
    print("成功规划路径！")
    print("全程总计（m）："+distance)
    cnt=1
    for _ in ret:
        print("路段："+str(cnt))
        print(_.ins)
        print(_.walk_type)
        print(_.act)
        print(_.dur)
        print(_.assi_act)
        print(_.dis)
        print(_.road)
        print(_.pol)
        cnt=cnt+1
