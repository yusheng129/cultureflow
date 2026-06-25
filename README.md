# 🌆 CultureFlow · 全球街头文化知识图谱平台

> 一个聚合全球街头文化数据的智能分析平台 —— 把嘻哈、滑板、涂鸦、霹雳舞、街头时尚的碎片信息，整合到一张可查询的知识图谱里。

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-毕设完成-success)

---

## 📖 项目简介

CultureFlow 是一个面向**街头文化爱好者**的垂直数据平台。用户可以：

- 🗺️ **浏览世界地图**：可视化全球 20+ 个街头文化重镇
- 🔍 **查询知识图谱**：探索城市、艺术家、事件、文化风格之间的关联
- 🤖 **AI 问答**：向 MiniMax 大模型提问文化相关问题
- 📊 **看趋势分析**：基于 NLP 的关键词提取、情感分析、热度计算
- 📅 **浏览时间线**：从 1973 Hip-Hop 诞生到 2006 Banksy 展览的 40+ 里程碑
- 👥 **社区互动**：发帖、评论、收藏感兴趣的城市

---

## 🎯 解决的痛点

市面上没有专门聚合全球街头文化数据的系统。想查「纽约 vs 东京的滑板文化差异」这种问题，要在 Wikipedia、Reddit、YouTube 拼凑信息。CultureFlow 把这些碎片信息**结构化 + 知识图谱 + AI**，让用户一站式了解「哪座城市玩什么、有什么艺术家、什么时候兴起」。

---

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | Python 3.10+ / Flask / Flask-CORS |
| **数据库** | SQLite（9 张表） |
| **AI** | MiniMax API（OpenAI 兼容，模型 MiniMax-M2.5） |
| **NLP** | jieba 分词 + 自建文化词典 + TF-IDF |
| **认证** | JWT (HS256) + bcrypt |
| **前端** | HTML5 + 原生 JS + D3.js + ECharts |
| **可视化** | D3.js 世界地图、ECharts 雷达图、时间轴 |
| **数据** | JSON 文件（cities.json + world-atlas.json） |

---

## 📂 项目结构

```
cultureflow/
├── backend/                    # Flask 后端
│   ├── app.py                  # 主应用（2200 行，20+ API）
│   ├── ai.py                   # AI 推荐 + 趋势分析（405 行）
│   ├── knowledge_graph.py      # 知识图谱实现（386 行）
│   ├── nlp_analysis.py         # NLP 分析模块（399 行）
│   ├── minimax.py              # MiniMax API 封装（233 行）
│   ├── seed_data.py            # 数据初始化（618 行）
│   ├── verify_data.py          # 数据验证脚本（273 行）
│   └── cultureflow.db          # SQLite 数据库（不上传）
├── data/                       # 原始数据
│   ├── cities.json             # 20+ 城市文化数据
│   └── world-atlas.json        # D3.js 世界地图数据
├── js/                         # 前端脚本
│   ├── auth.js
│   ├── community.js
│   ├── trend.js
│   └── utils.js
├── static/                     # 静态资源
│   └── images/
├── *.html                      # 12 个前端页面
└── README.md
```

---

## 🚀 快速启动

### 1. 克隆仓库

```bash
git clone https://github.com/你的用户名/cultureflow.git
cd cultureflow
```

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `backend/.env` 文件：

```env
# MiniMax API（可选，未配置时走本地降级）
MINIMAX_API_KEY=你的密钥
MINIMAX_BASE_URL=https://api.minimax.chat/v1

# JWT 密钥
JWT_SECRET=your-secret-key-change-in-production

# 数据库
DATABASE=cultureflow.db
```

### 4. 初始化数据库 + 灌入数据

```bash
python seed_data.py
```

### 5. 启动服务

```bash
python app.py
```

访问 http://localhost:5000

---

## 📊 核心模块

### 1. 知识图谱（`knowledge_graph.py`）

4 类节点 + 关系边：

```python
self.nodes = {
    'cities': {},      # 城市节点
    'artists': {},     # 艺术家节点
    'events': {},      # 事件节点
    'genres': {}       # 风格节点
}
self.edges = []        # 关系边
```

支持查询：
- 「这个城市的代表艺术家」
- 「这个艺术家活跃在哪些城市」
- 「这种文化的全球分布」

### 2. NLP 分析（`nlp_analysis.py`）

- **分词**：jieba + 自定义词典（补充"嘻哈""街式滑板"等专有名词）
- **关键词提取**：TF-IDF + jieba.analyse
- **情感分析**：基于情感词典的简单打分
- **实体识别**：城市/艺术家模式匹配

### 3. AI 集成（`minimax.py`）

封装 MiniMax API（OpenAI 兼容），3 大应用：
- 文化问答
- 城市描述生成
- 内容分类辅助

**降级策略**：API 失败时自动切换到本地规则引擎，保证可用性 99%。

### 4. 性能优化（`app.py`）

- **TTL 缓存**：城市列表 5 分钟缓存
- **ThreadPoolExecutor**：4 线程异步执行
- **自建连接池**：复用 SQLite 连接
- **限流装饰器**：每 IP 60 秒 30 次请求

### 5. 安全设计

- bcrypt 密码哈希（带盐）
- JWT Token（24 小时过期）
- SQL 注入防护（参数化查询）
- 输入消毒
- 文件上传白名单（png/jpg/jpeg/gif/webp，5MB）
- 跨域 CORS 配置

---

## 📷 功能截图

> 答辩演示时的截图（待补充）

---

## 🗃️ 数据库设计

9 张表：

| 表名 | 作用 |
|------|------|
| `users` | 用户账号 |
| `cities` | 城市文化数据（20+ 城市） |
| `favorites` | 用户收藏 |
| `behaviors` | 用户行为记录（推荐系统用） |
| `posts` | 社区帖子 |
| `comments` | 评论（支持二级回复） |
| `timeline_events` | 街头文化时间线（40+ 事件） |
| `archive_items` | 文化宝库藏品 |
| ... | （其他辅助表） |

---

## 🧪 数据验证

```bash
python verify_data.py
```

输出数据完整性报告，答辩演示前必跑。

---

## 📝 License

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 👤 作者

**你的名字**

- 📧 Email: 2905007716@qq.com
- 🔗 GitHub: [yusheng129](https://github.com/yusheng129))

---

## 🙏 致谢

- [MiniMax](https://www.minimaxi.com/) - 提供 AI 能力
- [D3.js](https://d3js.org/) - 数据可视化
- [jieba](https://github.com/fxsjy/jieba) - 中文分词
- [Flask](https://flask.palletsprojects.com/) - Web 框架
- 街头文化社区的所有内容贡献者

---

> ⭐ 如果这个项目对你有帮助，欢迎点 Star！
