"""
CultureFlow AI Module
AI 功能：关键词提取、情感分析、推荐系统
"""

import random
import json
import sqlite3
import os
from datetime import datetime

# 关键词库
CULTURE_KEYWORDS = {
    'hiphop': ['嘻哈', 'hiphop', 'rap', '说唱', '街舞', 'breaking', 'MC', 'DJ', 'beatbox'],
    'skateboard': ['滑板', 'skate', '滑手', 'U池', '街式', 'ollie', 'flip'],
    'graffiti': ['涂鸦', 'graffiti', 'tag', '壁画', '喷漆', '艺术家'],
    'street': ['街头', 'street', 'urban', '街头文化', '亚文化'],
    'music': ['音乐', 'music', 'beat', '节奏', '采样', '制作人'],
    'fashion': ['时尚', 'fashion', '潮流', '穿搭', '品牌', '潮牌']
}

# 城市文化标签映射
CITY_TAGS = {
    'NEW YORK': ['hiphop', 'graffiti', 'skateboard'],
    'LONDON': ['hiphop', 'graffiti', 'street'],
    'TOKYO': ['skateboard', 'hiphop', 'fashion'],
    'BERLIN': ['graffiti', 'hiphop', 'street'],
    'SEOUL': ['hiphop', 'fashion', 'skateboard'],
    'LOS ANGELES': ['skateboard', 'hiphop', 'fashion'],
    'PARIS': ['graffiti', 'hiphop', 'fashion'],
    'SHANGHAI': ['hiphop', 'skateboard', 'street'],
    'SINGAPORE': ['skateboard', 'hiphop', 'street'],
    'BANGKOK': ['hiphop', 'graffiti', 'street'],
    'SYDNEY': ['skateboard', 'hiphop', 'street'],
    'DUBAI': ['fashion', 'street', 'hiphop'],
    'TORONTO': ['hiphop', 'graffiti', 'skateboard'],
    'MOSCOW': ['graffiti', 'hiphop', 'street'],
    'MEXICO CITY': ['graffiti', 'hiphop', 'street'],
    'SAO PAULO': ['graffiti', 'hiphop', 'street'],
    'CAPE TOWN': ['hiphop', 'graffiti', 'street'],
    'MUMBAI': ['hiphop', 'street', 'graffiti'],
    'MIAMI': ['skateboard', 'hiphop', 'graffiti'],
    'MEMPHIS': ['hiphop', 'music', 'street']
}

def analyze_content(text):
    """
    分析文本内容，提取文化关键词和分类
    """
    text_lower = text.lower()
    found_keywords = []
    categories = []
    
    # 关键词匹配
    for category, keywords in CULTURE_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                if keyword not in found_keywords:
                    found_keywords.append(keyword)
                if category not in categories:
                    categories.append(category)
    
    # 情感分析（简化版）
    positive_words = ['喜欢', '爱', '棒', '酷', '赞', '好', '棒', '喜欢']
    negative_words = ['讨厌', '差', '烂', '糟糕', '不喜欢', '垃圾']
    
    positive_count = sum(1 for word in positive_words if word in text)
    negative_count = sum(1 for word in negative_words if word in text)
    
    if positive_count > negative_count:
        sentiment = 'positive'
        score = min(100, 60 + positive_count * 10)
    elif negative_count > positive_count:
        sentiment = 'negative'
        score = max(0, 40 - negative_count * 10)
    else:
        sentiment = 'neutral'
        score = 50
    
    # 热度计算
    heat = random.randint(50, 100)
    
    return {
        'keywords': found_keywords,
        'categories': categories,
        'sentiment': sentiment,
        'sentiment_score': score,
        'heat': heat,
        'timestamp': datetime.now().isoformat()
    }


def detect_category(keywords):
    """
    根据关键词判断文化类别
    """
    category_priority = {
        'hiphop': 4,
        'skateboard': 3,
        'graffiti': 2,
        'street': 1,
        'music': 0,
        'fashion': 0
    }
    
    max_priority = 0
    detected = 'general'
    
    for keyword in keywords:
        for category, keywords_list in CULTURE_KEYWORDS.items():
            if keyword in keywords_list:
                if category_priority.get(category, 0) > max_priority:
                    max_priority = category_priority[category]
                    detected = category
    
    return detected


