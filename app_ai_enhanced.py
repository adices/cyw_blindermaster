import threading
import json
from flask import Flask, render_template, request, jsonify
from run_ai_enhanced import run_ai_enhanced, get_ai_navigation_controller, get_ai_voice_interaction

app = Flask(__name__)

# 文件路径
file_paths = {
    "gps": "1.txt",
    "local_obstacle": "2.txt",
    "global_obstacle": "3.txt",
    "start_message": "4.txt",
    "ai_analysis": "ai_navigation_result.txt",
    "image": "static/image.jpg"
}


def read_file(path):
    """读取文件内容"""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read().strip()
    except FileNotFoundError:
        return "文件未找到"


def read_json_file(path):
    """读取JSON文件"""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except:
        return {}


@app.route('/')
def index():
    """渲染前端页面"""
    # 读取AI分析结果
    ai_analysis = read_json_file(file_paths["ai_analysis"])

    data = {
        "gps": read_file(file_paths["gps"]),
        "local_obstacle": read_file(file_paths["local_obstacle"]),
        "global_obstacle": read_file(file_paths["global_obstacle"]),
        "start_message": read_file(file_paths["start_message"]),
        "ai_analysis": json.dumps(ai_analysis, ensure_ascii=False, indent=2) if ai_analysis else "暂无分析数据",
        "image": file_paths["image"]
    }
    return render_template("jindex_ai.html", data=data)


@app.route('/api/ai_navigation', methods=['POST'])
def ai_navigation_control():
    """AI导航控制API"""
    try:
        data = request.json
        action = data.get('action')

        ai_nav = get_ai_navigation_controller()
        ai_voice = get_ai_voice_interaction()

        if not ai_nav:
            return jsonify({"error": "AI导航系统未初始化"}), 400

        if action == 'start':
            destination = data.get('destination', '未知目的地')
            current_location = data.get('current_location', '当前位置')
            success = ai_nav.start_ai_navigation(destination, current_location)
            result = "导航已启动" if success else "导航启动失败"

        elif action == 'analyze':
            ai_nav.analyze_environment()
            result = "环境分析请求已发送"

        elif action == 'guidance':
            result = ai_nav.get_immediate_guidance()

        elif action == 'voice_command':
            if ai_voice:
                result = ai_voice.process_voice_command()
            else:
                result = {"error": "语音交互未初始化"}

        elif action == 'stop':
            ai_nav.emergency_stop()
            result = "导航已停止"

        elif action == 'update_interval':
            interval = data.get('interval', 5)
            ai_nav.set_analysis_interval(interval)
            result = f"分析间隔设置为{interval}秒"

        else:
            return jsonify({"error": "未知操作"}), 400

        return jsonify({"success": True, "message": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/navigation_status')
def navigation_status():
    """获取导航状态"""
    ai_nav = get_ai_navigation_controller()

    status = {
        "is_navigating": ai_nav.is_navigating if ai_nav else False,
        "is_analyzing": ai_nav.is_analyzing if ai_nav else False,
        "destination": ai_nav.destination if ai_nav else "",
        "current_location": ai_nav.current_location if ai_nav else "",
        "analysis_interval": ai_nav.analysis_interval if ai_nav else 0,
        "current_analysis": ai_nav.current_analysis if ai_nav else {}
    }

    return jsonify(status)


@app.route('/api/system_info')
def system_info():
    """获取系统信息"""
    ai_analysis = read_json_file(file_paths["ai_analysis"])

    info = {
        "gps": read_file(file_paths["gps"]),
        "local_obstacle": read_file(file_paths["local_obstacle"]),
        "global_obstacle": read_file(file_paths["global_obstacle"]),
        "start_message": read_file(file_paths["start_message"]),
        "ai_analysis": ai_analysis
    }

    return jsonify(info)


def run_flask():
    """运行Flask应用"""
    app.run(debug=True, host='0.0.0.0', port=5000)


def main():
    """主函数"""
    # 启动Flask网页界面
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()

    # 启动AI增强导航系统
    run_ai_enhanced()


if __name__ == "__main__":
    main()