import os
import threading
from flask import Flask, render_template, request, jsonify, send_from_directory
from utils.ai_core.photo_test_mode import init_photo_test_mode, get_photo_test_mode
from utils.speech_module.text2speech import text2speech
from utils.getRootPath import getRootPath

# DeepSeek API密钥
DEEPSEEK_API_KEY = "your_deepseek_api_key_here"  # 替换为你的API密钥

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(getRootPath(), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB限制

# 创建上传目录
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 初始化照片测试模式
init_photo_test_mode(DEEPSEEK_API_KEY)

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """照片测试主页"""
    return render_template('photo_test.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """上传照片并分析"""
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "没有选择文件"})

        file = request.files['file']

        # 检查文件名
        if file.filename == '':
            return jsonify({"success": False, "error": "没有选择文件"})

        # 检查文件类型
        if not allowed_file(file.filename):
            return jsonify({"success": False, "error": "不支持的文件类型"})

        # 保存文件
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        # 获取测试参数
        destination = request.form.get('destination', '测试目的地')
        current_location = request.form.get('current_location', '测试位置')

        # 分析照片
        photo_test = get_photo_test_mode()
        result = photo_test.analyze_uploaded_photo(file_path, destination, current_location)

        # 准备返回结果
        response_data = {
            "success": result["success"],
            "filename": filename,
            "destination": destination,
            "current_location": current_location
        }

        if result["success"]:
            response_data.update({
                "analysis": result["analysis"],
                "obstacles": result["obstacles"],
                "navigation_guide": result["navigation_guide"],
                "safety_warnings": result["safety_warnings"],
                "environment_info": result["environment_info"]
            })
        else:
            response_data["error"] = result["error"]

        return jsonify(response_data)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/batch_upload', methods=['POST'])
def batch_upload():
    """批量上传照片"""
    try:
        if 'files' not in request.files:
            return jsonify({"success": False, "error": "没有选择文件"})

        files = request.files.getlist('files')
        if len(files) == 0:
            return jsonify({"success": False, "error": "没有选择文件"})

        # 获取测试参数
        destination = request.form.get('destination', '测试目的地')
        current_location = request.form.get('current_location', '测试位置')

        saved_files = []

        # 保存所有文件
        for file in files:
            if file and allowed_file(file.filename):
                filename = file.filename
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                saved_files.append(file_path)

        if not saved_files:
            return jsonify({"success": False, "error": "没有有效的图片文件"})

        # 批量分析
        photo_test = get_photo_test_mode()
        results = photo_test.analyze_multiple_photos(saved_files, destination, current_location)

        return jsonify({
            "success": True,
            "total_images": len(saved_files),
            "results": results
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/test_images')
def get_test_images():
    """获取测试图片列表"""
    try:
        photo_test = get_photo_test_mode()
        images = photo_test.list_test_images()
        return jsonify({"success": True, "images": images})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/test_results')
def get_test_results():
    """获取测试结果列表"""
    try:
        results_dir = os.path.join(getRootPath(), "test_results")
        results = []

        for filename in os.listdir(results_dir):
            if filename.endswith('.txt'):
                file_path = os.path.join(results_dir, filename)
                results.append({
                    "filename": filename,
                    "path": file_path,
                    "size": os.path.getsize(file_path),
                    "modified": os.path.getmtime(file_path)
                })

        # 按修改时间排序
        results.sort(key=lambda x: x["modified"], reverse=True)

        return jsonify({"success": True, "results": results})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/view_result/<filename>')
def view_result(filename):
    """查看测试结果内容"""
    try:
        results_dir = os.path.join(getRootPath(), "test_results")
        file_path = os.path.join(results_dir, filename)

        if not os.path.exists(file_path):
            return jsonify({"success": False, "error": "文件不存在"})

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        return jsonify({"success": True, "content": content})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/clear_data', methods=['POST'])
def clear_data():
    """清空测试数据"""
    try:
        photo_test = get_photo_test_mode()
        success = photo_test.clear_test_data()

        # 同时清空上传目录
        upload_dir = app.config['UPLOAD_FOLDER']
        for filename in os.listdir(upload_dir):
            file_path = os.path.join(upload_dir, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)

        return jsonify({"success": success, "message": "测试数据已清空"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/speak', methods=['POST'])
def text_to_speech():
    """文本转语音"""
    try:
        data = request.json
        text = data.get('text', '')

        if text:
            text2speech(text)
            return jsonify({"success": True, "message": "语音播报完成"})
        else:
            return jsonify({"success": False, "error": "没有文本内容"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """访问上传的文件"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


def run_flask():
    """运行Flask应用"""
    app.run(debug=True, host='0.0.0.0', port=5001)


if __name__ == "__main__":
    print("DeepSeek照片测试模式启动中...")
    print("访问 http://localhost:5001 使用照片测试功能")
    run_flask()