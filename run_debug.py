import threading
import time
import sys
import os
from utils.getRootPath import getRootPath

# 添加项目根目录到Python路径
sys.path.append(getRootPath())


def debug_audio_system():
    """调试音频系统"""
    print("=== 音频系统调试 ===")

    try:
        from utils.speech_module.text2speech import text2speech
        print("✓ text2speech 模块导入成功")

        # 测试短文本
        test_text = "测试语音"
        print(f"测试播放: {test_text}")
        success = text2speech(test_text)

        if success:
            print("✓ 语音播放测试成功")
        else:
            print("✗ 语音播放测试失败")

    except Exception as e:
        print(f"✗ 音频系统调试失败: {e}")


def debug_ai_system():
    """调试AI系统"""
    print("\n=== AI系统调试 ===")

    try:
        from utils.ai_core.ai_navigation_controller import init_ai_navigation
        print("✓ AI导航控制器导入成功")

        # 测试初始化
        DEEPSEEK_API_KEY = "your_deepseek_api_key_here"  # 替换为你的API密钥
        ai_nav = init_ai_navigation(DEEPSEEK_API_KEY)

        if ai_nav:
            print("✓ AI导航系统初始化成功")
        else:
            print("✗ AI导航系统初始化失败")

    except Exception as e:
        print(f"✗ AI系统调试失败: {e}")


def debug_camera_system():
    """调试摄像头系统"""
    print("\n=== 摄像头系统调试 ===")

    try:
        from utils.ai_core.camera_manager import get_camera_manager
        print("✓ 摄像头管理器导入成功")

        camera = get_camera_manager()
        if camera.initialize_camera():
            print("✓ 摄像头初始化成功")

            # 测试拍照
            image_path, success = camera.capture_image("debug_test.jpg")
            if success:
                print(f"✓ 拍照测试成功: {image_path}")
            else:
                print("✗ 拍照测试失败")

            camera.release()
        else:
            print("✗ 摄像头初始化失败")

    except Exception as e:
        print(f"✗ 摄像头系统调试失败: {e}")


def debug_navigation_system():
    """调试导航系统"""
    print("\n=== 导航系统调试 ===")

    try:
        from utils.navigate_module.realtime_guide import realtime_guide
        print("✓ 实时导航模块导入成功")
        print("✓ 导航系统就绪")

    except Exception as e:
        print(f"✗ 导航系统调试失败: {e}")


def run_debug():
    """运行系统调试"""
    print("开始系统调试...\n")

    # 执行各项调试
    debug_audio_system()
    debug_ai_system()
    debug_camera_system()
    debug_navigation_system()

    print("\n" + "=" * 50)
    print("调试完成！")
    print("根据上面的结果，选择适合的运行方式:")
    print("1. 如果音频系统正常: 使用 run_ai_enhanced.py")
    print("2. 如果音频系统有问题: 使用 run_simple.py")
    print("3. 如果只想测试AI视觉: 使用 app_photo_test.py")


if __name__ == '__main__':
    run_debug()