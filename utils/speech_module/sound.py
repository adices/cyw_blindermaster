import os
import time
import threading
from playsound import playsound
import sys


def play_audio(file_path):
    """
    播放音频文件，增加错误处理和超时机制
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(file_path):
            print(f"音频文件不存在: {file_path}")
            return False

        # 检查文件大小，避免播放空文件
        file_size = os.path.getsize(file_path)
        if file_size < 100:  # 文件太小，可能是空的
            print(f"音频文件过小，可能为空: {file_path} ({file_size} bytes)")
            return False

        print(f"准备播放音频: {file_path} ({file_size} bytes)")

        # 使用线程播放音频，避免阻塞
        def play_thread():
            try:
                playsound(file_path)
                print("音频播放完成")
            except Exception as e:
                print(f"音频播放失败: {e}")

        # 启动播放线程
        play_thread = threading.Thread(target=play_thread)
        play_thread.daemon = True
        play_thread.start()

        # 等待播放完成或超时
        play_thread.join(timeout=10)  # 最多等待10秒

        if play_thread.is_alive():
            print("音频播放超时，强制结束")
            return False

        return True

    except Exception as e:
        print(f"播放音频时发生错误: {e}")
        return False


# 备选播放方案
def play_audio_alternative(file_path):
    """
    备选音频播放方案，使用系统命令
    """
    try:
        if sys.platform == "win32":
            # Windows系统
            os.system(f'start wmplayer "{file_path}"')
        elif sys.platform == "darwin":
            # macOS系统
            os.system(f'afplay "{file_path}"')
        else:
            # Linux系统
            os.system(f'aplay "{file_path}"')
        return True
    except Exception as e:
        print(f"备选播放方案失败: {e}")
        return False


if __name__ == "__main__":
    # 测试播放
    audio_file_path = "./temp_audio/boBao.mp3"
    if os.path.exists(audio_file_path):
        success = play_audio(audio_file_path)
        if not success:
            print("尝试备选播放方案...")
            play_audio_alternative(audio_file_path)
    else:
        print(f"测试音频文件不存在: {audio_file_path}")