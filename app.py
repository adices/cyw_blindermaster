import threading

from flask import Flask, render_template
from run import run

app = Flask(__name__)

# 文件路径
file_paths = {
    "gps": "1.txt",
    "local_obstacle": "2.txt",
    "global_obstacle": "3.txt",
    "start_message": "4.txt",
    "image": "static/image.jpg"  # 图片文件
}

def read_file(path):
    """读取文件内容"""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read().strip()
    except FileNotFoundError:
        return "文件未找到"

@app.route('/')
def index():
    """渲染前端页面"""
    data = {
        "gps": read_file(file_paths["gps"]),
        "local_obstacle": read_file(file_paths["local_obstacle"]),
        "global_obstacle": read_file(file_paths["global_obstacle"]),
        "start_message": read_file(file_paths["start_message"]),
        "image": file_paths["image"]  # 图片路径
    }
    return render_template("jindex.html", data=data)

def run_flask():
    app.run()

if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.start()
    run()

