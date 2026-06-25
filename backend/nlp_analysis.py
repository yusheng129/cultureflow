"""
NLP 文化内容分析模块
用于分析文本中的街头文化元素

基于结巴分词实现：
- 文化类型分类
- 关键词提取（TF-IDF）
- 情感分析
- 实体识别（城市、艺术家）
"""

import jieba
import jieba.analyse
from collections import Counter
import re
import os

class CultureNLPAnalyzer:
    """街头文化NLP分析器"""

    def __init__(self):
        # 文化关键词词典
        self.culture_keywords = {
            'hiphop': [
                '说唱', '嘻哈', 'rap', 'hiphop', 'mc', 'dj',
                'beatbox', 'freestyle', 'battle', 'cypher',
                '韵脚', '押韵', '地下', '地上', 'trap', 'boom bap',
                'beat', 'mix', 'scratch', 'party', '饶舌', 'hip-hop'
            ],
            'skateboard': [
                '滑板', 'skate', '板仔', 'ollie', 'kickflip',
                '滑板公园', '板场', 'deck', 'trucks', 'wheels',
                'halfpipe', 'vert', 'street', '碗池', '技巧',
                '滑手', 'U池', '街式', '杆子', '台阶', 'flip',
                'grind', 'slide', 'manual'
            ],
            'graffiti': [
                '涂鸦', '喷漆', 'graffiti', 'street art', 'tag',
                'bombing', 'piece', 'throw-up', 'wildstyle',
                '墙绘', '街头艺术', '喷罐', 'marker', 'stencil',
                'artwork', ' mural', 'spray', 'caps', 'outline'
            ],
            'breaking': [
                '霹雳舞', 'breaking', 'bboy', 'bgirl', 'breakdance',
                'toprock', 'downrock', 'freeze', 'power move',
                'battle', 'crew', 'cypher', '地板动作', '风车',
                '托马斯', '1990', '2000', 'float', 'windmill',
                'swipe', 'headspin', 'footwork'
            ],
            'street': [
                '街头', 'street', 'urban', '街头文化', '亚文化',
                '潮流', '酷', '街头风', 'hipster', 'vintage'
            ],
            'fashion': [
                '时尚', 'fashion', '潮流', '穿搭', '品牌', '潮牌',
                'sneaker', '球鞋', '联名', '限量', 'Supreme', 'Nike',
                'adidas', 'vans', 'stussy', 'palace', 'off-white'
            ]
        }

        # 停用词表
        self.stopwords = set([
            '的', '了', '是', '在', '我', '有', '和', '就', '不', '人',
            '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
            '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '么',
            '他', '她', '它', '们', '这个', '那个', '什么', '怎么', '为什么',
            '可以', '可能', '应该', '但是', '因为', '所以', '如果', '虽然',
            '吧', '啊', '呢', '吗', '哦', '嗯', '哈', '呀', '嘛', '啦'
        ])

        # 城市名称库
        self.cities = [
            '纽约', '洛杉矶', '伦敦', '东京', '柏林', '首尔', '上海', '香港',
            '巴黎', '米兰', '罗马', '马德里', '巴塞罗那', '阿姆斯特丹', '斯德哥尔摩',
            '悉尼', '墨尔本', '新加坡', '曼谷', '迪拜', '孟买', '圣保罗', '布宜诺斯艾利斯',
            '墨西哥城', '多伦多', '温哥华', '旧金山', '迈阿密', '拉斯维加斯', '西雅图',
            '亚特兰大', '新奥尔良', '底特律', '芝加哥', '波士顿', '费城',
            '北京', '广州', '深圳', '成都', '武汉', '西安', '杭州', '南京', '重庆',
            '台湾', '台北', '高雄', '香港', '澳门',
            'NEW YORK', 'LOS ANGELES', 'LONDON', 'TOKYO', 'BERLIN', 'SEOUL',
            'SHANGHAI', 'PARIS', 'SINGAPORE', 'BANGKOK', 'SYDNEY', 'DUBAI'
        ]

        # 艺术家类型关键词
        self.artist_type_keywords = {
            'rapper': ['rapper', '说唱歌手', 'mc', 'Rapper'],
            'dancer': ['dancer', '舞者', 'bboy', 'bgirl', 'B-Boy', 'B-Girl'],
            'graffiti_artist': ['graffiti', '涂鸦艺术家', 'writer'],
            'skater': ['skater', '滑手', 'pro skater']
        }

        # 加载自定义词典
        self._load_custom_dict()

    def _load_custom_dict(self):
        """加载街头文化专业词汇到jieba词典"""
        for keywords in self.culture_keywords.values():
            for keyword in keywords:
                jieba.add_word(keyword)

        # 添加多词组合
        compound_words = [
            '街头文化', '嘻哈文化', '滑板运动', '涂鸦艺术', '霹雳舞',
            '说唱歌手', '滑板公园', 'hip-hop', 'breakdance',
            '极限运动', '街头风格', '潮流文化', '地下文化'
        ]
        for word in compound_words:
            jieba.add_word(word)

    def preprocess_text(self, text):
        """文本预处理"""
        if not text:
            return ""

        # 转小写（保留英文）
        text = text.lower().strip()

        # 去除多余空白
        text = re.sub(r'\s+', ' ', text)

        # 去除特殊字符（保留中文、英文、数字）
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', text)

        return text

    def tokenize(self, text):
        """分词"""
        text = self.preprocess_text(text)
        words = jieba.lcut(text)

        # 过滤停用词和单字符
        words = [w for w in words if w not in self.stopwords and len(w) > 1]

        return words

    def analyze_text(self, text):
        """
        分析文本的文化属性

        Args:
            text: 待分析文本

        Returns:
            dict: 分析结果
        """
        if not text:
            return {
                'success': False,
                'error': '请提供要分析的文本'
            }

        text = self.preprocess_text(text)
        words = self.tokenize(text)

        # 计算各文化类型得分
        culture_scores = {}
        matched_keywords = {}

        for culture_type, keywords in self.culture_keywords.items():
            score = 0
            matches = []

            for word in words:
                if word in keywords:
                    score += 1
                    matches.append(word)
                # 模糊匹配
                for keyword in keywords:
                    if keyword in word and word != keyword:
                        score += 0.5
                        matches.append(word)
                        break

            culture_scores[culture_type] = score
            matched_keywords[culture_type] = list(set(matches))

        # 确定主要文化类型
        if sum(culture_scores.values()) == 0:
            primary_culture = 'unknown'
            confidence = 0
        else:
            primary_culture = max(culture_scores, key=culture_scores.get)
            max_score = culture_scores[primary_culture]
            # 计算置信度
            total = sum(culture_scores.values())
            confidence = round(max_score / total * 100, 2) if total > 0 else 0

        # 提取关键词（TF-IDF）
        try:
            keywords_tfidf = jieba.analyse.extract_tags(text, topK=10, withWeight=True)
        except:
            keywords_tfidf = []

        # 词频统计
        word_freq = Counter(words)
        # 过滤纯数字和纯英文
        filtered_freq = {k: v for k, v in word_freq.items()
                         if len(k) > 1 and not re.match(r'^[a-zA-Z0-9]+$', k)}
        top_words = Counter(filtered_freq).most_common(10)

        # 情感倾向分析
        sentiment_result = self.analyze_sentiment(words)

        # 提取实体
        entities = self.extract_entities(words)

        return {
            'success': True,
            'data': {
                'primary_culture': primary_culture,
                'confidence': confidence,
                'culture_scores': culture_scores,
                'matched_keywords': matched_keywords,
                'keywords': [{'word': k, 'weight': round(w, 4)} for k, w in keywords_tfidf],
                'top_words': [{'word': k, 'count': v} for k, v in top_words],
                'word_count': len(words),
                'sentiment': sentiment_result,
                'entities': entities
            }
        }

    def analyze_sentiment(self, words):
        """
        情感分析

        Args:
            words: 分词后的词列表

        Returns:
            dict: 情感分析结果
        """
        positive_words = [
            '喜欢', '热爱', '精彩', '酷', '牛', '棒', '赞', '好', '超',
            '厉害', '强大', '精彩', '完美', '激动', '兴奋', '期待',
            'love', 'like', 'great', 'amazing', 'awesome', 'cool', 'best'
        ]
        negative_words = [
            '差', '烂', '糟', '垃圾', '讨厌', '无聊', '失望', '难看',
            '恶心', '失败', '糟糕', '差劲', '无趣', '单调',
            'bad', 'terrible', 'awful', 'hate', 'disappointed', 'boring'
        ]
        strong_words = [
            '超级', '非常', '特别', '极其', '简直', '太', 'real', 'very',
            'really', 'so', 'extremely', 'super'
        ]

        sentiment_score = 0
        matched_positive = []
        matched_negative = []
        intensity = 1

        for i, word in enumerate(words):
            if word in positive_words:
                sentiment_score += intensity
                matched_positive.append(word)
            elif word in negative_words:
                sentiment_score -= intensity
                matched_negative.append(word)
            elif word in strong_words:
                intensity = 2  # 加强后续词的权重

        if sentiment_score > 2:
            sentiment = 'positive'
        elif sentiment_score < -2:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        return {
            'sentiment': sentiment,
            'score': sentiment_score,
            'positive_words': matched_positive,
            'negative_words': matched_negative,
            'intensity': 'strong' if intensity > 1 else 'normal'
        }

    def extract_entities(self, words):
        """
        提取文化实体（城市、艺术家、地点等）

        Args:
            words: 分词后的词列表

        Returns:
            dict: 提取的实体
        """
        found_cities = []
        text_lower = ' '.join(words).lower()

        # 城市识别
        for city in self.cities:
            if city.lower() in text_lower or city in words:
                found_cities.append(city)

        # 去重
        found_cities = list(set(found_cities))

        return {
            'cities': found_cities,
            'total_cities': len(found_cities)
        }

    def classify_content(self, text):
        """
        对内容进行文化类型分类（便捷函数）

        Args:
            text: 待分类文本

        Returns:
            str: 文化类型
        """
        result = self.analyze_text(text)
        if result['success']:
            return result['data']['primary_culture']
        return 'unknown'

    def batch_analyze(self, texts):
        """
        批量分析多条文本

        Args:
            texts: 文本列表

        Returns:
            list: 分析结果列表
        """
        results = []
        for text in texts:
            results.append(self.analyze_text(text))
        return results


