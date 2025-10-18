import time

import pyrealsense2 as rs
import numpy as np
import cv2
from utils.obstacle_avoidance.BreadthFirstSearch import BreadthFirstSearch
from utils.obstacle_avoidance.avoidance_visualization import visualization
from utils.obstacle_avoidance.yolo_detect import yolo_detect
from utils.speech_module.text2speech import text2speech
from utils.obstacle_avoidance.AStarSearch import AStarPlanner

def adjust_path(finded_path):
    x_set = set()
    z_set = set()
    for finded_path_point in finded_path:
        x_set.add(finded_path_point[0])
        z_set.add(finded_path_point[1])

    # 初始化 x_max 为集合中的第一个元素
    x_max = next(iter(x_set))

    for x in x_set:
        if abs(x - 5) > abs(x_max - 5):
            x_max = x

    return x_max, max(z_set)


pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 15)
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 15)
pipeline.start(config)
pc = rs.pointcloud()
decimate = rs.decimation_filter()
decimate.set_option(rs.option.filter_magnitude, 1)


def realtime_avo():
    while True:
        frames = pipeline.wait_for_frames()
        depth_frame = frames.get_depth_frame()
        depth_frame = decimate.process(depth_frame)

        color_frame = frames.get_color_frame()
        color_image = np.asanyarray(color_frame.get_data())
        depth_intrinsics = rs.video_stream_profile(
            depth_frame.profile).get_intrinsics()
        w, h = depth_intrinsics.width, depth_intrinsics.height

        points = pc.calculate(depth_frame)
        pc.map_to(depth_frame)

        # Pointcloud data to arrays
        v, t = points.get_vertices(), points.get_texture_coordinates()
        verts = np.asanyarray(v).view(np.float32).reshape(-1, 3)  # xyz

        # 创建一个空的 set 集合
        point_set = set()
        max_z = 10
        max_x = 5
        # 遍历 verts 数组中的每个点
        for point in verts:
            if point[1] > 0.5 or point[1] < -0.5:
                continue
            # 提取 x 和 z 坐标,并存入 set 集合
            x = round(point[0] / 0.1) * 0.1
            z = round(point[2] / 0.1) * 0.1
            if z <= max_z and abs(x) <= max_x:
                point_set.add((x, z))

        adjusted_point_set = {(point[0] + max_x, point[1]) for point in point_set}

        start = (5, 0)
        goal = (5, 2)
        #1代表选择广度优先搜索算法，2代表使用A*算法
        path_selector=1
        global path_solver
        if path_selector == 1:
            path_solver = BreadthFirstSearch(start, goal, adjusted_point_set)
        elif path_selector == 2:
            path_solver = AStarPlanner(start, goal, adjusted_point_set)

        security_r = path_solver.security_R()
        finded_path = path_solver.find_path()

        #做可视化
        #visualization(adjusted_point_set, finded_path, security_r)

        x_max, z_max = adjust_path(finded_path)
        if abs(x_max - 5) >= 0.2:  # 说明前面有障碍物，需要进行避障
            obstacle_name = yolo_detect(color_image)
            text2speech("前方有：" + obstacle_name)
            if x_max < 5:
                text2speech("向左走" + str(round(5 - x_max,1))+ "米")
            else:
                text2speech("向右走" + str(round(x_max - 5,1)) + "米")
        else:
            text2speech("无障碍，直行")
        print("完成一次避障规划！")
        time.sleep(10) #10秒进行一次避障算法

        key = cv2.waitKey(1)
        if key == ord('q'):
            break

    pipeline.stop()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    realtime_avo()