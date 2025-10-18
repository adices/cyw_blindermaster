import random
from hashlib import md5

import requests


def make_md5(s, encoding='utf-8'):
    return md5(s.encode(encoding)).hexdigest()


def translate(origin_text):
    # Set your own appid/appkey.
    appid = '20240305001983932'
    appkey = 'oSoNKWI0mMG9wCiOFHZT'

    # For list of language codes, please refer to `https://api.fanyi.baidu.com/doc/21`
    from_lang = 'en'
    to_lang = 'zh'

    endpoint = 'https://fanyi-api.baidu.com'
    path = '/api/trans/vip/translate'
    url = endpoint + path

    # query = 'Hello World! This is 1st paragraph.'

    # Generate salt and sign

    salt = random.randint(32768, 65536)
    sign = make_md5(appid + origin_text + str(salt) + appkey)

    # Build request
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    payload = {'appid': appid, 'q': origin_text, 'from': from_lang, 'to': to_lang, 'salt': salt, 'sign': sign}

    # Send request
    r = requests.post(url, params=payload, headers=headers)
    result = r.json()

    # Show response
    # print(json.dumps(result, indent=4, ensure_ascii=False))
    result_text = result['trans_result'][0]['dst']

    # print(result_text)
    return result_text

#中英文翻译
if __name__ == '__main__':
    print(translate('person'))
