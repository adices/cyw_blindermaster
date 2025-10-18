import requests
import json
import base64
import cv2
import numpy as np
from utils.getRootPath import getRootPath


class DeepSeekVisionNavigator:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    def analyze_environment_with_vision(self, image_path, user_query="请分析当前环境，为盲人提供导航和避障建议"):
        """
        使用DeepSeek视觉API分析环境图片

        Args:
            image_path: 环境图片路径
            user_query: 用户查询文本
        Returns:
            analysis_result: 分析结果
        """
        try:
            # 读取图片并转换为base64
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')

            payload = {
                "model": "deepseek-vision",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": self._build_navigation_prompt(user_query)
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 2000,
                "temperature": 0.1
            }

            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()

            analysis_text = result['choices'][0]['message']['content']

            return {
                "success": True,
                "analysis": analysis_text,
                "environment_info": self._extract_environment_info(analysis_text),
                "obstacles": self._extract_obstacles(analysis_text),
                "navigation_guide": self._extract_navigation_guide(analysis_text),
                "safety_warnings": self._extract_safety_warnings(analysis_text)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "analysis": f"环境分析失败: {str(e)}"
            }

    def get_real_time_guidance(self, image_path, destination, current_location):
        """
        获取实时导航指引

        Args:
            image_path: 当前环境图片
            destination: 目的地
            current_location: 当前位置
        """
        prompt = f"""
        你是一个专业的盲人导航助手。请分析这张环境图片，为盲人提供从【{current_location}】到【{destination}】的实时导航指引。

        请重点关注：
        1. 识别所有潜在障碍物（台阶、行人、车辆、障碍物等）
        2. 建议安全的前进方向和路径
        3. 提供具体的地标参考
        4. 给出安全提醒

        请用简洁明确的语言，适合语音播报。
        """

        return self.analyze_environment_with_vision(image_path, prompt)

    def _build_navigation_prompt(self, user_query):
        """构建导航提示词"""
        return f"""
        {user_query}

        你是一个专业的盲人导航助手，请详细分析环境图片并提供：

        1. 环境概述：
           - 当前位置环境类型（室内、室外、街道、走廊等）
           - 可见路径和通道情况
           - 光照和天气条件

        2. 障碍物检测：
           - 识别所有潜在障碍物
           - 评估危险程度（高、中、低）
           - 建议避让方式

        3. 导航指引：
           - 安全前进方向
           - 具体行走指引（步数、转向等）
           - 可参考的地标

        4. 安全提醒：
           - 特别注意的危险区域
           - 紧急情况处理建议

        请用结构清晰、语言简洁的方式回复，适合语音播报给盲人用户。
        """

    def _extract_environment_info(self, analysis_text):
        """提取环境信息"""
        # 这里可以添加更复杂的信息提取逻辑
        return {
            "description": analysis_text,
            "location_type": self._extract_location_type(analysis_text),
            "path_condition": self._extract_path_condition(analysis_text)
        }

    def _extract_obstacles(self, analysis_text):
        """提取障碍物信息"""
        obstacles = []
        obstacle_keywords = {
            '台阶': ['台阶', '阶梯', '楼梯'],
            '行人': ['行人', '人群', '人'],
            '车辆': ['车辆', '汽车', '自行车', '电动车'],
            '障碍物': ['障碍物', '障碍', '阻挡'],
            '其他': ['坑洞', '水洼', '树枝']
        }

        for obstacle_type, keywords in obstacle_keywords.items():
            for keyword in keywords:
                if keyword in analysis_text:
                    obstacles.append({
                        "type": obstacle_type,
                        "description": keyword,
                        "position": "前方"  # 可以根据上下文更精确定位
                    })
                    break

        return obstacles

    def _extract_navigation_guide(self, analysis_text):
        """提取导航指引"""
        guide_keywords = ['前进', '左转', '右转', '直行', '停止', '小心', '注意']
        guides = []

        sentences = analysis_text.split('。')
        for sentence in sentences:
            for keyword in guide_keywords:
                if keyword in sentence:
                    guides.append(sentence.strip())
                    break

        return guides

    def _extract_safety_warnings(self, analysis_text):
        """提取安全警告"""
        warning_keywords = ['危险', '小心', '注意', '避开', '谨慎']
        warnings = []

        sentences = analysis_text.split('。')
        for sentence in sentences:
            for keyword in warning_keywords:
                if keyword in sentence:
                    warnings.append(sentence.strip())
                    break

        return warnings

    def _extract_location_type(self, text):
        """提取位置类型"""
        location_types = {
            '室内': ['室内', '走廊', '大厅', '房间'],
            '室外': ['室外', '街道', '马路', '人行道'],
            '交叉口': ['交叉口', '路口', '十字路口'],
            '开阔地': ['广场', '开阔地', '空地']
        }

        for loc_type, keywords in location_types.items():
            for keyword in keywords:
                if keyword in text:
                    return loc_type
        return "未知"

    def _extract_path_condition(self, text):
        """提取路径状况"""
        if '平坦' in text:
            return "平坦"
        elif '不平' in text or '崎岖' in text:
            return "不平坦"
        elif '狭窄' in text:
            return "狭窄"
        else:
            return "一般"