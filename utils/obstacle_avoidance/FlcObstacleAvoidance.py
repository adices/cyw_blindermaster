import time
from utils.obstacle_avoidance.FlcControlor import flcControlor
import pyrealsense2 as rs
import numpy as np
import cv2
from ultralytics import YOLO
from utils.speech_module.text2speech import text2speech
from utils.getRootPath import getRootPath


target_objects = ["person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
                  "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "chair"]

translation_dict = {
    "person": "人",
    "bicycle": "自行车",
    "car": "汽车",
    "motorcycle": "摩托车",
    "airplane": "飞机",
    "bus": "公交车",
    "train": "火车",
    "truck": "卡车",
    "boat": "船",
    "traffic light": "交通灯",
    "fire hydrant": "消防栓",
    "stop sign": "停车标志",
    "parking meter": "停车计时器",
    "bench": "长椅",
    "chair": "椅子"
}


def save_local_instruction23(local_instruction23):
    with open(getRootPath() + '\\3.txt', 'w', encoding='utf-8') as file:
        file.write(local_instruction23)


def save_img(color_img):
    cv2.imwrite(getRootPath()+'\\static\\image.jpg',color_img)


def FlcObstacleAvoidance():
    # 初始化RealSense管道
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
    profile = pipeline.start(config)
    align = rs.align(rs.stream.color)

    # 加载YOLOv8模型
    model = YOLO("yolov8n.pt")  # 确保路径正确

    try:
        while True:
            # 获取帧
            frames = pipeline.wait_for_frames()
            aligned_frames = align.process(frames)
            depth_frame = aligned_frames.get_depth_frame()
            color_frame = aligned_frames.get_color_frame()
            if not depth_frame or not color_frame:
                continue

            depth_image = np.asanyarray(depth_frame.get_data())
            color_image = np.asanyarray(color_frame.get_data())

            # 使用YOLOv8进行障碍物检测
            results = model(color_image)

            # 初始化左中右方向的标志和障碍物名称
            left_flag = -1
            center_flag = -1
            right_flag = -1
            left_obstacles = []
            center_obstacles = []
            right_obstacles = []

            # 遍历所有检测到的障碍物，对障碍物的位置进行分类
            for result in results:
                boxes = result.boxes.xywh  # 获取边界框
                classes = result.boxes.cls  # 获取类别ID
                for i, box in enumerate(boxes):
                    x, y, w, h = box  # 获取边界框信息
                    x_center = int(x)
                    y_center = int(y)

                    # 获取障碍物中心的三维坐标
                    depth_value = depth_frame.get_distance(x_center, y_center)
                    depth_intrinsics = depth_frame.profile.as_video_stream_profile().intrinsics
                    point_3d = rs.rs2_deproject_pixel_to_point(depth_intrinsics, [x_center, y_center], depth_value)
                    x_3d_coord, y_3d_coord, z_3d_coord = point_3d

                    # 过滤不符合范围的障碍物
                    if -1.5 <= x_3d_coord <= 1.5 and z_3d_coord <= 3.0:
                        class_id = int(classes[i])
                        class_name = model.names[class_id] if hasattr(model, "names") else f"Class {class_id}"
                        if class_name not in target_objects:
                            continue
                        # 在图像上绘制障碍物的相关信息
                        text = f"{class_name}: ({x_3d_coord:.2f}, {y_3d_coord:.2f})"
                        cv2.putText(color_image, text, (x_center, y_center), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                                    (0, 255, 0), 1)
                        cv2.rectangle(color_image, (int(x - w / 2), int(y - h / 2)),
                                      (int(x + w / 2), int(y + h / 2)), (0, 255, 0), 2)

                        # 根据x坐标范围确定障碍物所在的区域并记录名称
                        if x_3d_coord < -0.5:
                            left_flag = 1
                            left_obstacles.append(class_name)
                        elif x_3d_coord > 0.5:
                            right_flag = 1
                            right_obstacles.append(class_name)
                        else:
                            center_flag = 1
                            center_obstacles.append(class_name)

            # 调用避障算法，根据标志位生成避障指令并描述障碍物
            instruction_output = ''
            instruction_output_en=''
            instruction = flcControlor(left_flag, center_flag, right_flag)
            try:
                if instruction == 'stop':
                    instruction_output = '停止或小心前进！前方有：' + translation_dict[left_obstacles[0]] + ',' + translation_dict[center_obstacles[
                        0]] + ',' + translation_dict[right_obstacles[0]]
                    instruction_output_en = 'Stop or proceed with caution! Ahead are:' + left_obstacles[0] + ',' + center_obstacles[
                        0] + ',' + right_obstacles[0]
                elif instruction == 'left':
                    instruction_output = '左转！中间有：' + translation_dict[center_obstacles[0]]
                    instruction_output_en = 'Turn left! In between are:' + center_obstacles[0]
                elif instruction == 'leftMid':
                    instruction_output = '微微向左！右边有：' + translation_dict[right_obstacles[0]]
                    instruction_output_en = 'Slightly to the left! On the right are:' + right_obstacles[0]
                elif instruction == 'mid':
                    if left_flag == 1 and right_flag == 1:
                        instruction_output = '前进！小心左右障碍物：' + translation_dict[left_obstacles[0]] + translation_dict[right_obstacles[0]]
                        instruction_output_en = 'Onward! Watch out for left and right obstacles:' + left_obstacles[0] + right_obstacles[0]
                    else:
                        instruction_output = '前进！无障碍物'
                        instruction_output_en = 'Onward! Clear of obstacles'
                elif instruction == 'rightMid':
                    instruction_output = '微微向右！左边有：' + translation_dict[left_obstacles[0]]
                    instruction_output_en = 'Slightly to the right! On the left are:' + left_obstacles[0]
                elif instruction == 'right':
                    instruction_output = '右转！中间有：' + translation_dict[center_obstacles[0]]
                    instruction_output_en = 'Turn right! In between are:' + center_obstacles[0]
            except IndexError:
                print('发生数组越界访问！')
            cv2.putText(color_image, instruction_output_en, (20, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (0, 255, 0), 1)
            # cv2.imshow('Color Image', color_image)

            # cv2.imshow('Depth Image', depth_image)

            # print(f"避障指令: {instruction_output}")
            save_local_instruction23(instruction_output)
            save_img(color_image)
            text2speech(instruction_output)
            time.sleep(4)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        pipeline.stop()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    FlcObstacleAvoidance()
