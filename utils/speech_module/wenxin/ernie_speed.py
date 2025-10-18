import requests
import json
from utils.speech_module.wenxin.prompt import *

def get_access_token():
    """
    使用 API Key，Secret Key 获取access_token，替换下列示例中的应用API Key、应用Secret Key
    """

    url = "https://aip.baidubce.com/oauth/2.0/token"

    params = {
        "grant_type": "client_credentials",
        "client_id": "7WiaQLxfREqPpJuLdOr8Fqxe",
        "client_secret": "UjYHJOvQfoWtnzAbb7XgLivnYGkDVHpX"
    }

    payload = json.dumps("")
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload, params=params)
    return response.json().get("access_token")

def chat(text,prompt):
    url = "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/ernie_speed"

    params = {
        'access_token': get_access_token()
    }

    payload = json.dumps({
        "messages": [
            {
                "role": "user",
                "content": prompt.format(text)
            }
        ]
    })
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload, params=params)

    # print(response.json()['result'])
    return response.json()['result']


if __name__ == '__main__':
    # print(destination_recognize("{我去信息工程学院}"))
    # print(chat("{我要去信息工程学院，你能帮我导航吗？}",chat_with_people))
    # print(chat("我想要去怀远小区图书馆",get_destination))
    print(chat("哈哈哈哈开始导航！阿飞发我发我发我",is_ready_to_go))