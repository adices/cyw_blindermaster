import requests
import json
from utils.speech_module.text2speech import text2speech
from utils.speech_module.speech2text import speech2text
from utils.audio_input.audio_input import record_audio
from utils.getRootPath import getRootPath


class AIVoiceInteraction:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    def chat_with_ai(self, user_input, conversation_history=[]):
        """
        与AI对话

        Args:
            user_input: 用户输入
            conversation_history: 对话历史
        Returns:
            ai_response: AI回复
        """
        try:
            messages = [
                {
                    "role": "system",
                    "content": """你是一个专业的盲人导航助手，具有以下特点：
1. 语言简洁明确，适合语音播报
2. 回复长度控制在20-50字之间
3. 语气温柔耐心，给予用户安全感
4. 专注于导航和避障相关问题的解答
5. 能够理解盲人的特殊需求"""
                }
            ]

            # 添加对话历史
            messages.extend(conversation_history)

            # 添加当前用户输入
            messages.append({
                "role": "user",
                "content": user_input
            })

            payload = {
                "model": "deepseek-chat",
                "messages": messages,
                "max_tokens": 200,
                "temperature": 0.7
            }

            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()

            return result['choices'][0]['message']['content']

        except Exception as e:
            return f"对话处理失败: {str(e)}"

    def process_voice_command(self):
        """
        处理语音命令

        Returns:
            command_result: 命令处理结果
        """
        try:
            # 录音
            record_audio("voice_command.wav")

            # 语音转文字
            root_path = getRootPath()
            audio_path = root_path + "\\utils\\audio_input\\audio_save\\voice_command.wav"
            user_text = speech2text(audio_path)

            if not user_text:
                return "语音识别失败"

            print(f"用户语音输入: {user_text}")

            # AI处理
            ai_response = self.chat_with_ai(user_text)

            # 语音播报回复
            text2speech(ai_response)

            return {
                "user_input": user_text,
                "ai_response": ai_response
            }

        except Exception as e:
            error_msg = f"语音命令处理失败: {str(e)}"
            print(error_msg)
            text2speech("抱歉，我没有听清楚，请再说一次")
            return {"error": error_msg}

    def get_destination_from_voice(self):
        """从语音中获取目的地"""
        text2speech("请告诉我您的目的地是哪里？")

        result = self.process_voice_command()
        if "error" in result:
            return None

        user_input = result["user_input"]

        # 使用AI提取目的地
        destination_prompt = f"从以下用户输入中提取目的地名称，只返回地点名称，不要其他内容。用户输入：{user_input}"
        destination = self.chat_with_ai(destination_prompt)

        return destination.strip()

    def confirm_navigation_start(self):
        """确认开始导航"""
        text2speech("是否开始导航？请说是或否")

        result = self.process_voice_command()
        if "error" in result:
            return False

        user_input = result["user_input"].lower()

        confirm_prompt = f"判断用户是否同意开始导航。用户输入：{user_input}。只返回'是'或'否'"
        confirmation = self.chat_with_ai(confirm_prompt)

        return confirmation.strip() in ["是", "是的", "开始"]


# 全局AI语音交互实例
ai_voice_interaction = None


def init_ai_voice_interaction(api_key):
    """初始化AI语音交互"""
    global ai_voice_interaction
    ai_voice_interaction = AIVoiceInteraction(api_key)
    return ai_voice_interaction


def get_ai_voice_interaction():
    """获取AI语音交互实例"""
    return ai_voice_interaction