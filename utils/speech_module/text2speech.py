import tempfile
from urllib.parse import quote
import requests
import os
import time
from utils.speech_module.sound import play_audio, play_audio_alternative
from utils.getRootPath import getRootPath

API_KEY = "Y5mOSKhvxmkV7KmsXOuVufgi"
SECRET_KEY = "l0dxl13fx00Ka8KatfQ556O1v8udCyPa"


def text2speech(original_string, retry_count=3):
    """
    文本转语音，增加重试机制
    """
    for attempt in range(retry_count):
        try:
            print(f"文本转语音尝试 {attempt + 1}/{retry_count}: {original_string}")

            # 第一次 URL 编码
            first_encoded_string = quote(original_string, safe='')

            url = "https://tsn.baidu.com/text2audio"

            tex = first_encoded_string
            token = get_access_token()
            cuid = 'fLAvSIEGkCR49tnY14PlwLXOX5kHmwXk'
            payload = {
                'tex': tex,
                'tok': token,
                'cuid': cuid,
                'ctp': '1',
                'lan': 'zh',
                'spd': '5',
                'pit': '5',
                'vol': '5',
                'per': '0',
                'aue': '6'
            }
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': '*/*'
            }

            response = requests.request("POST", url, headers=headers, data=payload, timeout=30)

            # 检查响应的 Content-Type 是否以 "audio" 开头
            content_type = response.headers.get('Content-Type', '')
            if content_type.startswith('audio'):
                # 创建临时文件
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                    temp_file_path = f.name
                    # 将音频数据写入临时文件
                    f.write(response.content)
                    print(f"临时WAV文件已保存为: {temp_file_path}")

                # 播放临时文件，增加延迟确保文件写入完成
                time.sleep(0.5)

                # 尝试主播放方案
                success = play_audio(temp_file_path)

                if not success:
                    print("主播放方案失败，尝试备选方案...")
                    play_audio_alternative(temp_file_path)

                # 清理临时文件
                try:
                    os.unlink(temp_file_path)
                    print(f"临时文件已清理: {temp_file_path}")
                except:
                    pass

                return True
            else:
                print(f"未收到音频数据，响应类型: {content_type}")
                print(f"响应内容: {response.text}")

        except Exception as e:
            print(f"文本转语音尝试 {attempt + 1} 失败: {e}")
            if attempt < retry_count - 1:
                print("等待2秒后重试...")
                time.sleep(2)
            else:
                print("所有重试均失败")

    return False


def get_access_token():
    """
    使用 AK，SK 生成鉴权签名（Access Token）
    """
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {"grant_type": "client_credentials", "client_id": API_KEY, "client_secret": SECRET_KEY}
    try:
        response = requests.post(url, params=params, timeout=10)
        return str(response.json().get("access_token"))
    except Exception as e:
        print(f"获取access_token失败: {e}")
        return ""


# 文字转语音
if __name__ == '__main__':
    text2speech("测试语音播报功能")