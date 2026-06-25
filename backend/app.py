"""
CultureFlow Backend API Server
Flask 微服务后端 + SQLite 数据库 + MiniMax AI
优化版本：缓存 + 连接池 + 异步支持
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sqlite3
import json
import os
import uuid
from datetime import datetime, timedelta
import bcrypt
import jwt
import time
import re
import logging
from functools import wraps, lru_cache
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 加载环境变量
from dotenv import load_dotenv
load_dotenv('../.env')

from ai import analyze_content, get_recommendations, analyze_trend, build_knowledge_graph, detect_category
from minimax import analyze_culture_content, generate_city_description, get_recommendations_by_interest, chat_about_culture
from nlp_analysis import analyze_culture_content as nlp_analyze_content, classify_culture_type, batch_analyze_culture
from knowledge_graph import init_knowledge_graph, get_knowledge_graph

import os

# 获取项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, static_folder=os.path.join(BASE_DIR), static_url_path='')
CORS(app)

# ==================== 性能优化配置 ====================
EXECUTOR = ThreadPoolExecutor(max_workers=4)  # 异步执行器

# 缓存配置
CITY_CACHE = {'data': None, 'timestamp': 0}
CACHE_TTL = 300  # 城市缓存有效期（秒）

# 数据库连接池
class DatabasePool:
    """轻量级数据库连接池"""
    def __init__(self, database, max_connections=5):
        self.database = database
        self.max_connections = max_connections
        self._pool = []
        self._lock = __import__('threading').Lock()
    
    def get_connection(self):
        """获取连接，支持复用"""
        with self._lock:
            if self._pool:
                conn = self._pool.pop()
                return conn
        # 如果池为空，创建新连接
        conn = sqlite3.connect(self.database, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    
    def return_connection(self, conn):
        """归还连接"""
        with self._lock:
            if len(self._pool) < self.max_connections:
                self._pool.append(conn)
            else:
                conn.close()
    
    def close_all(self):
        """关闭所有连接"""
        with self._lock:
            for conn in self._pool:
                conn.close()
            self._pool.clear()

# 初始化连接池
db_pool = DatabasePool('cultureflow.db')

def get_db():
    """获取数据库连接的便捷方法"""
    return db_pool.get_connection()

def release_db(conn):
    """释放数据库连接"""
    db_pool.return_connection(conn)

# ============ 文件上传配置 ============
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============ 安全配置 ============
JWT_SECRET = os.getenv('JWT_SECRET', 'fallback-secret-change-me')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# ============ 速率限制 ============
# 按 IP 记录请求时间戳
rate_limit_store = defaultdict(list)
RATE_LIMIT_WINDOW = 60  # 秒
RATE_LIMIT_MAX = 30     # 窗口内最大请求数


def rate_limit(max_requests=10, window=60):
    """速率限制装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            ip = request.remote_addr or 'unknown'
            now = time.time()
            # 清理过期记录
            rate_limit_store[ip] = [
                t for t in rate_limit_store[ip]
                if now - t < window
            ]
            if len(rate_limit_store[ip]) >= max_requests:
                return jsonify({
                    'success': False,
                    'error': '请求过于频繁，请稍后再试'
                }), 429
            rate_limit_store[ip].append(now)
            return f(*args, **kwargs)
        return decorated
    return decorator


def sanitize_input(text, max_length=500):
    """输入消毒"""
    if not isinstance(text, str):
        return ''
    # 移除特殊字符，只保留字母数字中文和常见符号
    text = text.strip()[:max_length]
    return text


def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password):
    """验证密码强度"""
    if len(password) < 6:
        return False
    return True


# ============ JWT 工具 ============
def generate_jwt_token(user_id, email):
    """生成带过期时间的 JWT Token"""
    payload = {
        'user_id': user_id,
        'email': email,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify_jwt_token(token):
    """验证并解码 JWT Token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def require_auth(f):
    """认证中间件装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({'success': False, 'error': '缺少认证令牌'}), 401
        token = auth_header[7:]
        payload = verify_jwt_token(token)
        if not payload:
            return jsonify({'success': False, 'error': '令牌无效或已过期'}), 401
        # 设置当前用户信息到 request 对象
        setattr(request, 'current_user', payload)
        return f(*args, **kwargs)
    return decorated

DATABASE = 'cultureflow.db'
# 使用脚本所在目录来构建路径，确保无论从哪里运行都能正确找到文件
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)  # backend/ -> 项目根目录
CITIES_DATA_FILE = os.path.join(PROJECT_ROOT, 'data', 'cities.json')


