import json
import requests
from utils.navigate_module.getSelfGPS import getSelfGPS


def location_search(destination):
    location = getSelfGPS()
    url = 'https://restapi.amap.com/v5/place/around'
    params = {
        'key': 'e6bffcf28d21cad32eb4de2cac574b3a',
        'keywords': destination,
        'location': location,
        'radius': 5000,  # 搜索半径
        'sortrule': 'weight'  # 搜索方式(distance/weight)
    }

    response = requests.get(url, params=params)
    data = response.json()

    location_list = data['pois']

    # 选搜索结果第一个为目的地
    re_location = location_list[0]

    # name需要转码
    name = re_location['name']

    # 封装结果
    result = {
        'id': re_location['id'],
        'name': name,
        'location': re_location['location']
    }
    
    return result['location']


if __name__ == '__main__':
    print(location_search('宁夏大学怀远校区数学统计学院'))
