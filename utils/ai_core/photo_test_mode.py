import os
import base64
import shutil
from datetime import datetime
from utils.getRootPath import getRootPath
from utils.ai_core.deepseek_vision import DeepSeekVisionNavigator
from utils.speech_module.text2speech import text2speech


class PhotoTestMode:
    def __init__(self, api_key):
        self.vision_navigator = DeepSeekVisionNavigator(api_key)
        self.root_path = getRootPath()
        self.test_images_path = os.path.join(self.root_path, "test_images")
        self.results_path = os.path.join(self.root_path, "test_results")

        # 创建测试目录
        os.makedirs(self.test_images_path, exist_ok=True)
        os.makedirs(self.results_path, exist_ok=True)

    def analyze_uploaded_photo(self, image_path, destination="测试目的地", current_location="测试位置"):
        """
        分析上传的照片

        Args:
            image_path: 上传的图片路径
            destination: 模拟的目的地
            current_location: 模拟的当前位置
        Returns:
            analysis_result: 分析结果
        """
        try:
            # 复制图片到测试目录
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_photo_{timestamp}.jpg"
            test_image_path = os.path.join(self.test_images_path, filename)
            shutil.copy2(image_path, test_image_path)

            print(f"图片已复制到: {test_image_path}")

            # 使用DeepSeek分析图片
            analysis_result = self.vision_navigator.get_real_time_guidance(
                test_image_path, destination, current_location
            )

            # 保存分析结果
            self._save_test_result(analysis_result, test_image_path, destination, current_location)

            # 语音播报关键信息
            self._announce_test_results(analysis_result)

            return analysis_result

        except Exception as e:
            error_result = {
                "success": False,
                "error": str(e),
                "analysis": f"图片分析失败: {str(e)}"
            }
            return error_result

    def analyze_multiple_photos(self, image_paths, destination="测试目的地", current_location="测试位置"):
        """
        批量分析多张照片

        Args:
            image_paths: 图片路径列表
            destination: 模拟的目的地
            current_location: 模拟的当前位置
        Returns:
            results: 所有分析结果
        """
        results = []

        for i, image_path in enumerate(image_paths):
            print(f"正在分析第 {i + 1}/{len(image_paths)} 张图片...")

            result = self.analyze_uploaded_photo(image_path, destination, current_location)
            results.append({
                "image_index": i + 1,
                "image_path": image_path,
                "result": result
            })

            # 添加间隔，避免API限制
            import time
            time.sleep(2)

        # 生成综合分析报告
        summary = self._generate_summary_report(results)
        return {
            "individual_results": results,
            "summary": summary
        }

    def _save_test_result(self, analysis_result, image_path, destination, current_location):
        """保存测试结果"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            result_filename = f"test_result_{timestamp}.txt"
            result_path = os.path.join(self.results_path, result_filename)

            with open(result_path, 'w', encoding='utf-8') as f:
                f.write("=== DeepSeek视觉API测试结果 ===\n")
                f.write(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"图片路径: {image_path}\n")
                f.write(f"模拟位置: {current_location}\n")
                f.write(f"模拟目的地: {destination}\n")
                f.write("\n--- 环境分析结果 ---\n")

                if analysis_result["success"]:
                    f.write(analysis_result["analysis"])
                    f.write("\n\n--- 检测到的障碍物 ---\n")
                    for obstacle in analysis_result["obstacles"]:
                        f.write(f"- {obstacle['type']}: {obstacle['description']}\n")

                    f.write("\n--- 导航建议 ---\n")
                    for guide in analysis_result["navigation_guide"]:
                        f.write(f"- {guide}\n")

                    f.write("\n--- 安全警告 ---\n")
                    for warning in analysis_result["safety_warnings"]:
                        f.write(f"- {warning}\n")
                else:
                    f.write(f"分析失败: {analysis_result['error']}\n")

            print(f"测试结果已保存: {result_path}")

            # 同时更新4.txt用于前端显示
            display_text = f"照片测试完成\n目的地: {destination}\n"
            if analysis_result["success"] and analysis_result["obstacles"]:
                display_text += f"障碍物: {[obs['type'] for obs in analysis_result['obstacles']]}\n"
            if analysis_result["success"] and analysis_result["navigation_guide"]:
                display_text += f"指引: {analysis_result['navigation_guide'][0]}"

            with open(os.path.join(self.root_path, "4.txt"), 'w', encoding='utf-8') as f:
                f.write(display_text)

        except Exception as e:
            print(f"保存测试结果失败: {e}")

    def _announce_test_results(self, analysis_result):
        """语音播报测试结果"""
        try:
            if not analysis_result["success"]:
                text2speech("图片分析失败，请检查图片格式或网络连接")
                return

            # 播报障碍物信息
            if analysis_result["obstacles"]:
                obstacle_text = "检测到"
                for obstacle in analysis_result["obstacles"][:3]:  # 最多播报3个
                    obstacle_text += f"{obstacle['type']}、"
                obstacle_text = obstacle_text.rstrip("、")
                text2speech(obstacle_text)

            # 播报导航建议
            if analysis_result["navigation_guide"]:
                guide_text = analysis_result["navigation_guide"][0]
                text2speech(guide_text)

            # 播报安全警告
            if analysis_result["safety_warnings"]:
                warning_text = "注意：" + analysis_result["safety_warnings"][0]
                text2speech(warning_text)

        except Exception as e:
            print(f"语音播报失败: {e}")

    def _generate_summary_report(self, results):
        """生成综合分析报告"""
        total_images = len(results)
        successful_analyses = sum(1 for r in results if r["result"]["success"])

        # 统计障碍物类型
        obstacle_counts = {}
        navigation_suggestions = []

        for result in results:
            if result["result"]["success"]:
                # 统计障碍物
                for obstacle in result["result"]["obstacles"]:
                    obs_type = obstacle["type"]
                    obstacle_counts[obs_type] = obstacle_counts.get(obs_type, 0) + 1

                # 收集导航建议
                navigation_suggestions.extend(result["result"]["navigation_guide"])

        summary = {
            "total_images": total_images,
            "successful_analyses": successful_analyses,
            "success_rate": (successful_analyses / total_images * 100) if total_images > 0 else 0,
            "obstacle_statistics": obstacle_counts,
            "common_navigation_suggestions": list(set(navigation_suggestions))[:5]  # 去重并取前5个
        }

        return summary

    def list_test_images(self):
        """列出所有测试图片"""
        try:
            images = []
            for filename in os.listdir(self.test_images_path):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                    images.append({
                        "filename": filename,
                        "path": os.path.join(self.test_images_path, filename),
                        "size": os.path.getsize(os.path.join(self.test_images_path, filename))
                    })
            return images
        except Exception as e:
            print(f"列出测试图片失败: {e}")
            return []

    def clear_test_data(self):
        """清空测试数据"""
        try:
            # 清空测试图片目录
            for filename in os.listdir(self.test_images_path):
                file_path = os.path.join(self.test_images_path, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)

            # 清空测试结果目录
            for filename in os.listdir(self.results_path):
                file_path = os.path.join(self.results_path, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)

            print("测试数据已清空")
            return True
        except Exception as e:
            print(f"清空测试数据失败: {e}")
            return False


# 全局照片测试实例
photo_test_mode = None


def init_photo_test_mode(api_key):
    """初始化照片测试模式"""
    global photo_test_mode
    photo_test_mode = PhotoTestMode(api_key)
    return photo_test_mode


def get_photo_test_mode():
    """获取照片测试模式实例"""
    return photo_test_mode