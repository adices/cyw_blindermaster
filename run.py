import threading
import time
from utils.audio_input.audio_input import record_audio
from utils.getRootPath import getRootPath
from utils.speech_module.speech2text import speech2text
from utils.speech_module.text2speech import text2speech
from utils.speech_module.OllamaUtils import chat
from utils.navigate_module.realtime_guide import realtime_guide
from utils.obstacle_avoidance.FlcObstacleAvoidance import FlcObstacleAvoidance
from utils.speech_module.wenxin.prompt import *
# 大模型接口用的本地部署的，语音文字相互转换调用的百度API，步行路径规划调用的高德地图API

def run_realtime_guide(destination):
    realtime_guide(destination)


def run_realtime_avo():
    FlcObstacleAvoidance()

def save_message24(start_message):
    with open(getRootPath() + '\\4.txt', 'w', encoding='utf-8') as file:
        file.write(start_message)

def run():
    root_path = getRootPath()
    audio_save_path = root_path + "\\utils\\audio_input\\audio_save\\"
    is_go = False
    save_message24("我是智能导盲系统，语音输入开始导航以开始导航")
    text2speech("我是智能导盲系统，语音输入开始导航以开始导航")
    while not is_go:
        record_audio("start.wav")
        str = chat(speech2text(audio_save_path + "start.wav"), is_ready_to_go)
        print(str)
        if str == "是" or str == "是。":
            is_go = True
        else:
            save_message24("我是智能导盲系统，语音输入开始导航以开始导航")
            text2speech("语音输入开始导航以开始导航")

    save_message24("请告诉我你的目的地是哪里？")
    text2speech("请告诉我你的目的地是哪里？")
    record_audio("destination.wav")
    tmp_str = speech2text(audio_save_path + "destination.wav")
    print(tmp_str)
    destination = chat(tmp_str, get_destination)
    ans_str = "您的目的地是"+destination+",正在规划路径，请稍等。"
    print(ans_str)
    save_message24(ans_str)
    text2speech(ans_str)
    print("初始化完成")
    save_message24("初始化完成")
    time.sleep(2)
    thread1 = threading.Thread(target=run_realtime_guide, args=(destination,))
    thread2 = threading.Thread(target=run_realtime_avo)
    thread1.start()
    time.sleep(12)
    thread2.start()


if __name__ == '__main__':
    run()