def get_recommendations(user_id=None, preferences=None, limit=5, db_path=None):
    """
    获取个性化推荐（基于数据库真实数据 + 用户行为加权）

    推荐策略：
    1. 从 cities 表读取所有城市及文化标签
    2. 从 users 表读取用户偏好
    3. 从 favorites/behaviors 表统计用户行为（收藏+浏览）
    4. 计算标签匹配分 → 基础分 → 行为加权分 → 排序取 Top N
    5. 生成基于真实数据的推荐理由

    Args:
        user_id: 用户ID（可选）
        preferences: 偏好列表（可选，如 ['hiphop', 'skateboard']）
        limit: 返回数量，默认 5
        db_path: SQLite 数据库路径（默认 backend/cultureflow.db）

    Returns:
        dict: 推荐结果
    """
    if db_path is None:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cultureflow.db')

    # 如果外部传入了绝对路径，优先使用
    # db_path 参数由 app.py 传入（见 app.py 的 ai_recommend 路由）

    # 1. 从数据库加载城市数据
    cities = _load_cities(db_path)
    if not cities:
        return {'recommendations': [], 'total': 0, 'timestamp': datetime.now().isoformat()}

    # 2. 确定用户偏好
    user_prefs = []
    if user_id:
        user_prefs = _load_user_preferences(db_path, user_id)
    if preferences:
        user_prefs = list(set(user_prefs + preferences))
    if not user_prefs:
        user_prefs = ['hiphop', 'skateboard', 'graffiti']

    # 3. 获取用户行为权重
    behavior_boosts = {}
    if user_id:
        behavior_boosts = _load_behavior_boosts(db_path, user_id)

    # 4. 计算每个城市的推荐分
    scored = []
    for city in cities:
        city_types = city.get('types', [])
        city_id = city.get('id', '')

        # 标签匹配分（Jaccard 变体：交集 / 偏好数）
        matched = [t for t in user_prefs if t in city_types]
        match_count = len(matched)
        pref_count = max(len(user_prefs), 1)
        match_score = (match_count / pref_count) * 100

        # 基础分（来自 cities.score，0-100）
        base_score = city.get('score', 50)

        # 行为加权（收藏 +5，浏览每次 +2，上限 30）
        boost = behavior_boosts.get(city_id, 0)
        boost = min(boost, 30)

        # 综合分 = 基础分×50% + 标签匹配分×35% + 行为加分
        final_score = round(base_score * 0.50 + match_score * 0.35 + boost, 1)

        # 只有有匹配或有行为权重的城市才进入推荐列表
        if final_score > 0:
            reason = _generate_reason(city, matched, boost, match_score)
            name = city.get('name', {})
            if isinstance(name, dict):
                name_zh = name.get('zh', city.get('name_en', ''))
            else:
                name_zh = str(name)

            scored.append({
                'city_id': city_id,
                'city_name': name_zh,
                'city_name_en': city.get('name_en', ''),
                'country': city.get('country', ''),
                'score': final_score,
                'base_score': base_score,
                'match_score': round(match_score, 1),
                'matched_tags': matched,
                'tags': city_types,
                'reason': reason,
                'image_url': city.get('image_url', '')
            })

    # 5. 排序：综合分降序，同分时匹配数优先
    scored.sort(key=lambda x: (x['score'], len(x['matched_tags'])), reverse=True)
    recommendations = scored[:limit]

    return {
        'recommendations': recommendations,
        'total': len(recommendations),
        'user_preferences': user_prefs,
        'timestamp': datetime.now().isoformat()
    }


# ==================== 推荐算法辅助函数 ====================

def _load_cities(db_path):
    """从数据库加载所有城市数据"""
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        rows = c.execute(
            'SELECT id, name_zh, name_en, country, score, types, image_url FROM cities'
        ).fetchall()
        conn.close()

        cities = []
        for row in rows:
            types_list = []
            if row[5]:
                try:
                    types_list = json.loads(row[5])
                except (json.JSONDecodeError, TypeError):
                    types_list = str(row[5]).split(',') if row[5] else []
            cities.append({
                'id': row[0],
                'name': {'zh': row[1], 'en': row[2]},
                'name_en': row[2],
                'country': row[3],
                'score': row[4] or 50,
                'types': types_list,
                'image_url': row[6] or ''
            })
        return cities
    except Exception as e:
        print(f"[_load_cities] 错误: {e}")
        return []


