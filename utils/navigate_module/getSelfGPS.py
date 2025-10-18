import sys
sys.path.append('C:\\Users\\yzh\\Desktop\\Multimodal-Blind-guide-System-master')
from utils.navigate_module.GPS_Main import getSelfGPS as getSelfGPS_real
import time

import os

# def getSelfGPS():
#     try:
#         # 设置文件路径，假设 cur_GPS.txt 在当前文件夹下
#         project_root = os.path.dirname(os.path.abspath(__file__))
#         gps_file_path = os.path.join(project_root, "cur_GPS.txt")

#         # 读取文件内容
#         with open(gps_file_path, "r") as f:
#             gps_data = f.read().strip()

#         # 确保 GPS 数据符合格式要求
#         if not gps_data:
#             raise ValueError("cur_GPS.txt 文件为空。")

#         print("当前 GPS 坐标为:", gps_data)
#         return gps_data

#     except FileNotFoundError:
#         print("错误：cur_GPS.txt 文件未找到。请检查文件路径或确保文件存在。")
#     except Exception as e:
#         print(f"读取 cur_GPS.txt 文件时发生错误: {e}")

def getSelfGPS():
    #经度在前，维度在后
    #想使用假的GPS时，就直接返回下面的经纬度，想使用真的GPS时，就调用getSelfGPS_real()
    # return '106.138262,38.498466'#数统学院
    return getSelfGPS_real()


if __name__ == '__main__':
    getSelfGPS()