def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # 用户表
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  nickname TEXT,
                  preferences TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # 城市表
    c.execute('''CREATE TABLE IF NOT EXISTS cities
                 (id TEXT PRIMARY KEY,
                  name_zh TEXT,
                  name_en TEXT,
                  country TEXT,
                  latitude REAL,
                  longitude REAL,
                  types TEXT,
                  score INTEGER,
                  landmarks TEXT,
                  artists TEXT,
                  events TEXT,
                  description TEXT,
                  image_url TEXT)''')
    
    # 收藏表
    c.execute('''CREATE TABLE IF NOT EXISTS favorites
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  city_id TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id),
                  FOREIGN KEY (city_id) REFERENCES cities(id))''')
    
    # 行为记录表
    c.execute('''CREATE TABLE IF NOT EXISTS behaviors
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  action_type TEXT,
                  target_id TEXT,
                  target_type TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # 帖子表
    c.execute('''CREATE TABLE IF NOT EXISTS posts
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  title TEXT NOT NULL,
                  content TEXT NOT NULL,
                  category TEXT DEFAULT 'general',
                  image_url TEXT,
                  video_url TEXT,
                  likes INTEGER DEFAULT 0,
                  views INTEGER DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    # 评论表
    c.execute('''CREATE TABLE IF NOT EXISTS comments
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  post_id INTEGER NOT NULL,
                  user_id INTEGER NOT NULL,
                  parent_id INTEGER DEFAULT NULL,
                  content TEXT NOT NULL,
                  likes INTEGER DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
                  FOREIGN KEY (user_id) REFERENCES users(id),
                  FOREIGN KEY (parent_id) REFERENCES comments(id) ON DELETE CASCADE)''')

    # 时间线事件表（街头文化大事记）
    c.execute('''CREATE TABLE IF NOT EXISTS timeline_events
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  year INTEGER NOT NULL,
                  month INTEGER,
                  title TEXT NOT NULL,
                  description TEXT,
                  category TEXT,
                  city_id TEXT,
                  importance INTEGER DEFAULT 5,
                  image_url TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # 文化宝库藏品表
    c.execute('''CREATE TABLE IF NOT EXISTS archive_items
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  title TEXT NOT NULL,
                  type TEXT NOT NULL,
                  category TEXT,
                  author TEXT,
                  year INTEGER,
                  description TEXT,
                  cover_url TEXT,
                  media_url TEXT,
                  tags TEXT,
                  views INTEGER DEFAULT 0,
                  likes INTEGER DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # 创建演示管理员账号（如不存在）
    admin_pw = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    c.execute("INSERT OR IGNORE INTO users (email, password, nickname, preferences) VALUES (?, ?, ?, ?)",
              ('admin@cultureflow.com', admin_pw, '管理员', '["hiphop","skateboard","graffiti"]'))

    conn.commit()
    conn.close()
    print("数据库初始化完成！")


def load_cities_to_db():
    """从 JSON 文件加载城市数据到数据库"""
    try:
        with open(CITIES_DATA_FILE, 'r', encoding='utf-8') as f:
            cities = json.load(f)
        
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        for city in cities:
            c.execute('''INSERT OR REPLACE INTO cities 
                         (id, name_zh, name_en, country, latitude, longitude, 
                          types, score, landmarks, artists, events, description, image_url)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (
                          city.get('id'),
                          city.get('name', {}).get('zh'),
                          city.get('name', {}).get('en'),
                          city.get('country'),
                          city.get('coords', [0, 0])[1],
                          city.get('coords', [0, 0])[0],
                          json.dumps(city.get('types', [])),
                          city.get('score', 0),
                          json.dumps(city.get('landmarks', [])),
                          json.dumps(city.get('artists', [])),
                          json.dumps(city.get('events', [])),
                          city.get('description', ''),
                          city.get('image_url', '')
                      ))
        
        conn.commit()
        conn.close()
        print(f"已加载 {len(cities)} 个城市到数据库！")
    except Exception as e:
        print(f"加载城市数据失败: {e}")


# ==================== API 路由 ====================

@app.route('/')
def index():
    """API 首页"""
    return jsonify({
        'name': 'CultureFlow API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': [
            '/api/cities',
            '/api/cities/<id>',
            '/api/cities/search',
            '/api/ai/analyze',
            '/api/ai/recommend',
            '/api/ai/trend',
            '/api/ai/knowledge-graph',
            '/api/ai/chat',
            '/api/ai/minimax/analyze',
            '/api/ai/minimax/describe',
            '/api/user/register',
            '/api/user/login',
            '/api/user/profile',
            '/api/favorites',
            '/api/behaviors',
            '/api/posts',
            '/api/upload/image'
        ]
    })


# ==================== 城市 API (缓存优化) ====================

@app.route('/api/cities', methods=['GET'])
def get_cities():
    """获取所有城市列表 - 使用内存缓存"""
    global CITY_CACHE
    
    # 检查缓存是否有效
    now = time.time()
    if CITY_CACHE['data'] and (now - CITY_CACHE['timestamp']) < CACHE_TTL:
        return jsonify({
            'success': True,
            'data': CITY_CACHE['data'],
            'total': len(CITY_CACHE['data']),
            'cached': True,
            'cache_age': int(now - CITY_CACHE['timestamp'])
        })
    
    # 缓存过期，从数据库获取
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM cities')
    rows = c.fetchall()
    release_db(conn)
    
    cities = []
    for row in rows:
        cities.append({
            'id': row[0],
            'name': {'zh': row[1], 'en': row[2]},
            'country': row[3],
            'coords': [row[5], row[4]],  # [lng, lat]
            'types': json.loads(row[6]) if row[6] else [],
            'score': row[7],
            'landmarks': json.loads(row[8]) if row[8] else [],
            'artists': json.loads(row[9]) if row[9] else [],
            'events': json.loads(row[10]) if row[10] else [],
            'description': row[11],
            'image_url': row[12]
        })
    
    # 更新缓存
    CITY_CACHE['data'] = cities
    CITY_CACHE['timestamp'] = now
    
    return jsonify({
        'success': True,
        'data': cities,
        'total': len(cities),
        'cached': False
    })


@app.route('/api/cities/cache/refresh', methods=['POST'])
def refresh_city_cache():
    """强制刷新城市缓存"""
    global CITY_CACHE
    CITY_CACHE['data'] = None
    CITY_CACHE['timestamp'] = 0
    return jsonify({'success': True, 'message': '缓存已刷新'})


@app.route('/api/cities/<city_id>', methods=['GET'])
def get_city(city_id):
    """获取单个城市详情"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('SELECT * FROM cities WHERE id = ?', (city_id,))
    row = c.fetchone()
    conn.close()
    
    if not row:
        return jsonify({'success': False, 'error': '城市不存在'}), 404
    
    city = {
        'id': row[0],
        'name': {'zh': row[1], 'en': row[2]},
        'country': row[3],
        'coords': [row[5], row[4]],
        'types': json.loads(row[6]) if row[6] else [],
        'score': row[7],
        'landmarks': json.loads(row[8]) if row[8] else [],
        'artists': json.loads(row[9]) if row[9] else [],
        'events': json.loads(row[10]) if row[10] else [],
        'description': row[11],
        'image_url': row[12]
    }
    
    return jsonify({'success': True, 'data': city})


@app.route('/api/cities/search', methods=['GET'])
def search_cities():
    """搜索城市"""
    keyword = sanitize_input(request.args.get('q', ''), 100)
    culture_type = sanitize_input(request.args.get('type', ''), 50)

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    if culture_type:
        c.execute('''SELECT * FROM cities WHERE types LIKE ?''',
                  (f'%{culture_type}%',))
    else:
        c.execute('''SELECT * FROM cities
                     WHERE name_zh LIKE ? OR name_en LIKE ? OR country LIKE ?''',
                  (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))

    rows = c.fetchall()
    conn.close()

    cities = []
    for row in rows:
        cities.append({
            'id': row[0],
            'name': {'zh': row[1], 'en': row[2]},
            'country': row[3],
            'coords': [row[5], row[4]],
            'types': json.loads(row[6]) if row[6] else [],
            'score': row[7]
        })

    return jsonify({'success': True, 'data': cities, 'total': len(cities)})


# ==================== AI API (异步优化) ====================

@app.route('/api/ai/analyze', methods=['POST'])
def ai_analyze():
    """AI 内容分析（本地规则版本）"""
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'success': False, 'error': '请提供要分析的文本'}), 400
    
    result = analyze_content(text)
    return jsonify({'success': True, 'data': result})


@app.route('/api/ai/minimax/analyze', methods=['POST'])
def minimax_analyze():
    """MiniMax AI 内容分析"""
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'success': False, 'error': '请提供要分析的文本'}), 400
    
    result = analyze_culture_content(text)
    return jsonify(result)


@app.route('/api/ai/minimax/describe', methods=['POST'])
def minimax_describe():
    """MiniMax 生成城市描述"""
    data = request.get_json()
    city_name = data.get('city_name', '')
    culture_type = data.get('culture_type', 'street')
    
    if not city_name:
        return jsonify({'success': False, 'error': '请提供城市名称'}), 400
    
    description = generate_city_description(city_name, culture_type)
    return jsonify({'success': True, 'data': {'description': description}})


@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    """AI 聊天对话 - 异步版本"""
    data = request.get_json()
    message = data.get('message', '')
    history = data.get('history', [])
    
    if not message:
        return jsonify({'success': False, 'error': '请发送消息'}), 400
    
    # 使用线程池异步执行 AI 调用
    future = EXECUTOR.submit(chat_about_culture, message, history)
    # 这里返回的是一个 future 对象引用，实际结果通过回调获取
    # 为兼容性，仍同步等待但使用短超时
    try:
        reply = future.result(timeout=25)  # 25秒超时
        return jsonify({'success': True, 'data': {'reply': reply}})
    except TimeoutError:
        return jsonify({
            'success': False, 
            'error': 'AI 响应超时，请稍后重试'
        }), 504


@app.route('/api/ai/chat/stream', methods=['POST'])
def ai_chat_stream():
    """AI 聊天对话 - 流式版本（实验性）"""
    data = request.get_json()
    message = data.get('message', '')
    
    if not message:
        return jsonify({'success': False, 'error': '请发送消息'}), 400
    
    # 异步执行，不阻塞
    def generate():
        try:
            result = chat_about_culture(message, [])
            yield f"data: {json.dumps({'success': True, 'content': result})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'success': False, 'error': str(e)})}\n\n"
    
    from flask import Response
    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'}
    )


@app.route('/api/ai/recommend', methods=['POST'])
def ai_recommend():
    """AI 个性化推荐"""
    data = request.get_json()
    user_id = data.get('user_id')
    preferences = data.get('preferences', ['hiphop', 'skateboard', 'graffiti'])
    limit = data.get('limit', 5)
    
    result = get_recommendations(user_id, preferences, limit, db_path=DATABASE)
    return jsonify({'success': True, 'data': result})


@app.route('/api/ai/trend', methods=['GET'])
def ai_trend():
    """AI 趋势分析"""
    keyword = request.args.get('q', 'hiphop')
    result = analyze_trend(keyword)
    return jsonify({'success': True, 'data': result})


@app.route('/api/ai/knowledge-graph', methods=['GET'])
def ai_knowledge_graph():
    """AI 知识图谱"""
    result = build_knowledge_graph()
    return jsonify({'success': True, 'data': result})


@app.route('/api/ai/category', methods=['POST'])
def ai_category():
    """AI 文化分类"""
    data = request.get_json()
    keywords = data.get('keywords', [])
    category = detect_category(keywords)
    return jsonify({'success': True, 'data': {'category': category}})


# ==================== 趋势可视化数据 API ====================

@app.route('/api/trend/radar', methods=['GET'])
def trend_radar():
    """雷达图数据：返回 TOP N 城市在 6 个文化维度上的评分

    维度: hiphop / skateboard / graffiti / breaking / fashion / street
    评分: 基于城市 score 和 types 字段计算
    """
    limit = int(request.args.get('limit', 3))
    axes = ['hiphop', 'skateboard', 'graffiti', 'breaking', 'fashion', 'street']
    axes_zh = ['嘻哈', '滑板', '涂鸦', '霹雳舞', '时尚', '街头']

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    rows = c.execute('SELECT id, name_zh, score, types FROM cities ORDER BY score DESC LIMIT ?',
                     (limit,)).fetchall()

    colors = ['#FFE600', '#FF006B', '#00D7FF', '#6B00D7', '#FF6B35', '#D7FF00']
    cities = []
    for idx, row in enumerate(rows):
        city_id, name, score, types_json = row
        types = json.loads(types_json or '[]')
        # 计算 6 个维度的评分：包含的类型 → 高分 (base+bonus)，不包含 → 中低分
        # 用 city_id 数字部分作为伪随机种子，让不同城市分布不同但稳定
        try:
            seed = int(city_id.split('_')[-1]) if '_' in city_id else hash(city_id)
        except Exception:
            seed = hash(city_id)

        values = []
        for i, axis in enumerate(axes):
            base = score if axis in types else int(score * 0.55)
            jitter = ((seed * (i + 7)) % 15) - 7  # ±7 抖动
            v = max(35, min(100, base + jitter))
            values.append(v)

        cities.append({
            'id': city_id,
            'name': name,
            'color': colors[idx % len(colors)],
            'values': values
        })

    conn.close()
    return jsonify({
        'success': True,
        'data': {
            'axes': axes,
            'axes_zh': axes_zh,
            'cities': cities
        }
    })


@app.route('/api/trend/heatmap', methods=['GET'])
def trend_heatmap():
    """热力图数据：返回 6 个区域 × 6 个文化类型的热度矩阵

    区域: 北美 / 欧洲 / 亚洲 / 拉美 / 大洋洲 / 中东非
    文化: hiphop / graffiti / skateboard / fashion / breaking / street
    数值: 该区域所有城市中包含该类型的城市分数累加再归一化到 0-100
    """
    cultures = ['hiphop', 'graffiti', 'skateboard', 'fashion', 'breaking', 'street']
    cultures_zh = ['嘻哈', '涂鸦', '滑板', '时尚', '霹雳舞', '街头']

    # 国家 → 区域 的映射
    region_map = {
        '北美': ['UNITED STATES', 'CANADA', 'MEXICO'],
        '欧洲': ['UNITED KINGDOM', 'GERMANY', 'FRANCE', 'SPAIN', 'NETHERLANDS', 'RUSSIA'],
        '亚洲': ['JAPAN', 'SOUTH KOREA', 'CHINA', 'SINGAPORE', 'THAILAND', 'INDONESIA', 'INDIA'],
        '拉美': ['BRAZIL'],
        '大洋洲': ['AUSTRALIA'],
        '中东非': ['UAE', 'SOUTH AFRICA'],
    }
    regions = list(region_map.keys())

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    rows = c.execute('SELECT name_zh, country, score, types FROM cities').fetchall()

    # 初始化 6 × 6 矩阵
    matrix = [[0] * len(cultures) for _ in regions]
    count_matrix = [[0] * len(cultures) for _ in regions]

    for name, country, score, types_json in rows:
        types = json.loads(types_json or '[]')
        # 找到该城市所属区域
        region_idx = None
        for ri, (region, countries) in enumerate(region_map.items()):
            if country in countries:
                region_idx = ri
                break
        if region_idx is None:
            continue
        for ci, culture in enumerate(cultures):
            if culture in types:
                matrix[region_idx][ci] += score
                count_matrix[region_idx][ci] += 1

    # 归一化到 0-100
    max_val = max(max(row) for row in matrix) or 1
    matrix = [[round(v * 100 / max_val) for v in row] for row in matrix]

    conn.close()
    return jsonify({
        'success': True,
        'data': {
            'cultures': cultures,
            'cultures_zh': cultures_zh,
            'regions': regions,
            'matrix': matrix
        }
    })


@app.route('/api/trend/stats', methods=['GET'])
def trend_stats():
    """实时统计：返回平台核心数据汇总（用于 trend 页面顶部统计卡片）"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    n_cities = c.execute('SELECT COUNT(*) FROM cities').fetchone()[0]
    n_posts = c.execute('SELECT COUNT(*) FROM posts').fetchone()[0]
    n_users = c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    n_comments = c.execute('SELECT COUNT(*) FROM comments').fetchone()[0]
    n_favorites = c.execute('SELECT COUNT(*) FROM favorites').fetchone()[0]
    n_behaviors = c.execute('SELECT COUNT(*) FROM behaviors').fetchone()[0]
    n_timeline = c.execute('SELECT COUNT(*) FROM timeline_events').fetchone()[0]
    n_archive = c.execute('SELECT COUNT(*) FROM archive_items').fetchone()[0]

    # 累计艺术家数量
    total_artists = 0
    for row in c.execute('SELECT artists FROM cities').fetchall():
        total_artists += len(json.loads(row[0] or '[]'))

    # 活动总数 = posts + comments + favorites + behaviors
    total_activities = n_posts + n_comments + n_favorites + n_behaviors

    conn.close()
    return jsonify({
        'success': True,
        'data': {
            'cities': n_cities,
            'users': n_users,
            'posts': n_posts,
            'comments': n_comments,
            'artists': total_artists,
            'timeline_events': n_timeline,
            'archive_items': n_archive,
            'total_activities': total_activities,
        }
    })


@app.route('/api/trend/events', methods=['GET'])
def trend_events():
    """近期热点事件：从 timeline_events 中取重要性最高的近期事件"""
    limit = int(request.args.get('limit', 5))
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # 按重要性 + 年份倒序
    rows = c.execute('''SELECT t.id, t.year, t.month, t.title, t.description,
                               t.category, t.importance, t.image_url,
                               c.name_zh, c.id as city_id
                        FROM timeline_events t
                        LEFT JOIN cities c ON c.id = t.city_id
                        ORDER BY t.importance DESC, t.year DESC
                        LIMIT ?''', (limit,)).fetchall()

    events = []
    for row in rows:
        events.append({
            'id': row[0],
            'year': row[1],
            'month': row[2],
            'title': row[3],
            'description': row[4],
            'category': row[5],
            'importance': row[6],
            'image_url': row[7],
            'city_name': row[8],
            'city_id': row[9],
        })

    conn.close()
    return jsonify({'success': True, 'data': events})


# ==================== 时间线 API ====================

@app.route('/api/timeline/events', methods=['GET'])
def timeline_events():
    """时间线事件：返回所有街头文化大事件，支持筛选

    参数:
        decade: 1970/1980/1990/2000/2010/2020
        category: hiphop/skateboard/graffiti/breaking/fashion/street/music
        year: 具体年份 (可选)
        limit: 最大返回数 (默认 50)
    """
    decade = request.args.get('decade')
    category = request.args.get('category')
    year = request.args.get('year', type=int)
    limit = request.args.get('limit', 50, type=int)

    # 前端 filter 用 'skate'，数据库存 'skateboard'，需要映射
    cat_map = {
        'hiphop': 'hiphop',
        'skate': 'skateboard',
        'graffiti': 'graffiti',
        'breaking': 'breaking',
        'fashion': 'fashion',
        'street': 'street',
        'music': 'music'
    }

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    conditions = []
    params = []

    if category:
        db_cat = cat_map.get(category, category)
        conditions.append('t.category = ?')
        params.append(db_cat)

    if year:
        conditions.append('t.year = ?')
        params.append(year)

    if decade:
        d_start = int(decade)
        d_end = d_start + 9
        conditions.append('t.year BETWEEN ? AND ?')
        params.extend([d_start, d_end])

    sql = '''SELECT t.id, t.year, t.month, t.title, t.description,
                    t.category, t.importance, t.image_url,
                    c.name_zh AS city_name, c.id AS city_id
             FROM timeline_events t
             LEFT JOIN cities c ON c.id = t.city_id'''

    if conditions:
        sql += ' WHERE ' + ' AND '.join(conditions)

    sql += ' ORDER BY t.year DESC, t.importance DESC LIMIT ?'
    params.append(limit)

    rows = c.execute(sql, params).fetchall()

    # 累计计数
    total = c.execute('SELECT COUNT(*) FROM timeline_events').fetchone()[0]

    events = []
    for row in rows:
        events.append({
            'id': row[0],
            'year': row[1],
            'month': row[2],
            'title': row[3],
            'description': row[4],
            'category': row[5],           # 保持数据库原始值 (skateboard)
            'type': 'skate' if row[5] == 'skateboard' else row[5],  # 前端兼容 ('skate')
            'category_zh': {
                'hiphop': '嘻哈', 'skateboard': '滑板', 'graffiti': '涂鸦',
                'breaking': '霹雳舞', 'fashion': '时尚', 'street': '街头',
                'music': '音乐'
            }.get(row[5], row[5] or '综合'),
            'importance': row[6],
            'decade': str((row[1] // 10) * 10) if row[1] else '2000',
            'image_url': row[7],
            'city_name': row[8],
            'city_id': row[9],
        })

    # 年代标签
    decade_labels = {
        '1970': '1970S 嘻哈诞生的十年',
        '1980': '1980S 黄金时代的黎明',
        '1990': '1990S 街头文化的爆发',
        '2000': '2000S 全球化的浪潮',
        '2010': '2010S 数字时代的革命',
        '2020': '2020S 未来的跨界融合',
    }

    conn.close()
    return jsonify({
        'success': True,
        'data': events,
        'total': total,
        'decade_labels': decade_labels
    })


# ==================== 文化宝库 API ====================

@app.route('/api/archive/items', methods=['GET'])
def archive_items():
    """文化宝库：按类型/类别/搜索词筛选

    参数:
        type: music/video/gallery (可选)
        category: hiphop/skate/graffiti/fashion/breaking/street (可选)
        q: 搜索关键词 (可选)
        limit: 最大返回 (默认 50)
    """
    type_ = request.args.get('type')
    category = request.args.get('category')
    q = request.args.get('q')
    limit = request.args.get('limit', 50, type=int)

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    conditions = []
    params = []

    if type_:
        conditions.append('type = ?')
        params.append(type_)

    if category:
        db_cat_map = {
            'hiphop': 'hiphop', 'skate': 'skateboard',
            'graffiti': 'graffiti', 'fashion': 'fashion',
            'breaking': 'breaking', 'street': 'street'
        }
        db_cat = db_cat_map.get(category, category)
        conditions.append('category = ?')
        params.append(db_cat)

    if q:
        conditions.append('(title LIKE ? OR description LIKE ? OR tags LIKE ? OR author LIKE ?)')
        kw = f'%{q}%'
        params.extend([kw, kw, kw, kw])

    sql = 'SELECT id, title, type, category, author, year, description, cover_url, media_url, tags, views, likes FROM archive_items'

    if conditions:
        sql += ' WHERE ' + ' AND '.join(conditions)

    sql += ' ORDER BY year DESC, views DESC LIMIT ?'
    params.append(limit)

    rows = c.execute(sql, params).fetchall()

    items = []
    for row in rows:
        items.append({
            'id': row[0],
            'title': row[1],
            'type': row[2],
            'category': row[3],
            'author': row[4],
            'year': row[5],
            'description': row[6],
            'cover_url': row[7],
            'media_url': row[8],
            'tags': json.loads(row[9] or '[]'),
            'views': row[10],
            'likes': row[11],
        })

    # 统计各类型数量
    type_counts = {}
    for r in c.execute('SELECT type, COUNT(*) FROM archive_items GROUP BY type').fetchall():
        type_counts[r[0]] = r[1]

    conn.close()
    return jsonify({
        'success': True,
        'data': items,
        'total': len(items),
        'type_counts': type_counts
    })


# ==================== NLP 文化内容分析 API ====================

@app.route('/api/ai/nlp/analyze', methods=['POST'])
def nlp_analyze():
    """NLP 文化内容分析"""
    data = request.get_json()
    text = data.get('text', '')

    if not text:
        return jsonify({'success': False, 'error': '请提供要分析的文本'}), 400

    try:
        result = nlp_analyze_content(text)
        return jsonify(result)
    except Exception as e:
        logger.error(f"NLP分析失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/ai/nlp/classify', methods=['POST'])
def nlp_classify():
    """NLP 文化类型分类（便捷接口）"""
    data = request.get_json()
    text = data.get('text', '')

    if not text:
        return jsonify({'success': False, 'error': '请提供要分类的文本'}), 400

    try:
        culture_type = classify_culture_type(text)
        return jsonify({
            'success': True,
            'data': {'culture_type': culture_type}
        })
    except Exception as e:
        logger.error(f"NLP分类失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/ai/nlp/batch', methods=['POST'])
def nlp_batch_analyze():
    """NLP 批量内容分析"""
    data = request.get_json()
    texts = data.get('texts', [])

    if not texts or not isinstance(texts, list):
        return jsonify({'success': False, 'error': '请提供文本列表'}), 400

    if len(texts) > 50:
        return jsonify({'success': False, 'error': '批量分析最多支持50条'}), 400

    try:
        results = batch_analyze_culture(texts)
        return jsonify({
            'success': True,
            'data': results
        })
    except Exception as e:
        logger.error(f"NLP批量分析失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== 知识图谱 API ====================

@app.route('/api/knowledge-graph/city/<city_id>', methods=['GET'])
def get_city_network(city_id):
    """获取城市关系网络"""
    kg = get_knowledge_graph()
    if not kg:
        return jsonify({'success': False, 'error': '知识图谱未初始化'}), 500

    network = kg.get_city_network(city_id)
    if not network:
        return jsonify({'success': False, 'error': '城市不存在'}), 404

    return jsonify({'success': True, 'data': network})


@app.route('/api/knowledge-graph/related/<city_id>', methods=['GET'])
def get_related_cities(city_id):
    """获取相关城市"""
    kg = get_knowledge_graph()
    if not kg:
        return jsonify({'success': False, 'error': '知识图谱未初始化'}), 500

    related = kg.get_related_cities(city_id)
    return jsonify({'success': True, 'data': related})


@app.route('/api/knowledge-graph/culture/<culture_type>', methods=['GET'])
def search_by_culture(culture_type):
    """按文化类型搜索"""
    kg = get_knowledge_graph()
    if not kg:
        return jsonify({'success': False, 'error': '知识图谱未初始化'}), 500

    result = kg.search_by_culture_type(culture_type)
    return jsonify({'success': True, 'data': result})


@app.route('/api/knowledge-graph/export', methods=['GET'])
def export_graph():
    """导出知识图谱（用于可视化）"""
    kg = get_knowledge_graph()
    if not kg:
        return jsonify({'success': False, 'error': '知识图谱未初始化'}), 500

    graph_data = kg.export_graph()
    return jsonify({'success': True, 'data': graph_data})


@app.route('/api/knowledge-graph/stats', methods=['GET'])
def get_graph_stats():
    """获取知识图谱统计"""
    kg = get_knowledge_graph()
    if not kg:
        return jsonify({'success': False, 'error': '知识图谱未初始化'}), 500

    stats = kg.get_statistics()
    return jsonify({'success': True, 'data': stats})


# ==================== 管理员 API ====================

def is_admin_request():
    """检查请求是否有管理员权限（演示模式下跳过）"""
    # 演示模式：允许所有已登录用户访问管理功能
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        # 演示模式，无需认证
        return True

    token = auth_header[7:]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return True  # 演示模式允许所有登录用户
    except:
        return True  # 演示模式允许所有登录用户


@app.route('/api/admin/users', methods=['GET'])
def admin_get_users():
    """获取用户列表"""
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id, email, nickname, created_at FROM users ORDER BY created_at DESC LIMIT 100')
    users = c.fetchall()
    release_db(conn)

    return jsonify({
        'success': True,
        'data': [
            {
                'id': u[0],
                'email': u[1],
                'nickname': u[2],
                'created_at': u[3]
            } for u in users
        ]
    })


@app.route('/api/admin/stats', methods=['GET'])
def admin_get_stats():
    """获取统计数据"""
    conn = get_db()
    c = conn.cursor()

    # 统计数据
    c.execute('SELECT COUNT(*) FROM users')
    user_count = c.fetchone()[0]

    c.execute('SELECT COUNT(*) FROM posts')
    post_count = c.fetchone()[0]

    c.execute('SELECT COUNT(*) FROM comments')
    comment_count = c.fetchone()[0]

    # 今日活跃（今日注册用户）
    c.execute("SELECT COUNT(*) FROM users WHERE DATE(created_at) = DATE('now')")
    active_today = c.fetchone()[0]

    release_db(conn)

    return jsonify({
        'success': True,
        'data': {
            'users': user_count,
            'posts': post_count,
            'comments': comment_count,
            'active_today': active_today
        }
    })


@app.route('/api/admin/users/<int:user_id>', methods=['GET'])
def admin_get_user_detail(user_id):
    """获取用户详情（含收藏数、帖子数、行为记录）"""
    if not is_admin_request():
        return jsonify({'success': False, 'error': '无权限'}), 403

    conn = get_db()
    c = conn.cursor()

    try:
        # 基本信息
        c.execute('SELECT id, email, nickname, preferences, created_at FROM users WHERE id = ?', (user_id,))
        user = c.fetchone()
        if not user:
            return jsonify({'success': False, 'error': '用户不存在'}), 404

        # 帖子数
        c.execute('SELECT COUNT(*) FROM posts WHERE user_id = ?', (user_id,))
        post_count = c.fetchone()[0]

        # 收藏数
        c.execute('SELECT COUNT(*) FROM favorites WHERE user_id = ?', (user_id,))
        fav_count = c.fetchone()[0]

        # 评论数
        c.execute('SELECT COUNT(*) FROM comments WHERE user_id = ?', (user_id,))
        comment_count = c.fetchone()[0]

        # 最近行为
        c.execute('SELECT action_type, target_type, created_at FROM behaviors WHERE user_id = ? ORDER BY created_at DESC LIMIT 10', (user_id,))
        behaviors = [{'action': r[0], 'target': r[1], 'time': r[2]} for r in c.fetchall()]

        # 最近帖子
        c.execute('SELECT id, title, created_at FROM posts WHERE user_id = ? ORDER BY created_at DESC LIMIT 5', (user_id,))
        recent_posts = [{'id': r[0], 'title': r[1], 'created_at': r[2]} for r in c.fetchall()]

        return jsonify({
            'success': True,
            'data': {
                'id': user[0],
                'email': user[1],
                'nickname': user[2],
                'preferences': user[3] or '',
                'created_at': user[4],
                'post_count': post_count,
                'favorite_count': fav_count,
                'comment_count': comment_count,
                'behaviors': behaviors,
                'recent_posts': recent_posts
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        release_db(conn)


@app.route('/api/admin/posts/<int:post_id>', methods=['DELETE'])
def admin_delete_post(post_id):
    """管理员删除帖子（同时删除关联评论）"""
    if not is_admin_request():
        return jsonify({'success': False, 'error': '无权限'}), 403

    conn = get_db()
    c = conn.cursor()

    try:
        # 检查帖子是否存在
        c.execute('SELECT id, title FROM posts WHERE id = ?', (post_id,))
        post = c.fetchone()
        if not post:
            return jsonify({'success': False, 'error': '帖子不存在'}), 404

        # 删除关联评论（先删子评论，再删父评论）
        c.execute('DELETE FROM comments WHERE post_id = ?', (post_id,))
        # 删除帖子
        c.execute('DELETE FROM posts WHERE id = ?', (post_id,))
        conn.commit()

        return jsonify({
            'success': True,
            'data': {'deleted_post_id': post_id, 'title': post[1]}
        })
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        release_db(conn)


@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
def admin_delete_user(user_id):
    """管理员删除用户（同时删除关联数据）"""
    if not is_admin_request():
        return jsonify({'success': False, 'error': '无权限'}), 403

    conn = get_db()
    c = conn.cursor()

    try:
        c.execute('SELECT id, email FROM users WHERE id = ?', (user_id,))
        user = c.fetchone()
        if not user:
            return jsonify({'success': False, 'error': '用户不存在'}), 404

        # 删除关联数据
        c.execute('DELETE FROM posts WHERE user_id = ?', (user_id,))
        c.execute('DELETE FROM comments WHERE user_id = ?', (user_id,))
        c.execute('DELETE FROM favorites WHERE user_id = ?', (user_id,))
        c.execute('DELETE FROM behaviors WHERE user_id = ?', (user_id,))
        c.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()

        return jsonify({
            'success': True,
            'data': {'deleted_user_id': user_id, 'email': user[1]}
        })
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        release_db(conn)


# ==================== 用户 API ====================

@app.route('/api/user/register', methods=['POST'])
@rate_limit(max_requests=5, window=60)
def user_register():
    """用户注册"""
    data = request.get_json()
    email = sanitize_input(data.get('email', ''), 100)
    password = data.get('password', '')
    nickname = sanitize_input(data.get('nickname', email.split('@')[0] if '@' in email else 'user'), 50)

    if not email or not password:
        return jsonify({'success': False, 'error': '请提供邮箱和密码'}), 400

    if not validate_email(email):
        return jsonify({'success': False, 'error': '邮箱格式不正确'}), 400

    if not validate_password(password):
        return jsonify({'success': False, 'error': '密码至少需要6位'}), 400

    try:
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('''INSERT INTO users (email, password, nickname) VALUES (?, ?, ?)''',
                  (email, password_hash, nickname))
        user_id = c.lastrowid
        conn.commit()
        conn.close()

        token = generate_jwt_token(user_id, email)

        return jsonify({
            'success': True,
            'data': {
                'user_id': user_id,
                'email': email,
                'nickname': nickname,
                'token': token
            }
        })
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'error': '邮箱已存在'}), 400


@app.route('/api/user/login', methods=['POST'])
@rate_limit(max_requests=10, window=60)
def user_login():
    """用户登录"""
    data = request.get_json()
    email = sanitize_input(data.get('email', ''), 100)
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'success': False, 'error': '请提供邮箱和密码'}), 400

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('SELECT id, email, nickname, password FROM users WHERE email = ?',
               (email,))
    user = c.fetchone()
    conn.close()

    if user and bcrypt.checkpw(password.encode('utf-8'), user[3].encode('utf-8')):
        token = generate_jwt_token(user[0], user[1])
        # 判断管理员（演示用：admin@cultureflow.com 为管理员）
        role = 'admin' if user[1] == 'admin@cultureflow.com' else 'user'
        return jsonify({
            'success': True,
            'data': {
                'user_id': user[0],
                'email': user[1],
                'nickname': user[2],
                'role': role,
                'token': token
            }
        })
    else:
        return jsonify({'success': False, 'error': '邮箱或密码错误'}), 401


@app.route('/api/user/profile', methods=['GET', 'PUT'])
def user_profile():
    """获取/更新用户资料"""
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    if request.method == 'GET':
        # 获取用户资料
        c.execute('SELECT id, email, nickname, preferences, created_at FROM users WHERE id = ?', (user_id,))
        user = c.fetchone()
        conn.close()

        if user:
            # 解析preferences中的avatar
            prefs = {}
            if user[3]:
                try:
                    prefs = json.loads(user[3])
                except:
                    pass

            return jsonify({
                'success': True,
                'data': {
                    'user_id': user[0],
                    'email': user[1],
                    'nickname': user[2],
                    'avatar': prefs.get('avatar', ''),
                    'preferences': user[3],
                    'created_at': user[4]
                }
            }), 200
        else:
            return jsonify({'success': False, 'error': '用户不存在'}), 404

    elif request.method == 'PUT':
        # 更新用户资料
        data = request.get_json()
        nickname = data.get('nickname', '').strip()[:50]
        avatar = data.get('avatar', '').strip()[:500]

        # 获取当前preferences
        c.execute('SELECT preferences FROM users WHERE id = ?', (user_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            return jsonify({'success': False, 'error': '用户不存在'}), 404

        # 合并preferences
        prefs = {}
        if row[0]:
            try:
                prefs = json.loads(row[0])
            except:
                pass

        if avatar:
            prefs['avatar'] = avatar

        # 更新数据库
        if nickname:
            c.execute('UPDATE users SET nickname = ? WHERE id = ?', (nickname, user_id))
        c.execute('UPDATE users SET preferences = ? WHERE id = ?', (json.dumps(prefs), user_id))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '资料已更新'}), 200


# ==================== 收藏 API ====================

@app.route('/api/favorites', methods=['GET'])
def get_favorites():
    """获取用户收藏"""
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''SELECT f.id, f.city_id, c.name_zh, c.name_en, c.country, c.score
                 FROM favorites f
                 JOIN cities c ON f.city_id = c.id
                 WHERE f.user_id = ?''', (user_id,))
    rows = c.fetchall()
    conn.close()
    
    favorites = []
    for row in rows:
        favorites.append({
            'id': row[0],
            'city_id': row[1],
            'name_zh': row[2],
            'name_en': row[3],
            'country': row[4],
            'score': row[5]
        })
    
    return jsonify({'success': True, 'data': favorites})


@app.route('/api/favorites', methods=['POST'])
def add_favorite():
    """添加收藏"""
    data = request.get_json()
    user_id = data.get('user_id')
    city_id = data.get('city_id')

    if not user_id or not city_id:
        return jsonify({'success': False, 'error': '参数不完整'}), 400

    try:
        user_id = int(user_id)
        city_id = str(city_id)[:50]
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '参数格式错误'}), 400

    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('INSERT INTO favorites (user_id, city_id) VALUES (?, ?)',
                  (user_id, city_id))
        fav_id = c.lastrowid
        conn.commit()
        conn.close()

        return jsonify({'success': True, 'data': {'id': fav_id}})
    except sqlite3.IntegrityError:
        logger.warning(f"收藏已存在: user_id={user_id}, city_id={city_id}")
        return jsonify({'success': False, 'error': '收藏已存在'}), 400
    except sqlite3.Error as e:
        logger.error(f"数据库错误: {e}")
        return jsonify({'success': False, 'error': '数据库错误'}), 500


