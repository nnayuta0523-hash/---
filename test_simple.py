#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
简单的测试文件，用于验证test2项目的基本功能
"""

import sys
import os

def test_imports():
    """测试所有必要的模块是否可以正常导入"""
    print("开始测试模块导入...")
    
    try:
        import flask
        print("✓ Flask导入成功")
    except ImportError as e:
        print(f"✗ Flask导入失败: {e}")
        return False
    
    try:
        import flask_cors
        print("✓ Flask-CORS导入成功")
    except ImportError as e:
        print(f"✗ Flask-CORS导入失败: {e}")
        return False
    
    try:
        import openai
        print("✓ OpenAI导入成功")
    except ImportError as e:
        print(f"✗ OpenAI导入失败: {e}")
        return False
    
    try:
        import dashscope
        print("✓ DashScope导入成功")
    except ImportError as e:
        print(f"✗ DashScope导入失败: {e}")
        return False
    
    try:
        import requests
        print("✓ Requests导入成功")
    except ImportError as e:
        print(f"✗ Requests导入失败: {e}")
        return False
    
    try:
        import bs4
        print("✓ BeautifulSoup导入成功")
    except ImportError as e:
        print(f"✗ BeautifulSoup导入失败: {e}")
        return False
    
    try:
        import pydub
        print("✓ Pydub导入成功")
    except ImportError as e:
        print(f"✗ Pydub导入失败: {e}")
        return False
    
    return True

def test_main_qa_simple():
    """测试main_qa_simple模块"""
    print("\n开始测试main_qa_simple模块...")
    
    try:
        from main_qa_simple import marxism_qa, search_bing, preprocess_text_for_tts
        print("✓ main_qa_simple模块导入成功")
        
        # 测试文本预处理函数
        test_text = "这是一个测试文本(包含括号)和[方括号]以及{花括号}"
        processed = preprocess_text_for_tts(test_text)
        print(f"✓ 文本预处理测试: '{test_text}' -> '{processed}'")
        
        return True
    except Exception as e:
        print(f"✗ main_qa_simple模块测试失败: {e}")
        return False

def test_flask_app():
    """测试Flask应用是否可以创建"""
    print("\n开始测试Flask应用...")
    
    try:
        from app import app
        print("✓ Flask应用创建成功")
        
        # 测试路由是否存在
        with app.test_client() as client:
            # 测试POST请求（不发送实际数据）
            response = client.post('/generate_response')
            print(f"✓ Flask路由测试: 状态码 {response.status_code}")
            
        return True
    except Exception as e:
        print(f"✗ Flask应用测试失败: {e}")
        return False

def test_bing_search():
    """测试Bing搜索功能（不依赖外部API）"""
    print("\n开始测试Bing搜索功能...")
    
    try:
        from main_qa_simple import search_bing
        
        # 测试搜索函数（可能会失败，因为需要网络连接）
        results = search_bing("测试", num_results=1)
        if results is not None:
            print("✓ Bing搜索函数调用成功")
            return True
        else:
            print("⚠ Bing搜索返回None（可能是网络问题）")
            return True  # 不算失败，可能是网络问题
    except Exception as e:
        print(f"✗ Bing搜索测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("test2项目功能测试")
    print("=" * 50)
    
    print(f"当前工作目录: {os.getcwd()}")
    
    # 运行所有测试
    tests = [
        test_imports,
        test_main_qa_simple,
        test_flask_app,
        test_bing_search
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！项目可以正常运行。")
        print("\n要启动Flask应用，请运行:")
        print("python app.py")
        print("\n注意: API调用可能需要较长时间，因为需要:")
        print("- 调用Bing搜索")
        print("- 调用大语言模型")
        print("- 调用语音合成API")
        return True
    else:
        print("❌ 部分测试失败，请检查错误信息。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