def _load_user_preferences(db_path, user_id):
    """从数据库加载用户偏好"""
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        row = c.execute('SELECT preferences FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()

        if not row or not row[0]:
            return []

        raw = row[0]
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return parsed
            elif isinstance(parsed, dict):
                # 可能是 {'preferences': [...]} 或 {'avatar': ..., 'preferences': [...]}
                return parsed.get('preferences', parsed.get('types', []))
        except (json.JSONDecodeError, TypeError):
            return str(raw).split(',')
    except Exception as e:
        print(f"[_load_user_preferences] 错误: {e}")
        return []


def _load_behavior_boosts(db_path, user_id):
    """
    从收藏和行为表加载用户行为加权

    Returns:
        dict: {city_id: boost_score}
    """
    boosts = {}

    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()

        # 收藏：每个 +5
        fav_rows = c.execute(
            'SELECT city_id FROM favorites WHERE user_id = ?',
            (user_id,)
        ).fetchall()
        for (city_id,) in fav_rows:
            boosts[city_id] = boosts.get(city_id, 0) + 5

        # 用户浏览/点击城市行为：每次 +2
        behavior_rows = c.execute(
            'SELECT target_id, COUNT(*) as cnt FROM behaviors '
            'WHERE user_id = ? AND target_type = ? AND action_type IN (?, ?) GROUP BY target_id',
            (user_id, 'city', 'view', 'click')
        ).fetchall()
        for (target_id, cnt) in behavior_rows:
            boosts[target_id] = boosts.get(target_id, 0) + cnt * 2

        conn.close()

    except Exception as e:
        print(f"[_load_behavior_boosts] 错误: {e}")

    return boosts


def _generate_reason(city, matched_tags, boost, match_score=None):
    """基于真实数据生成推荐理由"""
    name = city.get('name', {})
    if isinstance(name, dict):
        city_name = name.get('zh', city.get('name_en', ''))
    else:
        city_name = str(name)

    parts = []

    # 标签匹配理由
    if matched_tags:
        tag_names = {
            'hiphop': '嘻哈', 'skateboard': '滑板', 'graffiti': '涂鸦',
            'breaking': '霹雳舞', 'fashion': '时尚', 'street': '街头'
        }
        matched_zh = [tag_names.get(t, t) for t in matched_tags]
        if len(matched_zh) == 1:
            parts.append(f'擅长{matched_zh[0]}文化')
        elif len(matched_zh) == 2:
            parts.append(f'{matched_zh[0]}与{matched_zh[1]}文化突出')
        else:
            parts.append(f'多元文化交汇点（{"、".join(matched_zh)}）')

    # 行为理由
    if boost >= 20:
        parts.append('你经常探索的城市')
    elif boost >= 10:
        parts.append('你有收藏记录的城市')

    # 城市评分理由
    score = city.get('score', 50)
    if score >= 95:
        parts.append('全球顶级街头文化中心')
    elif score >= 85:
        parts.append('热门文化地标')
    elif score >= 70:
        parts.append('新兴文化之城')

    return '，'.join(parts) if parts else '值得探索的街头文化城市'


def analyze_trend(keyword):
    """
    分析文化趋势
    """
    trends = {
        'hiphop': {'growth': '+15%', 'heat': 85, 'regions': ['亚洲', '欧洲']},
        'skateboard': {'growth': '+22%', 'heat': 92, 'regions': ['北美', '亚洲']},
        'graffiti': {'growth': '+8%', 'heat': 65, 'regions': ['南美', '欧洲']},
        'street': {'growth': '+12%', 'heat': 78, 'regions': ['全球']}
    }
    
    return trends.get(keyword.lower(), {
        'growth': '+5%',
        'heat': 50,
        'regions': ['未知']
    })


def build_knowledge_graph():
    """
    构建知识图谱（简化版）
    """
    nodes = [
        {'id': 'hiphop', 'name': 'HipHop文化', 'type': 'culture'},
        {'id': 'skateboard', 'name': '滑板运动', 'type': 'culture'},
        {'id': 'graffiti', 'name': '涂鸦艺术', 'type': 'culture'},
        {'id': 'newyork', 'name': '纽约', 'type': 'city'},
        {'id': 'tokyo', 'name': '东京', 'type': 'city'},
        {'id': 'london', 'name': '伦敦', 'type': 'city'},
    ]
    
    edges = [
        {'source': 'hiphop', 'target': 'newyork', 'relation': '发源地'},
        {'source': 'skateboard', 'target': 'losangeles', 'relation': '发展中心'},
        {'source': 'graffiti', 'target': 'newyork', 'relation': '发源地'},
        {'source': 'hiphop', 'target': 'tokyo', 'relation': '流行地'},
        {'source': 'skateboard', 'target': 'tokyo', 'relation': '流行地'},
    ]
    
    return {
        'nodes': nodes,
        'edges': edges,
        'timestamp': datetime.now().isoformat()
    }
