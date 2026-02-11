# AI角色对话助手

一个支持多种角色的智能问答系统，集成了语音合成、大语言模型和网络搜索功能。

## 功能特性

- 🤖 支持多种AI角色（陈毅元帅、小女孩等）
- 🎤 实时语音合成和播放
- 🔍 智能网络搜索和信息检索
- 🌐 Web界面，支持跨平台访问
- 🎭 角色扮演，提供沉浸式对话体验

## 系统要求

- Python 3.8+
- 网络连接（用于API调用和搜索）
- 音频播放设备

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd test2
```

### 2. 安装依赖

#### 使用pip（推荐）

```bash
# 安装生产环境依赖
pip install -r requirements.txt

# 安装开发环境依赖（可选）
pip install -r requirements-dev.txt

# 安装最小依赖版本
pip install -r requirements-minimal.txt
```

#### 使用pipenv

```bash
# 安装pipenv（如果未安装）
pip install pipenv

# 安装依赖
pipenv install
pipenv install --dev  # 开发依赖
```

#### 使用conda

```bash
# 创建新环境
conda create -n ai-role-chat python=3.8
conda activate ai-role-chat

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件：

```bash
# API配置
DASHSCOPE_API_KEY=your_api_key_here
DASHSCOPE_WORKSPACE_ID=your_workspace_id_here

# 可选配置
FLASK_ENV=development
FLASK_DEBUG=1
```

### 4. 运行应用

```bash
# 启动Flask服务器
python app.py

# 或者使用Flask命令
export FLASK_APP=app.py
flask run
```

### 5. 访问应用

打开浏览器访问：http://localhost:5000

## 项目结构

```
test2/
├── app.py                 # Flask主应用
├── main_qa_simple.py      # 核心问答逻辑
├── main_qa.py            # 完整版问答逻辑
├── chenyi_v4.py          # 陈毅角色实现
├── xiaonvhai_v2.py       # 小女孩角色实现
├── test_simple.py         # 测试文件
├── index.html             # Web界面
├── requirements.txt       # 生产环境依赖
├── requirements-dev.txt   # 开发环境依赖
├── requirements-minimal.txt # 最小依赖
├── setup.py              # 安装配置
├── pyproject.toml        # 现代Python项目配置
├── Pipfile               # pipenv配置
└── README.md             # 项目说明
```

## 使用方法

### Web界面

1. 选择角色（陈毅元帅或小女孩）
2. 输入问题
3. 点击发送
4. 等待AI回答和语音合成

### 编程接口

```python
from main_qa_simple import marxism_qa

# 调用问答函数
audio, answer, references = marxism_qa(
    prompt="你的问题",
    role="chenyi",  # 或 "xiaonvhai"
    api_key="your_api_key",
    workspace_id="your_workspace_id"
)
```

## 配置说明

### 角色配置

- `chenyi`: 陈毅元帅角色，豪迈爽朗的军人风格
- `xiaonvhai`: 小女孩角色，天真可爱的儿童视角

### 语音参数

- `speech_rate`: 语速控制（0.5-2.0）
- `tts_model`: 语音合成模型
- `voice`: 角色专属语音

## 开发指南

### 运行测试

```bash
# 运行所有测试
python test_simple.py

# 使用pytest（如果安装了）
pytest

# 运行特定测试
pytest test_simple.py::test_imports
```

### 代码格式化

```bash
# 使用black格式化代码
black .

# 使用isort排序导入
isort .
```

### 代码检查

```bash
# 使用flake8检查代码风格
flake8 .

# 使用mypy进行类型检查
mypy .
```

## 故障排除

### 常见问题

1. **API密钥错误**
   - 检查环境变量设置
   - 确认API密钥有效性

2. **依赖安装失败**
   - 升级pip: `pip install --upgrade pip`
   - 使用虚拟环境隔离依赖

3. **音频播放问题**
   - 检查系统音频设置
   - 确认pydub依赖正确安装

4. **网络连接问题**
   - 检查防火墙设置
   - 确认网络代理配置

### 日志查看

应用运行时会输出详细的日志信息，包括：
- API调用状态
- 语音合成进度
- 错误和警告信息

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

- 项目主页: [GitHub Repository]
- 问题反馈: [Issues]
- 邮箱: ai@example.com

## 更新日志

### v1.0.0
- 初始版本发布
- 支持陈毅元帅和小女孩角色
- 集成语音合成功能
- Web界面支持
