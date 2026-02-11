# app.py
import base64
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
# 延后导入重型依赖，避免因模型/网络依赖导致应用启动失败

app = Flask(__name__)
CORS(app)  # 允许所有来源的跨域请求

# 定义你的API密钥和工作区ID，建议从环境变量读取，而不是硬编码
API_KEY = "sk-f3b68a57a0944ac2853a8a8f0a5c0091"
WORKSPACE_ID = "llm-9wwwgk1jxadht7se"

@app.route("/")
def index():
    """提供前端页面"""
    return send_from_directory('.', 'index.html')

@app.route("/generate_response", methods=["POST"]) # 路由最好能体现其功能
def generate_response():
    data = request.json
    if not data or 'prompt' not in data or 'role' not in data:
        return jsonify({"error": "请求数据不完整，需要 'prompt' 和 'role'"}), 400

    prompt = data.get("prompt")
    role = data.get("role") # 从前端获取角色信息

    try:
        # 在路由内部再导入，避免应用启动阶段阻塞
        try:
            from main_qa_simple import marxism_qa  # noqa: E402
        except Exception as import_error:
            return jsonify({
                "error": "后端依赖未就绪，请先安装 test2/requirements.txt 并配置必要环境（如 ffmpeg、DashScope）",
                "detail": str(import_error)
            }), 500

        # 调用我们统一的QA函数
        audio_bytes, answer_text, reference_text = marxism_qa(
            prompt=prompt,
            role=role,
            api_key=API_KEY,
            workspace_id=WORKSPACE_ID
        )

        # 正确地将音频数据进行Base64编码
        # 注意：你的原代码中 audio_bytes 变量名写错了
        if audio_bytes:
            audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
        else:
            audio_b64 = None

        # 返回一个包含文本、参考和音频的JSON对象
        return jsonify({
            "answer": answer_text,
            "reference": reference_text,
            "audio": audio_b64  # Base64编码的MP3音频
        })

    except ValueError as e:
        # 捕获无效角色的错误
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        # 捕获其他所有可能的错误
        print(f"发生未知错误: {e}")
        return jsonify({"error": "服务器内部错误，请稍后重试"}), 500

if __name__ == '__main__':
    # 建议关闭 debug 模式，或在生产环境中使用 Gunicorn 等专业服务器
    app.run(host="0.0.0.0", port=5000)