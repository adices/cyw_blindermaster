import threading
import time
import os
from utils.audio_input.audio_input import record_audio
from utils.getRootPath import getRootPath
from utils.speech_module.speech2text import speech2text
from utils.speech_module.text2speech import text2speech
from utils.speech_module.OllamaUtils import chat
from utils.navigate_module.realtime_guide import realtime_guide
from utils.obstacle_avoidance.FlcObstacleAvoidance import FlcObstacleAvoidance
from utils.speech_module.wenxin.prompt import *
from utils.ai_core.ai_navigation_controller import init_ai_navigation, get_ai_navigation_controller
from utils.ai_core.ai_voice_interaction import init_ai_voice_interaction, get_ai_voice_interaction

# DeepSeek API密钥 - 请替换为你的实际API密钥
DEEPSEEK_API_KEY = "sk-7af2e8f51a6740918ec035ff9e573d05"


def run_realtime_guide_with_ai(destination):
    """集成AI导航的实时路径引导"""
    try:
        ai_nav = get_ai_navigation_controller()
        if ai_nav:
            # 开始AI视觉导航
            ai_nav.start_ai_navigation(destination, "当前位置")
        else:
            # 降级到原有导航
            realtime_guide(destination)
    except Exception as e:
        print(f"AI导航错误: {e}")
        realtime_guide(destination)


def run_realtime_obstacle_avoidance_with_ai():
    """集成AI的障碍物避障"""
    try:
        ai_nav = get_ai_navigation_controller()
        if ai_nav and ai_nav.is_navigating:
            # AI导航已经在运行，持续分析环境
            print("AI视觉避障运行中...")
        else:
            # 降级到原有避障
            FlcObstacleAvoidance()
    except Exception as e:
        print(f"AI避障错误: {e}")
        FlcObstacleAvoidance()


def save_message_to_file(message, filename="4.txt"):
    """保存消息到文件"""
    try:
        with open(getRootPath() + f'\\{filename}', 'w', encoding='utf-8') as file:
            file.write(message)
    except Exception as e:
        print(f"保存消息失败: {e}")


def run_ai_enhanced():
    """增强的AI导航主函数"""
    root_path = getRootPath()
    audio_save_path = root_path + "\\utils\\audio_input\\audio_save\\"

    # 初始化AI系统
    init_ai_navigation(DEEPSEEK_API_KEY)
    init_ai_voice_interaction(DEEPSEEK_API_KEY)

    ai_voice = get_ai_voice_interaction()

    # 系统启动提示
    startup_message = "AI智能导盲系统已启动，请说'开始导航'来启动系统"
    print(startup_message)
    save_message_to_file(startup_message)
    text2speech(startup_message)

    # 等待开始导航指令
    navigation_started = False
    while not navigation_started:
        voice_result = ai_voice.process_voice_command()

        if "error" not in voice_result:
            user_input = voice_result["user_input"]

            # 检查是否包含开始导航的指令
            if any(keyword in user_input for keyword in ["开始导航", "启动导航", "出发"]):
                navigation_started = True
            else:
                # 其他对话处理
                response = voice_result["ai_response"]
                save_message_to_file(f"用户: {user_input}\n系统: {response}")

    # 获取目的地
    save_message_to_file("正在获取目的地...")
    text2speech("正在获取目的地信息")

    destination = ai_voice.get_destination_from_voice()
    if not destination:
        # 如果语音识别失败，使用原有方法
        record_audio("destination.wav")
        destination_input = speech2text(audio_save_path + "destination.wav")
        destination = chat(destination_input, get_destination)

    # 确认目的地
    confirm_message = f"目的地是{destination}，确认开始导航吗？"
    print(confirm_message)
    save_message_to_file(confirm_message)
    text2speech(confirm_message)

    if ai_voice.confirm_navigation_start():
        # 开始导航
        start_message = f"开始向{destination}导航，AI视觉系统已启动"
        print(start_message)
        save_message_to_file(start_message)
        text2speech(start_message)

        print("AI导航系统初始化完成")
        time.sleep(2)

        # 启动导航线程
        guide_thread = threading.Thread(target=run_realtime_guide_with_ai, args=(destination,))
        avoidance_thread = threading.Thread(target=run_realtime_obstacle_avoidance_with_ai)

        guide_thread.start()
        time.sleep(8)  # 给AI导航一些初始化时间
        avoidance_thread.start()

        # 等待导航完成
        try:
            guide_thread.join()
            avoidance_thread.join()
        except KeyboardInterrupt:
            print("导航被用户中断")
            ai_nav = get_ai_navigation_controller()
            if ai_nav:
                ai_nav.emergency_stop()
    else:
        cancel_message = "导航已取消"
        print(cancel_message)
        save_message_to_file(cancel_message)
        text2speech(cancel_message)


if __name__ == '__main__':
    run_ai_enhanced()