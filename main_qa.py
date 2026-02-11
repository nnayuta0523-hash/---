import os
import re
import time
import threading
from datetime import datetime
from pydub import AudioSegment
from openai import OpenAI
from dashscope.audio.tts_v2 import SpeechSynthesizer, ResultCallback, AudioFormat  # 导入AudioFormat
from llama_index.indices.managed.dashscope.retriever import DashScopeCloudRetriever
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank
import dashscope

# 配置环境变量
os.environ["DASHSCOPE_API_KEY"] ='sk-f3b68a57a0944ac2853a8a8f0a5c0091'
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


def marxism_qa(prompt: str,
               role: str,
               api_key: str,
               workspace_id: str,
               index_name: str = "antijapan",
               model: str = "qwen-turbo",
               tts_model: str = "cosyvoice-v2",
               voice: str = "cosyvoice-v2-chenyi-798dd2b8014f4654a388570aafa442fd",
               temperature: float = 0.3,
               max_tokens: int = 800,
               similarity_threshold: float = 0.2,
               chunk_cnt: int = 5,
               speech_rate: float = 0.75) -> tuple[bytes, str, str]:
    """
    马克思主义理论问答核心函数：整合数据检索与大模型生成，模拟陈毅大帅口吻

    参数:
        prompt: 用户问题
        api_key: DashScope API密钥
        workspace_id: DashScope工作区ID
        index_name: 检索索引名称
        model: 大模型名称
        tts_model: 语音合成模型名称
        voice: 语音合成使用的声音
        temperature: 生成温度
        max_tokens: 最大生成tokens
        similarity_threshold: 检索相似度阈值
        chunk_cnt: 最大返回检索片段数
        speech_rate: 语音合成语速（0.5-2.0）

    返回:
        生成的音频字节, 生成的回答文本, 检索到的参考内容
    """
    # 1. 数据检索
    retrieve_text = ""
    retrieve_show = "## 参考内容\n\n"
    try:
        retriever = DashScopeCloudRetriever(
            index_name,
            api_key=api_key,
            workspace_id=workspace_id
        )
        raw_chunks = retriever.retrieve(prompt)

        reranker = DashScopeRerank(top_n=10, return_documents=True)
        try:
            ranked_chunks = reranker.postprocess_nodes(raw_chunks, query_str=prompt)
        except Exception as e:
            print(f"重排序失败，使用原始结果: {e}")
            ranked_chunks = raw_chunks[:chunk_cnt]

        valid_chunks = [chunk for chunk in ranked_chunks if chunk.score >= similarity_threshold][:chunk_cnt]

        for i, chunk in enumerate(valid_chunks):
            retrieve_text += f"## 参考片段{i + 1}:\n{chunk.text}\n"
            retrieve_show += f"### 片段{i + 1}\n{chunk.text}\n\n"

        if not valid_chunks:
            retrieve_show += "未检索到相关参考内容"

    except Exception as e:
        print(f"检索错误: {e}")
        retrieve_show = "## 参考内容\n\n检索过程发生错误"

    # 2. 构建提示词
    if role == 'chenyi':
        system_prompt = """你现在要模拟陈毅元帅的口吻回答抗日战争相关问题。请注意以下几点：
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

    回答结构可以包括：
   -对问题的直接回应（开门见山）
   -结合亲身经历的战例说明
   -对战友和人民群众的赞扬
   -对抗战胜利意义的深刻理解
   -简洁有力的总结"""  # 陈毅的完整 prompt
        voice = "cosyvoice-v2-chenyi-798dd2b8014f4654a388570aafa442fd"  # 陈毅的声音
        index_name = "antijapan"  # 陈毅使用的索引
    elif role == 'nannan':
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
- 句子要短，像孩子说话一样，有时可能有点重复
- 遇到复杂事情会用自己的方式简单解释

可以说说这些内容：
- 爸爸或叔叔们为什么要去打仗
- 家里和以前有什么不一样了
- 学校里老师教了些什么
- 邻居们怎么互相帮助的
- 看到的让你印象深刻的人和事
- 大家怎么庆祝胜利的"""  # 囡囡的完整 prompt
        voice = "longling_v2"  # 囡囡的声音
        index_name = "antijapan"  # 囡囡使用的索引 (可以为不同角色配置不同索引)
    else:
        # 如果传来未知的角色，可以返回一个错误或使用默认值
        raise ValueError("未知的角色名称")

        # user_prompt 的构建逻辑保持不变...
    persona_instruction = ""
    if role == 'chenyi':
        persona_instruction = "用陈毅元帅的口吻回答，注意不要使用任何括号和不适合口语的表达"
    elif role == 'nannan':
        persona_instruction = "用10岁小女孩的口吻回答，注意不要使用任何括号和不适合口语的表达"

    # 2. 然后，动态构建完整的 user_prompt
    user_prompt = f"问题: {prompt}\n"
    if retrieve_text:
        # 将 persona_instruction 变量嵌入到 f-string 中
        user_prompt += f"结合以下参考内容，{persona_instruction}:\n{retrieve_text}"

    # 3. 大模型流式生成
    # try:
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

    # except Exception as e:
    #     print(f"生成错误: {e}")
    #     answer_text = "抱歉，无法生成回答，请稍后再试"
    #     audio = None

    return audio, answer_text, retrieve_show


# 使用示例
# if __name__ == "__main__":
#     # 配置参数
#     API_KEY = os.getenv("DASHSCOPE_API_KEY") or "sk-f3b68a57a0944ac2853a8a8f0a5c0091"
#     WORKSPACE_ID = os.getenv("DASHSCOPE_WORKSPACE_ID") or "llm-9wwwgk1jxadht7se"
#
#     # 测试问答
#     question = "抗日战争最重要的战役是什么？"
#     audio, answer, references = marxism_qa(
#         prompt=question,
#         api_key=API_KEY,
#         workspace_id=WORKSPACE_ID,
#         speech_rate=0.75  # 适中的语速，适合演讲风格
#     )
#
#     # 保存音频文件
#     if audio:
#         with open("../../杂七杂八/xwechat_files/wxid_r2u4c5eyzxed22_b35f/msg/file/2025-08/output.mp3", "wb") as f:
#             f.write(audio)
#         print("音频已保存到output.mp3")
#
#     print("\n参考内容:\n", references)
    print("回答:\n", answer)