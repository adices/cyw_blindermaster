import pyrealsense2 as rs
import numpy as np
import cv2
import sys


class RealSenseViewer:
    def __init__(self):
        # 创建管道和配置对象
        self.pipeline = rs.pipeline()
        self.config = rs.config()

        # 配置流
        self.config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
        self.config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

        # 对齐深度帧到彩色帧
        self.align = rs.align(rs.stream.color)

        # 深度颜色映射
        self.colorizer = rs.colorizer()

    def start_camera(self):
        """启动摄像头"""
        try:
            # 启动管道
            pipeline_profile = self.pipeline.start(self.config)

            # 获取设备信息
            device = pipeline_profile.get_device()
            print(f"摄像头信息:")
            print(f"  设备名称: {device.get_info(rs.camera_info.name)}")
            print(f"  序列号: {device.get_info(rs.camera_info.serial_number)}")
            print(f"  固件版本: {device.get_info(rs.camera_info.firmware_version)}")

            return True

        except Exception as e:
            print(f"启动摄像头失败: {e}")
            return False

    def display_frames(self):
        """显示深度和彩色画面"""
        try:
            print("开始显示画面...")
            print("按 'q' 键退出")
            print("按 's' 键保存当前帧")

            while True:
                # 等待一组帧
                frames = self.pipeline.wait_for_frames()

                # 对齐深度帧到彩色帧
                aligned_frames = self.align.process(frames)

                # 获取对齐后的深度帧和彩色帧
                depth_frame = aligned_frames.get_depth_frame()
                color_frame = aligned_frames.get_color_frame()

                if not depth_frame or not color_frame:
                    continue

                # 将图像转换为numpy数组
                depth_image = np.asanyarray(depth_frame.get_data())
                color_image = np.asanyarray(color_frame.get_data())

                # 将深度图像转换为彩色映射
                depth_colormap = np.asanyarray(self.colorizer.colorize(depth_frame).get_data())

                # 在深度图像上添加距离信息
                depth_colormap_dim = depth_colormap.shape
                color_colormap_dim = color_image.shape

                # 如果深度和彩色图像尺寸不同，调整深度图像尺寸
                if depth_colormap_dim != color_colormap_dim:
                    depth_colormap = cv2.resize(depth_colormap,
                                                dsize=(color_colormap_dim[1], color_colormap_dim[0]),
                                                interpolation=cv2.INTER_AREA)

                # 在深度图像上显示中心点距离
                h, w = depth_colormap.shape[:2]
                center_x, center_y = w // 2, h // 2
                depth_value = depth_frame.get_distance(center_x, center_y)

                cv2.circle(depth_colormap, (center_x, center_y), 5, (255, 255, 255), -1)
                cv2.putText(depth_colormap, f"{depth_value:.2f}m",
                            (center_x - 30, center_y - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                # 水平堆叠彩色和深度图像
                images = np.hstack((color_image, depth_colormap))

                # 显示图像
                cv2.namedWindow('RealSense Viewer - 彩色 | 深度', cv2.WINDOW_AUTOSIZE)
                cv2.imshow('RealSense Viewer - 彩色 | 深度', images)

                # 键盘输入处理
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    # 保存当前帧
                    timestamp = cv2.getTickCount()
                    cv2.imwrite(f'color_{timestamp}.jpg', color_image)
                    cv2.imwrite(f'depth_{timestamp}.jpg', depth_colormap)
                    print(f"已保存图像: color_{timestamp}.jpg 和 depth_{timestamp}.jpg")

        except Exception as e:
            print(f"显示画面时出错: {e}")
        finally:
            self.stop_camera()

    def stop_camera(self):
        """停止摄像头并清理资源"""
        print("停止摄像头...")
        self.pipeline.stop()
        cv2.destroyAllWindows()


def main():
    # 创建查看器实例
    viewer = RealSenseViewer()

    # 启动摄像头
    if viewer.start_camera():
        # 显示画面
        viewer.display_frames()
    else:
        print("无法启动摄像头，程序退出")


if __name__ == "__main__":
    main()