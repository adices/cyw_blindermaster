from ultralytics import YOLO
import json
from utils.speech_module.Baidu_Text_transAPI import translate


def yolo_detect(color_img):
    model = YOLO('yolov8n.pt')
    results = model.predict(color_img, save=False)

    result_json = json.loads(results[0].tojson())
    # print(result_json[0]['name'])
    try:
        obstacle = result_json[0]['name']
    except Exception:
        obstacle = "no obstacle"
    # 英文翻译为中文
    obstacle_zh = translate(obstacle)
    return obstacle_zh

if __name__ == '__main__':
    print(yolo_detect("img.png"))