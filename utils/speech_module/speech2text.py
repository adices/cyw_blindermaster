import base64
import json
import urllib
import requests

from utils.getRootPath import getRootPath

API_KEY = "Y5mOSKhvxmkV7KmsXOuVufgi"
SECRET_KEY = "l0dxl13fx00Ka8KatfQ556O1v8udCyPa"


# 语音转文字
def speech2text(audio_file):
    url = "https://vop.baidu.com/server_api"

    # 统计本地音频字节数
    wav_file_path = audio_file
    with open(wav_file_path, "rb") as file:
        wav_byte_length = len(file.read())
    file.close()

    speech = get_file_content_as_base64(audio_file)

    # speech 可以通过 get_file_content_as_base64("C:\fakepath\test.wav",False) 方法获取
    payload = json.dumps({
        "format": "wav",
        "rate": 16000,
        "channel": 1,
        "cuid": "J9RsQZknO16jfcM5h34NJMJvBxeDWUXf",
        "token": get_access_token(),
        "speech": speech,
        "len": wav_byte_length
    })
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload)
    data = response.json()
    return data['result']


def get_file_content_as_base64(path, urlencoded=False):
    """
    获取文件base64编码
    :param path: 文件路径
    :param urlencoded: 是否对结果进行urlencoded
    :return: base64编码信息
    """
    with open(path, "rb") as f:
        content = base64.b64encode(f.read()).decode("utf8")
        if urlencoded:
            content = urllib.parse.quote_plus(content)
    return content


def get_access_token():
    """
    使用 AK，SK 生成鉴权签名（Access Token）
    :return: access_token，或是None(如果错误)
    """
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {"grant_type": "client_credentials", "client_id": API_KEY, "client_secret": SECRET_KEY}
    return str(requests.post(url, params=params).json().get("access_token"))

# 语音转文字
if __name__ == '__main__':
    root_path = getRootPath()
    print(speech2text(root_path+"\\utils\\audio_input\\audio_save\\test.wav"))
