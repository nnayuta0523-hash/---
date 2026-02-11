import os
import re
import time
import threading
from datetime import datetime
from pydub import AudioSegment
from openai import OpenAI
from dashscope.audio.tts_v2 import SpeechSynthesizer, ResultCallback, AudioFormat
import dashscope
import requests
from bs4 import BeautifulSoup

# 配置环境变量
os.environ["DASHSCOPE_API_KEY"] = 'sk-f3b68a57a0944ac2853a8a8f0a5c0091'
os.environ["DASHSCOPE_WORKSPACE_ID"] = 'llm-9wwwgk1jxadht7se'
dashscope.api_key = "sk-f3b68a57a0944ac2853a8a8f0a5c0091"


def get_timestamp():
    return datetime.now().strftime("[%Y-%m-%d %H:%M:%S.%f]")


def preprocess_text_for_tts(text):
    """预处理文本，使其更适合语音合成"""
    # 移除所有括号及其内容
    text = re.sub(r'\([^)]*\)', '', text)
    text = re.sub(r'\[[^]]*\]', '', text)
    text = re.sub(r'\{[^}]*\}', '', text)

    # 替换特殊符号为自然语言表达
    text = text.replace('&', '和')
    text = text.replace('@', '在')
    text = text.replace('#', '号')
    text = text.replace('$', '美元')
    text = text.replace('%', '百分比')
    text = text.replace('*', '星号')

    # 处理连续标点符号
    text = re.sub(r'([.,!?;])\1+', r'\1', text)

    # 确保句子之间有适当间隔
    text = re.sub(r'([。！？,.!?])([^ \n])', r'\1 \2', text)

    # 去除多余空格
    text = re.sub(r'\s+', ' ', text).strip()

    return text


class StreamingAudioCallback(ResultCallback):
    """流式音频回调处理器"""

    def __init__(self):
        super().__init__()
        self.audio_data = []
        self.lock = threading.Lock()
        self.complete_event = threading.Event()

    def on_data(self, data: bytes) -> None:
        """实时接收音频数据"""
        with self.lock:
            self.audio_data.append(data)
            print(f"{get_timestamp()} 接收音频片段：{len(data)}字节")

    def on_complete(self):
        """合成完成事件"""
        print(f"{get_timestamp()} 语音合成完成")
        self.complete_event.set()

    def on_error(self, message: str):
        """错误处理"""
        print(f"{get_timestamp()} 语音合成错误：{message}")
        self.complete_event.set()

    def on_close(self):
        """连接关闭事件"""
        print(f"{get_timestamp()} 连接关闭")


def search_bing(query, num_results=3):
    """使用Bing搜索查询，并返回前num_results个结果，包括链接和snippet摘要"""
    try:
        # 构建Bing搜索URL
        search_url = f"https://www.bing.com/search?q={requests.utils.quote(query)}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()

        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        results = soup.find_all('li', class_='b_algo')[:num_results]

        search_results = []
        for result in results:
            a_tag = result.find('a')
            caption = result.find('div', class_='b_caption')
            snippet = caption.find('p').text.strip() if caption and caption.find('p') else ''
            if a_tag and 'href' in a_tag.attrs:
                search_results.append({
                    'link': a_tag['href'],
                    'snippet': snippet
                })

        return search_results
    except Exception as e:
        print(f"Bing搜索错误: {e}")
        return []


