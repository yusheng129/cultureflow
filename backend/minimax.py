"""
MiniMax API 集成模块
用于文化内容分析和智能推荐
"""

import requests
import json
import os
from datetime import datetime

# 加载环境变量
from dotenv import load_dotenv
load_dotenv('../.env')

# MiniMax API 配置
MINIMAX_API_KEY = os.environ.get('MINIMAX_API_KEY', '')
MINIMAX_BASE_URL = 'https://api.minimax.chat/v1'  # OpenAI compatible endpoint

# 文化相关的系统提示词
SYSTEM_PROMPT = """你是一个专业的街头文化分析师，擅长分析嘻哈、滑板、涂鸦、霹雳舞等亚文化内容。

请用中文回答用户的问题，保持简洁有趣的风格。你可以谈论：
- 全球各地的街头文化城市（纽约、东京、柏林、首尔等）
- 嘻哈、滑板、涂鸦、霹雳舞的历史和特点
- 街头文化艺术家和地标
- 文化活动和节日

请用中文回复。"""


def call_minimax_api(messages, model='MiniMax-M2.5'):
    """
    调用 MiniMax API
    
    Args:
        messages: 消息列表 [{role: user/assistant, content: str}]
        model: 模型名称，默认 abab6-chat
    
    Returns:
        dict: API 响应
    """
    if not MINIMAX_API_KEY:
        return {'error': '请设置 MINIMAX_API_KEY 环境变量'}
    
    # 使用 OpenAI 兼容的 endpoint
    url = f"{MINIMAX_BASE_URL}/chat/completions"
    
    headers = {
        'Authorization': f'Bearer {MINIMAX_API_KEY}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': model,
        'messages': messages,
        'temperature': 0.7,
        'max_tokens': 512
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        print(f"API Response: {result}")  # 调试日志
        
        if result and 'choices' in result and result['choices'] and len(result['choices']) > 0:
            return {
                'success': True,
                'content': result['choices'][0]['message']['content']
            }
        return {'error': f'API 返回格式错误: {result}'}
    
    except requests.exceptions.RequestException as e:
        return {'error': f'API 请求失败: {str(e)}'}


def analyze_culture_content(text):
    """
    分析文化内容
    
    Args:
        text: 用户输入的文本
    
    Returns:
        dict: 分析结果
    """
    messages = [
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': f'请用中文分析以下街头文化内容：\n{text}'}
    ]
    
    result = call_minimax_api(messages)
    
    if 'success' in result:
        try:
            # 尝试解析 JSON
            content = result['content']
            # 提取 JSON 部分
            if '{' in content and '}' in content:
                json_str = content[content.find('{'):content.rfind('}')+1]
                analysis = json.loads(json_str)
                return {
                    'success': True,
                    'data': {
                        'category': analysis.get('category', 'street'),
                        'keywords': analysis.get('keywords', []),
                        'sentiment': analysis.get('sentiment', 'neutral'),
                        'score': analysis.get('score', 70),
                        'recommendations': analysis.get('recommendations', []),
                        'raw_response': content
                    }
                }
            else:
                return {
                    'success': True,
                    'data': {
                        'category': 'street',
                        'keywords': text.split()[:5],
                        'sentiment': 'neutral',
                        'score': 70,
                        'recommendations': ['纽约', '洛杉矶', '东京'],
                        'raw_response': content
                    }
                }
        except json.JSONDecodeError:
            return {
                'success': True,
                'data': {
                    'category': 'street',
                    'keywords': [],
                    'sentiment': 'neutral',
                    'score': 70,
                    'recommendations': [],
                    'raw_response': result['content']
                }
            }
    return result


def generate_city_description(city_name, culture_type):
    """
    生成城市文化描述
    
    Args:
        city_name: 城市名称
        culture_type: 文化类型
    
    Returns:
        str: 生成的描述
    """
    messages = [
        {'role': 'user', 'content': f'请用50字左右描述{city_name}的{culture_type}文化特色'}
    ]
    
    result = call_minimax_api(messages)
    
    if 'success' in result:
        return result['content']
    return f'{city_name}是{culture_type}文化的重要城市之一。'


def get_recommendations_by_interest(interests):
    """
    根据用户兴趣获取城市推荐
    
    Args:
        interests: 兴趣列表 ['hiphop', 'skateboard', 'graffiti']
    
    Returns:
        list: 推荐城市列表
    """
    interests_str = '、'.join(interests)
    messages = [
        {'role': 'user', 'content': f'用户对以下街头文化感兴趣：{interests_str}，请推荐5个最适合探索这些文化的城市，用JSON数组格式返回城市名称列表'}
    ]
    
    result = call_minimax_api(messages)
    
    if 'success' in result:
        content = result['content']
        try:
            # 尝试提取JSON数组
            if '[' in content and ']' in content:
                json_str = content[content.find('['):content.rfind(']')+1]
                cities = json.loads(json_str)
                return cities
        except json.JSONDecodeError:
            pass
        return content.split('\n')[:5]
    return []


def chat_about_culture(user_message, history=None):
    """
    街头文化聊天对话
    
    Args:
        user_message: 用户消息
        history: 对话历史
    
    Returns:
        str: AI 回复
    """
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({'role': 'user', 'content': user_message})
    
    result = call_minimax_api(messages)
    
    if 'success' in result:
        return result['content']
    return '抱歉，AI 服务暂时不可用。请检查 API Key 配置。'


# 测试函数
if __name__ == '__main__':
    print("=== MiniMax API 测试 ===")
    
    if not MINIMAX_API_KEY:
        print("⚠️  未设置 MINIMAX_API_KEY 环境变量")
        print("请设置: export MINIMAX_API_KEY=your_api_key")
    else:
        # 测试内容分析
        print("\n1. 测试内容分析:")
        result = analyze_culture_content("我喜欢纽约的嘻哈音乐和涂鸦艺术")
        print(result)
        
        # 测试城市描述生成
        print("\n2. 测试城市描述生成:")
        desc = generate_city_description("东京", "滑板")
        print(desc)
