import ollama
chat_with_people="指令:给你的输入:{}，这段话是盲人用户说的，你需要模拟一个温柔，但是语言简洁的助手来回复这句话，这是一个人机交互场景。回复请尽量简洁, 30 到 50 个字左右。"

get_destination=("指令:在给你的输入文字:{}中，提取出说话的人想要前往的目的地。背景信息:在导航过程中，给你的大括号中的文字是通过语音识别获得的要导"
                           "航的人说的话。补充数据:地点越简洁越好，最好是一个单词才能保证地点的唯一性。输出格式:一个包含目的地的单词，不要包含句号逗号等标"
                           "点符号，不要以‘目的地：xxx。’这样的格式返回，不能超出10个字")

is_ready_to_go="指令:在给你的输入文字:{}中，判断是否开始导航。背景信息：输入的文字是通过语音转成文字的，可能包含一些无关的干扰行的输入，所以只要你捕捉到任何有关开始导航的信息，即认为开始导航。输出格式：只要一个汉字，只能是：是或否，不要包含句号等标点符号，以及其他任何信息。"
transfer_to_chinese="指令:在给你的输入文字:{}中，可能会含有英文，将其中的英文全部翻译成汉语"

def chat(text,promopt):
    print(promopt.format(text))
    res=ollama.chat(model="qwen2:1.5b",stream=False,messages=[{"role": "user","content": promopt.format(text)}],options={"temperature":0})
    return res.message.content




if __name__ == "__main__":
    # chat("aaaa开始导航不不不hhhh",is_ready_to_go)
    # chat("我想去宁夏大学信息工程学院",get_destination)
    # chat("你可以帮助我去宁夏大学信息工程学院吗？",chat_with_people)
    print(chat("注意，前方有person。",transfer_to_chinese))