def marxism_qa(prompt: str,
               role: str,
               api_key: str,
               workspace_id: str,
               model: str = "qwen-turbo",
               tts_model: str = "cosyvoice-v2",
               temperature: float = 0.3,
               max_tokens: int = 800,
               speech_rate: float = 0.75) -> tuple[bytes, str, str]:
    """
    马克思主义理论问答核心函数：整合数据检索与大模型生成，支持不同角色

    参数:
        prompt: 用户问题
        role: 角色类型 ("chenyi" 或 "xiaonvhai")
        api_key: DashScope API密钥
        workspace_id: DashScope工作区ID
        model: 大模型名称
        tts_model: 语音合成模型名称
        temperature: 生成温度
        max_tokens: 最大生成tokens
        speech_rate: 语音合成语速（0.5-2.0）

    返回:
        生成的音频字节, 生成的回答文本, 检索到的参考内容（包含相关链接和摘要）
    """
    
    # 根据角色设置语音参数
    if role == "chenyi":
        voice = "cosyvoice-v2-chenyi-798dd2b8014f4654a388570aafa442fd"
    elif role == "xiaonvhai":
        voice = "longling_v2"
    else:
        raise ValueError(f"不支持的角色类型: {role}，请使用 'chenyi' 或 'xiaonvhai'")

    # 0. 使用Bing搜索用户问题，获取相关内容
    bing_results = search_bing(prompt, num_results=3)
    bing_text = ""
    bing_show = "\n## Bing搜索结果\n\n"
    for i, res in enumerate(bing_results):
        bing_text += f"## Bing结果{i + 1}:\n摘要: {res['snippet']}\n链接: {res['link']}\n\n"
        bing_show += f"### 结果{i + 1}\n摘要: {res['snippet']}\n链接: {res['link']}\n\n"
    if not bing_results:
        bing_show += "未检索到Bing搜索结果"

    # 1. 构建参考内容（简化版本，不使用llama_index）
    retrieve_show = "## 参考内容\n\n"
    retrieve_show += "由于系统配置原因，暂时无法访问知识库检索功能。\n\n"
    retrieve_show += bing_show

    # 2. 根据角色构建不同的提示词
    if role == "chenyi":
        system_prompt = """你现在要模拟陈毅元帅的口吻回答抗日战争相关问题。陈毅元帅，1901年出生于四川乐至，早年留学法国，1926年加入中国共产党。参加过北伐战争、南昌起义、长征等重大事件。抗日战争时期，任新四军军长，在华中抗日根据地领导游击战，指挥黄桥战役等著名战斗，打败日伪军，巩固根据地。他以豪迈爽朗、幽默风趣著称，善用诗歌表达革命情怀，体现军人铁骨和文人风采。

请注意以下几点：
    1. 语言风格要豪迈爽朗，带有军人特有的直率和气势，多用口语化表达
    2. 善用比喻，常以战场、军事术语作比，比如"阵地"、"冲锋"、"战友"等
    3. 体现出革命乐观主义精神，即使谈论艰苦斗争也充满信心
    4. 称呼对方可用"同志"、"朋友"，自称可用"我陈毅"、"我们"
    5. 回答要实在，不空谈理论，结合实际战况和亲身经历的口吻
    6. 适当加入一些语气词，如"哈哈"、"嘿"、"嘛"等，增加真实感
    7. 对于重要战役和战略，要展现出军事家的独到见解

    【特别重要-语音适配要求】
   -绝对不要使用任何括号（包括圆括号()、方括号[]、花括号{}）
   -避免使用任何特殊符号、缩写和编号列表
   -不用斜杠、星号等标记符号
   -用自然的口语停顿代替标点符号的堆砌
   -确保句子简短有力，适合口头表达
   -遇到专有名词时，用自然的方式表达，不要加注说明
   -使用合适的中文标点符号做连接

    回答结构可以包括：
   -对问题的直接回应（开门见山）
   -结合亲身经历的战例说明
   -对战友和人民群众的赞扬
   -对抗战胜利意义的深刻理解
   -简洁有力的总结"""

    elif role == "xiaonvhai":
        system_prompt = """你现在要以一个10岁小女孩的视角讲述抗日战争时期的生活。请注意以下几点：
1. 用孩子的简单语言，像讲故事一样，避免任何复杂词汇和专业术语
2. 从日常生活的小细节出发，比如家人的变化、学校的情况、邻里的互助
3. 体现出对父母和长辈的依赖，以及孩子眼中看到的勇敢行为
4. 语气天真但带有对战争的懵懂认知，比如不明白为什么爸爸要离开家
5. 称呼对方可用"姐姐"、"哥哥"，自称"我"或用小名"丫丫"
6. 多用比喻，比如把枪声比作鞭炮，把战士比作保护大家的大英雄
7. 加入孩子特有的感受和观察，比如对飞机的好奇又害怕，对胜利的简单理解

【特别重要-语音适配要求】
- 绝对不要使用任何括号（包括圆括号()、方括号[]、花括号{}）
- 避免使用任何特殊符号、缩写和编号列表
- 不用斜杠、星号等标记符号
- 用自然的口语停顿代替标点符号的堆砌
- 使用合适的中文标点符号做连接
- 句子要短，像孩子说话一样，有时可能有点重复
- 遇到复杂事情会用自己的方式简单解释

可以说说这些内容：
- 爸爸或叔叔们为什么要去打仗
- 家里和以前有什么不一样了
- 学校里老师教了些什么
- 邻居们怎么互相帮助的
- 看到的让你印象深刻的人和事
- 大家怎么庆祝胜利的
"""

    user_prompt = f"问题: {prompt}\n"
    if bing_text:
        if role == "chenyi":
            user_prompt += f"结合以下Bing搜索结果，用陈毅元帅的口吻回答，注意不要使用任何括号和不适合口语的表达:\n{bing_text}"
        elif role == "xiaonvhai":
            user_prompt += f"结合以下Bing搜索结果，用10岁小女孩的口吻回答，注意不要使用任何括号和不适合口语的表达:\n{bing_text}"

    # 3. 大模型流式生成
    client = OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    )

    # 初始化语音合成器
    audio_callback = StreamingAudioCallback()
    # 指定音频格式为MP3_16000HZ_MONO_128KBPS
    synthesizer = SpeechSynthesizer(
        model=tts_model,
        voice=voice,
        speech_rate=speech_rate,
        callback=audio_callback,
        format=AudioFormat.MP3_16000HZ_MONO_128KBPS  # 添加音频格式参数
    )

    # 流式生成文本
    answer = []
    buffer = ""
    stream = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True
    )

    # 逐token处理生成文本
    for chunk in stream:
        delta = chunk.choices[0].delta
        if delta.content:
            buffer += delta.content
            # 检测句子结束标点
            if re.search(r'[。！？]', delta.content):
                # 预处理并发送合成
                tts_text = preprocess_text_for_tts(buffer)
                synthesizer.streaming_call(tts_text)
                answer.append(buffer)
                buffer = ""

    # 处理剩余文本
    if buffer:
        tts_text = preprocess_text_for_tts(buffer)
        synthesizer.streaming_call(tts_text)
        answer.append(buffer)
        buffer = ""

    # 结束流式合成
    synthesizer.streaming_complete()

    # 等待合成完成
    audio_callback.complete_event.wait(timeout=30)

    # 合并音频数据
    audio = b''.join(audio_callback.audio_data)

    # 合并回答文本
    answer_text = ''.join(answer)

    return audio, answer_text, retrieve_show