# 全局分析器实例
nlp_analyzer = CultureNLPAnalyzer()


def analyze_culture_content(text):
    """
    便捷函数：分析文化内容

    Args:
        text: 待分析文本

    Returns:
        dict: 分析结果
    """
    return nlp_analyzer.analyze_text(text)


def classify_culture_type(text):
    """
    便捷函数：分类文化类型

    Args:
        text: 待分类文本

    Returns:
        str: 文化类型
    """
    return nlp_analyzer.classify_content(text)


def batch_analyze_culture(texts):
    """
    便捷函数：批量分析文化内容

    Args:
        texts: 文本列表

    Returns:
        list: 分析结果列表
    """
    return nlp_analyzer.batch_analyze(texts)


# 测试
if __name__ == '__main__':
    # 测试文本
    test_texts = [
        '纽约是嘻哈文化的发源地，那里有最棒的街头艺术和涂鸦墙',
        '我喜欢滑板运动，尤其是街式滑板，在洛杉矶的滑板公园练习特别爽',
        '东京的潮流时尚真的很厉害，年轻人穿搭很有风格',
        '巴黎的涂鸦艺术氛围浓厚，经常能看到bboy在街头battle'
    ]

    print("=" * 60)
    print("CultureFlow NLP 分析器测试")
    print("=" * 60)

    for text in test_texts:
        print(f"\n输入文本: {text}")
        result = analyze_culture_content(text)
        if result['success']:
            data = result['data']
            print(f"  -> 主要文化类型: {data['primary_culture']} (置信度: {data['confidence']}%)")
            print(f"  -> 情感: {data['sentiment']['sentiment']} (分数: {data['sentiment']['score']})")
            print(f"  -> 识别城市: {data['entities']['cities']}")
            print(f"  -> 关键词: {[k['word'] for k in data['keywords'][:5]]}")
        print("-" * 60)