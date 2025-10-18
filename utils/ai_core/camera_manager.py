import cv2
import os
import time
from datetime import datetime
from utils.getRootPath import getRootPath


class CameraManager:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.camera = None
        self.root_path = getRootPath()
        self.image_save_path = os.path.join(self.root_path, "captured_images")

        # 创建图片保存目录
        os.makedirs(self.image_save_path, exist_ok=True)

        # 初始化摄像头
        self.initialize_camera()

    def initialize_camera(self):
        """初始化摄像头"""
        try:
            self.camera = cv2.VideoCapture(self.camera_index)
            # 设置摄像头参数
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)

            if self.camera.isOpened():
                print("摄像头初始化成功")
                return True
            else:
                print("摄像头初始化失败")
                return False

        except Exception as e:
            print(f"摄像头初始化错误: {e}")
            return False

    def capture_image(self, filename=None):
        """
        捕获单张图片

        Args:
            filename: 文件名，如果为None则自动生成
        Returns:
            image_path: 图片保存路径
            success: 是否成功
        """
        if not self.camera or not self.camera.isOpened():
            if not self.initialize_camera():
                return None, False

        try:
            ret, frame = self.camera.read()
            if not ret:
                return None, False

            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"capture_{timestamp}.jpg"

            image_path = os.path.join(self.image_save_path, filename)
            success = cv2.imwrite(image_path, frame)

            if success:
                print(f"图片已保存: {image_path}")
                return image_path, True
            else:
                print("图片保存失败")
                return None, False

        except Exception as e:
            print(f"图片捕获失败: {e}")
            return None, False

    def get_frame(self):
        """获取当前帧（不保存）"""
        if not self.camera or not self.camera.isOpened():
            return None

        ret, frame = self.camera.read()
        if ret:
            return frame
        return None

    def continuous_capture(self, duration=10, interval=2):
        """
        连续捕获图片

        Args:
            duration: 总持续时间(秒)
            interval: 捕获间隔(秒)
        Returns:
            image_paths: 图片路径列表
        """
        image_paths = []
        start_time = time.time()

        while time.time() - start_time < duration:
            image_path, success = self.capture_image()
            if success:
                image_paths.append(image_path)

            time.sleep(interval)

        return image_paths

    def release(self):
        """释放摄像头资源"""
        if self.camera:
            self.camera.release()
            cv2.destroyAllWindows()
            print("摄像头资源已释放")


# 全局摄像头实例
camera_manager = None


def get_camera_manager():
    """获取摄像头管理器实例"""
    global camera_manager
    if camera_manager is None:
        camera_manager = CameraManager()
    return camera_manager