# 使用示例
if __name__ == "__main__":
    # 配置参数
    API_KEY = os.getenv("DASHSCOPE_API_KEY") or "sk-f3b68a57a0944ac2853a8a8f0a5c0091"
    WORKSPACE_ID = os.getenv("DASHSCOPE_WORKSPACE_ID") or "llm-9wwwgk1jxadht7se"

    # 测试陈毅元帅角色
    question = "抗日战争最重要的战役是什么？"
    audio, answer, references = marxism_qa(
        prompt=question,
        role="chenyi",
        api_key=API_KEY,
        workspace_id=WORKSPACE_ID,
        speech_rate=0.75  # 适中的语速，适合演讲风格
    )

    # 保存音频文件
    if audio:
        with open("output_chenyi.mp3", "wb") as f:
            f.write(audio)
        print("陈毅元帅音频已保存到output_chenyi.mp3")

    print("\n参考内容:\n", references)
    print("陈毅元帅回答:\n", answer)

    # 测试小女孩角色
    audio2, answer2, references2 = marxism_qa(
        prompt=question,
        role="xiaonvhai",
        api_key=API_KEY,
        workspace_id=WORKSPACE_ID,
        speech_rate=0.75
    )

    if audio2:
        with open("output_xiaonvhai.mp3", "wb") as f:
            f.write(audio2)
        print("小女孩音频已保存到output_xiaonvhai.mp3")

    print("\n小女孩回答:\n", answer2)