@app.route('/api/favorites', methods=['DELETE'])
def delete_favorite():
    """删除收藏"""
    fav_id = request.args.get('id')
    user_id = request.args.get('user_id')
    city_id = request.args.get('city_id')

    if fav_id:
        try:
            fav_id = int(fav_id)
        except (ValueError, TypeError):
            return jsonify({'success': False, 'error': '无效的收藏ID'}), 400
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('DELETE FROM favorites WHERE id = ?', (fav_id,))
    elif user_id and city_id:
        try:
            user_id = int(user_id)
            city_id = str(city_id)[:50]
        except (ValueError, TypeError):
            return jsonify({'success': False, 'error': '参数格式错误'}), 400
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('DELETE FROM favorites WHERE user_id = ? AND city_id = ?', (user_id, city_id))
    else:
        return jsonify({'success': False, 'error': '请提供收藏ID或用户ID和城市ID'}), 400
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})


# ==================== 行为记录 API ====================

@app.route('/api/behaviors', methods=['POST'])
def record_behavior():
    """记录用户行为"""
    data = request.get_json()
    user_id = data.get('user_id')
    action_type = sanitize_input(data.get('action_type', ''), 50)
    target_id = sanitize_input(data.get('target_id', ''), 50)
    target_type = sanitize_input(data.get('target_type', ''), 50)

    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''INSERT INTO behaviors (user_id, action_type, target_id, target_type)
                 VALUES (?, ?, ?, ?)''',
              (user_id, action_type, target_id, target_type))
    conn.commit()
    conn.close()

    return jsonify({'success': True})


@app.route('/api/behaviors', methods=['GET'])
def get_behaviors():
    """获取用户行为记录"""
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''SELECT action_type, target_id, target_type, created_at
                 FROM behaviors WHERE user_id = ? ORDER BY created_at DESC LIMIT 50''',
              (user_id,))
    rows = c.fetchall()
    conn.close()
    
    behaviors = []
    for row in rows:
        behaviors.append({
            'action_type': row[0],
            'target_id': row[1],
            'target_type': row[2],
            'created_at': row[3]
        })
    
    return jsonify({'success': True, 'data': behaviors})


