import time
import threading
import json
from datetime import datetime
from utils.ai_core.deepseek_vision import DeepSeekVisionNavigator
from utils.ai_core.camera_manager import get_camera_manager
from utils.speech_module.text2speech import text2speech
from utils.getRootPath import getRootPath


class AINavigationController:
    def __init__(self, api_key):
        self.vision_navigator = DeepSeekVisionNavigator(api_key)
        self.camera_manager = get_camera_manager()
        self.is_navigating = False
        self.is_analyzing = False
        self.analysis_interval = 5  # 默认5秒分析一次
        self.current_analysis = {}
        self.navigation_thread = None
        self.destination = ""
        self.current_location = ""

    def start_ai_navigation(self, destination, current_location="当前位置"):
        """
        开始AI导航

        Args:
            destination: 目的地
            current_location: 当前位置
        Returns:
            success: 是否成功启动
        """
        if not self.camera_manager.initialize_camera():
            error_msg = "摄像头初始化失败，无法开始AI导航"
            print(error_msg)
            text2speech(error_msg)
            return False

        self.is_navigating = True
        self.destination = destination
        self.current_location = current_location

        print(f"开始AI视觉导航: {current_location} -> {destination}")
        text2speech(f"开始AI视觉导航，从{current_location}前往{destination}")

        # 开始环境分析线程
        self.navigation_thread = threading.Thread(target=self._navigation_loop)
        self.navigation_thread.daemon = True
        self.navigation_thread.start()

        # 保存导航信息
        self._save_navigation_info()

        return True

    def _navigation_loop(self):
        """导航主循环"""
        analysis_count = 0

        while self.is_navigating:
            try:
                if not self.is_analyzing:
                    analysis_count += 1
                    print(f"正在进行第{analysis_count}次环境分析...")
                    self.analyze_environment()

                time.sleep(self.analysis_interval)

            except Exception as e:
                print(f"导航循环错误: {e}")
                time.sleep(2)

    def analyze_environment(self):
        """分析当前环境"""
        self.is_analyzing = True

        try:
            # 捕获环境图片
            image_path, success = self.camera_manager.capture_image("current_environment.jpg")
            if not success:
                print("环境图片捕获失败")
                self.is_analyzing = False
                return

            # 使用DeepSeek分析环境
            analysis_result = self.vision_navigator.get_real_time_guidance(
                image_path, self.destination, self.current_location
            )

            if analysis_result["success"]:
                self.current_analysis = analysis_result

                # 语音播报关键信息
                self._announce_analysis_results(analysis_result)

                # 保存分析结果
                self._save_analysis_results(analysis_result)

                print("环境分析完成")
            else:
                print(f"环境分析失败: {analysis_result['error']}")

        except Exception as e:
            print(f"环境分析过程错误: {e}")

        finally:
            self.is_analyzing = False

    def get_immediate_guidance(self):
        """立即获取导航指引"""
        if not self.is_navigating:
            return "导航未开始"

        image_path, success = self.camera_manager.capture_image("immediate_guidance.jpg")
        if not success:
            return "无法获取环境图片"

        guidance_result = self.vision_navigator.get_real_time_guidance(
            image_path, self.destination, self.current_location
        )

        if guidance_result["success"]:
            # 播报完整的分析结果
            text2speech(guidance_result["analysis"])
            return guidance_result["analysis"]
        else:
            error_msg = f"导航指引获取失败: {guidance_result['error']}"
            text2speech(error_msg)
            return error_msg

    def _announce_analysis_results(self, analysis_result):
        """语音播报分析结果"""
        try:
            # 播报障碍物警告
            if analysis_result["obstacles"]:
                obstacle_text = "注意前方"
                for obstacle in analysis_result["obstacles"][:3]:  # 最多播报3个障碍物
                    obstacle_text += f"{obstacle['type']}、"
                obstacle_text = obstacle_text.rstrip("、")
                text2speech(obstacle_text)

            # 播报导航指引
            if analysis_result["navigation_guide"]:
                guide_text = "建议：" + analysis_result["navigation_guide"][0]
                text2speech(guide_text)

            # 播报安全警告
            if analysis_result["safety_warnings"]:
                warning_text = "安全提醒：" + analysis_result["safety_warnings"][0]
                text2speech(warning_text)

        except Exception as e:
            print(f"语音播报错误: {e}")

    def _save_analysis_results(self, analysis_result):
        """保存分析结果到文件"""
        try:
            result_file = getRootPath() + "\\ai_navigation_result.txt"

            result_data = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "destination": self.destination,
                "current_location": self.current_location,
                "analysis": analysis_result["analysis"],
                "obstacles": analysis_result["obstacles"],
                "navigation_guide": analysis_result["navigation_guide"],
                "safety_warnings": analysis_result["safety_warnings"],
                "environment_info": analysis_result["environment_info"]
            }

            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)

            # 同时保存到4.txt用于前端显示
            display_text = f"AI导航分析完成\n目的地: {self.destination}\n"
            if analysis_result["obstacles"]:
                display_text += f"障碍物: {[obs['type'] for obs in analysis_result['obstacles']]}\n"
            if analysis_result["navigation_guide"]:
                display_text += f"指引: {analysis_result['navigation_guide'][0]}"

            with open(getRootPath() + "\\4.txt", 'w', encoding='utf-8') as f:
                f.write(display_text)

        except Exception as e:
            print(f"保存分析结果失败: {e}")

    def _save_navigation_info(self):
        """保存导航信息"""
        try:
            nav_info = {
                "destination": self.destination,
                "start_location": self.current_location,
                "start_time": datetime.now().isoformat(),
                "status": "navigating"
            }

            info_file = getRootPath() + "\\navigation_info.json"
            with open(info_file, 'w', encoding='utf-8') as f:
                json.dump(nav_info, f, ensure_ascii=False, indent=2)

        except Exception as e:
            print(f"保存导航信息失败: {e}")

    def update_location(self, new_location):
        """更新当前位置"""
        self.current_location = new_location
        print(f"位置更新: {new_location}")

        # 更新位置文件
        try:
            with open(getRootPath() + "\\1.txt", 'w', encoding='utf-8') as f:
                f.write(new_location)
        except Exception as e:
            print(f"更新位置文件失败: {e}")

    def set_analysis_interval(self, interval):
        """设置分析间隔"""
        self.analysis_interval = interval
        print(f"分析间隔设置为: {interval}秒")

    def emergency_stop(self):
        """紧急停止"""
        self.is_navigating = False
        self.camera_manager.release()
        text2speech("AI导航已紧急停止")

        # 更新状态文件
        try:
            with open(getRootPath() + "\\4.txt", 'w', encoding='utf-8') as f:
                f.write("导航已停止")
        except Exception as e:
            print(f"更新状态文件失败: {e}")

    def end_navigation(self):
        """结束导航"""
        self.is_navigating = False
        self.camera_manager.release()
        text2speech("AI导航已安全结束")

        # 更新导航完成状态
        try:
            with open(getRootPath() + "\\4.txt", 'w', encoding='utf-8') as f:
                f.write("导航已完成")
        except Exception as e:
            print(f)("更新完成状态失败: {e}")


# 全局AI导航控制器实例
ai_navigation_controller = None


def init_ai_navigation(api_key):
    """初始化AI导航"""
    global ai_navigation_controller
    ai_navigation_controller = AINavigationController(api_key)
    return ai_navigation_controller


def get_ai_navigation_controller():
    """获取AI导航控制器"""
    return ai_navigation_controller