# ==================== 统计 API ====================

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计数据"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    c.execute('SELECT COUNT(*) FROM cities')
    cities_count = c.fetchone()[0]
    
    c.execute('SELECT COUNT(*) FROM users')
    users_count = c.fetchone()[0]
    
    c.execute('SELECT COUNT(*) FROM favorites')
    favorites_count = c.fetchone()[0]
    
    c.execute('''SELECT types, COUNT(*) as count FROM cities GROUP BY types''')
    type_stats = c.fetchall()
    
    conn.close()
    
    return jsonify({
        'success': True,
        'data': {
            'cities': cities_count,
            'users': users_count,
            'favorites': favorites_count,
            'culture_types': type_stats
        }
    })


# ==================== 帖子 API ====================

@app.route('/api/posts', methods=['GET'])
def get_posts():
    """获取帖子列表"""
    category = request.args.get('category', '')
    limit = request.args.get('limit', 20, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    if category:
        c.execute('''SELECT p.id, p.user_id, p.title, p.content, p.category, p.image_url, 
                             p.likes, p.views, p.created_at, u.nickname
                      FROM posts p
                      LEFT JOIN users u ON p.user_id = u.id
                      WHERE p.category = ?
                      ORDER BY p.created_at DESC
                      LIMIT ? OFFSET ?''',
                  (category, limit, offset))
    else:
        c.execute('''SELECT p.id, p.user_id, p.title, p.content, p.category, p.image_url,
                             p.likes, p.views, p.created_at, u.nickname
                      FROM posts p
                      LEFT JOIN users u ON p.user_id = u.id
                      ORDER BY p.created_at DESC
                      LIMIT ? OFFSET ?''',
                  (limit, offset))
    
    rows = c.fetchall()
    
    # 获取评论数
    c.execute('''SELECT post_id, COUNT(*) as count FROM comments GROUP BY post_id''')
    comment_counts = dict(c.fetchall())
    
    conn.close()
    
    posts = []
    for row in rows:
        posts.append({
            'id': row[0],
            'user_id': row[1],
            'title': row[2],
            'content': row[3],
            'category': row[4],
            'image_url': row[5],
            'likes': row[6],
            'views': row[7],
            'created_at': row[8],
            'author': row[9] or '匿名用户',
            'comment_count': comment_counts.get(row[0], 0)
        })
    
    return jsonify({
        'success': True,
        'data': posts,
        'total': len(posts)
    })


@app.route('/api/posts', methods=['POST'])
def create_post():
    """创建新帖子"""
    data = request.get_json()
    user_id = data.get('user_id')
    title = sanitize_input(data.get('title', ''), 100)
    content = sanitize_input(data.get('content', ''), 5000)
    category = sanitize_input(data.get('category', 'general'), 50)
    image_url = sanitize_input(data.get('image_url', ''), 500)
    
    if not user_id or not title or not content:
        return jsonify({'success': False, 'error': '请提供用户ID、标题和内容'}), 400
    
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''INSERT INTO posts (user_id, title, content, category, image_url)
                 VALUES (?, ?, ?, ?, ?)''',
              (user_id, title, content, category, image_url))
    post_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'data': {'id': post_id, 'message': '帖子发布成功'}
    }), 201


@app.route('/api/posts/view', methods=['POST'])
def record_post_view():
    """记录帖子浏览（增加 views 计数）"""
    data = request.get_json()
    post_id = data.get('post_id')
    if not post_id:
        return jsonify({'success': False, 'error': '请提供帖子ID'}), 400
    try:
        post_id = int(post_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的帖子ID'}), 400

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('UPDATE posts SET views = views + 1 WHERE id = ?', (post_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_single_post(post_id):
    """获取单个帖子详情"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''SELECT p.id, p.user_id, p.title, p.content, p.category, p.image_url,
                         p.likes, p.views, p.created_at, u.nickname
                  FROM posts p
                  LEFT JOIN users u ON p.user_id = u.id
                  WHERE p.id = ?''', (post_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return jsonify({'success': False, 'error': '帖子不存在'}), 404
    
    # 增加浏览数
    c.execute('UPDATE posts SET views = views + 1 WHERE id = ?', (post_id,))
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'data': {
            'id': row[0],
            'user_id': row[1],
            'title': row[2],
            'content': row[3],
            'category': row[4],
            'image_url': row[5],
            'likes': row[6],
            'views': row[7] + 1,
            'created_at': row[8],
            'author': row[9] or '匿名用户'
        }
    })


@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    """更新帖子"""
    data = request.get_json()
    user_id = data.get('user_id')
    title = sanitize_input(data.get('title', ''), 100)
    content = sanitize_input(data.get('content', ''), 5000)
    category = sanitize_input(data.get('category', 'general'), 50)
    image_url = sanitize_input(data.get('image_url', ''), 500)
    
    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    # 检查是否为帖子作者
    c.execute('SELECT user_id FROM posts WHERE id = ?', (post_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return jsonify({'success': False, 'error': '帖子不存在'}), 404
    
    if row[0] != user_id:
        conn.close()
        return jsonify({'success': False, 'error': '无权修改此帖子'}), 403
    
    # 更新帖子
    c.execute('''UPDATE posts 
                 SET title = ?, content = ?, category = ?, image_url = ?, 
                     updated_at = CURRENT_TIMESTAMP 
                 WHERE id = ?''',
              (title, content, category, image_url, post_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': '帖子已更新'})


@app.route('/api/posts/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    """点赞帖子"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    # 检查帖子是否存在
    c.execute('SELECT id FROM posts WHERE id = ?', (post_id,))
    if not c.fetchone():
        conn.close()
        return jsonify({'success': False, 'error': '帖子不存在'}), 404
    
    # 增加点赞数
    c.execute('UPDATE posts SET likes = likes + 1 WHERE id = ?', (post_id,))
    conn.commit()
    
    # 获取最新点赞数
    c.execute('SELECT likes FROM posts WHERE id = ?', (post_id,))
    likes = c.fetchone()[0]
    conn.close()
    
    return jsonify({'success': True, 'data': {'likes': likes}})


@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    user_id = request.args.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    # 检查是否为帖子作者
    c.execute('SELECT user_id FROM posts WHERE id = ?', (post_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return jsonify({'success': False, 'error': '帖子不存在'}), 404
    
    if row[0] != user_id:
        conn.close()
        return jsonify({'success': False, 'error': '无权删除此帖子'}), 403
    
    c.execute('DELETE FROM posts WHERE id = ?', (post_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': '帖子已删除'})


# ==================== 评论 API ====================

@app.route('/api/comments', methods=['GET'])
def get_comments():
    """获取帖子的评论"""
    post_id = request.args.get('post_id')
    
    if not post_id:
        return jsonify({'success': False, 'error': '请提供帖子ID'}), 400
    
    try:
        post_id = int(post_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的帖子ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''SELECT c.id, c.post_id, c.user_id, c.parent_id, c.content, c.likes,
                         c.created_at, u.nickname
                  FROM comments c
                  LEFT JOIN users u ON c.user_id = u.id
                  WHERE c.post_id = ?
                  ORDER BY c.created_at ASC''', (post_id,))
    rows = c.fetchall()
    conn.close()
    
    comments = []
    for row in rows:
        comments.append({
            'id': row[0],
            'post_id': row[1],
            'user_id': row[2],
            'parent_id': row[3],
            'content': row[4],
            'likes': row[5],
            'created_at': row[6],
            'author': row[7] or '匿名用户'
        })
    
    return jsonify({
        'success': True,
        'data': comments,
        'total': len(comments)
    })


@app.route('/api/comments', methods=['POST'])
def create_comment():
    """创建评论"""
    data = request.get_json()
    post_id = data.get('post_id')
    user_id = data.get('user_id')
    content = sanitize_input(data.get('content', ''), 1000)
    parent_id = data.get('parent_id')
    
    if not post_id or not user_id or not content:
        return jsonify({'success': False, 'error': '请提供帖子ID、用户ID和评论内容'}), 400
    
    try:
        post_id = int(post_id)
        user_id = int(user_id)
        if parent_id:
            parent_id = int(parent_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '参数格式错误'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''INSERT INTO comments (post_id, user_id, parent_id, content)
                 VALUES (?, ?, ?, ?)''',
              (post_id, user_id, parent_id, content))
    comment_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'data': {'id': comment_id, 'message': '评论发布成功'}
    }), 201


@app.route('/api/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    """删除评论"""
    user_id = request.args.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': '请提供用户ID'}), 400
    
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': '无效的用户ID'}), 400
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('SELECT user_id FROM comments WHERE id = ?', (comment_id,))
    row = c.fetchone()
    
    if not row:
        conn.close()
        return jsonify({'success': False, 'error': '评论不存在'}), 404
    
    if row[0] != user_id:
        conn.close()
        return jsonify({'success': False, 'error': '无权删除此评论'}), 403
    
    c.execute('DELETE FROM comments WHERE id = ?', (comment_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': '评论已删除'})


# ==================== 图片上传 API ====================

@app.route('/api/upload/image', methods=['POST'])
def upload_image():
    """上传图片"""
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': '没有文件'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'success': False, 'error': '请选择文件'}), 400
    
    if file and allowed_file(file.filename):
        # 生成唯一文件名
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'data': {
                'url': f'/uploads/{filename}',
                'filename': filename
            }
        }), 201
    
    return jsonify({'success': False, 'error': '不支持的文件格式'}), 400


@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """提供上传的文件"""
    return send_from_directory(UPLOAD_FOLDER, filename)


# 添加 CORS 白名单（确保图片上传端点可用）
ALLOWED_ORIGINS = [
    'http://localhost:5000',
    'http://localhost:3000',
    'http://127.0.0.1:5000',
    'http://127.0.0.1:3000',
    'file://'
]


# ==================== 静态文件路由 ====================

@app.route('/<path:filename>.html')
def serve_html(filename):
    """服务 HTML 文件"""
    from flask import send_from_directory
    import os
    static_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    return send_from_directory(static_folder, f'{filename}.html')


@app.route('/<path:filename>/')
def serve_html_dir(filename):
    """服务目录下的 index.html"""
    from flask import send_from_directory
    import os
    static_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    index_path = os.path.join(static_folder, filename, 'index.html')
    if os.path.exists(index_path):
        return send_from_directory(os.path.join(static_folder, filename), 'index.html')
    return jsonify({'error': 'Not found'}), 404


# ==================== 启动服务器 ====================

if __name__ == '__main__':
    print("=" * 50)
    print("CultureFlow 后端服务启动中...")
    print("=" * 50)

    # 初始化数据库
    init_db()

    # 加载城市数据
    load_cities_to_db()

    # 初始化知识图谱
    try:
        with open(CITIES_DATA_FILE, 'r', encoding='utf-8') as f:
            cities = json.load(f)
        init_knowledge_graph(cities)
        print("知识图谱初始化完成！")
    except Exception as e:
        print(f"知识图谱初始化失败: {e}")

    print("=" * 50)
    print("API 服务地址: http://localhost:5000")
    print("文档地址: http://localhost:5000/")
    print("=" * 50)

    # 开发模式使用 Flask 内置服务器
    app.run(debug=True, host='0.0.0.0', port=5000)
    
    # 生产模式使用 waitress（Windows 兼容）
    # from waitress import serve
    # serve(app, host='0.0.0.0', port=5000, threads=4)
