/**
 * CultureFlow Trend Page Module
 * 处理趋势页面的动态数据加载和交互
 */

const API_BASE_URL = 'http://localhost:5000';

// ==================== 城市热度榜模块 ====================

class CityRanking {
    constructor(containerSelector) {
        this.container = document.querySelector(containerSelector);
        this.cities = [];
    }

    /**
     * 从API获取城市数据
     */
    async fetchCities() {
        try {
            const response = await fetch(`${API_BASE_URL}/api/cities`);
            const result = await response.json();
            
            if (result.success) {
                this.cities = result.data;
                // 按热度分数排序
                this.cities.sort((a, b) => b.score - a.score);
                return this.cities;
            }
        } catch (error) {
            console.error('获取城市数据失败:', error);
            return this.getFallbackCities();
        }
    }

    /**
     * 获取备用静态数据（API不可用时）
     */
    getFallbackCities() {
        return [
            { id: 'nyc', name: { zh: '纽约', en: 'New York' }, country: '美国', score: 98400 },
            { id: 'london', name: { zh: '伦敦', en: 'London' }, country: '英国', score: 87100 },
            { id: 'tokyo', name: { zh: '东京', en: 'Tokyo' }, country: '日本', score: 76800 },
            { id: 'shanghai', name: { zh: '上海', en: 'Shanghai' }, country: '中国', score: 65200 },
            { id: 'seoul', name: { zh: '首尔', en: 'Seoul' }, country: '韩国', score: 59000 }
        ];
    }

    /**
     * 渲染城市排行榜
     */
    render(topN = 10) {
        if (!this.container) return;
        
        const topCities = this.cities.slice(0, topN);
        const maxScore = topCities[0]?.score || 1;
        
        const html = topCities.map((city, index) => {
            const percentage = Math.round((city.score / maxScore) * 100);
            const types = city.types || [];
            const typeTag = types.length > 0 ? this.getTypeTag(types[0]) : '';
            
            return `
                <div class="group cursor-pointer" onclick="window.openCityDetail('${city.id}')">
                    <div class="flex justify-between text-xs font-headline mb-1 uppercase tracking-tighter">
                        <span>#${index + 1} ${city.name?.zh || city.name?.en || city.id}</span>
                        <span class="text-primary-fixed">${this.formatNumber(city.score)}</span>
                    </div>
                    <div class="h-2 bg-surface-container-highest">
                        <div class="h-full bg-primary-fixed transition-all duration-500" style="width: ${percentage}%"></div>
                    </div>
                    ${typeTag ? `<span class="text-[10px] opacity-40">${typeTag}</span>` : ''}
                </div>
            `;
        }).join('');
        
        this.container.innerHTML = html;
    }

    /**
     * 获取类型标签
     */
    getTypeTag(type) {
        const typeMap = {
            'hiphop': '嘻哈',
            'skateboard': '滑板',
            'graffiti': '涂鸦',
            'street': '街头文化'
        };
        return typeMap[type] || type;
    }

    /**
     * 格式化数字
     */
    formatNumber(num) {
        if (num >= 1000000) {
            return (num / 1000000).toFixed(1) + 'M';
        } else if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num.toString();
    }
}

// ==================== 艺人热度榜模块 ====================

class ArtistRanking {
    constructor(containerSelector) {
        this.container = document.querySelector(containerSelector);
        this.artists = [];
    }

    /**
     * 从API获取艺人趋势数据
     */
    async fetchTrends() {
        try {
            const response = await fetch(`${API_BASE_URL}/api/ai/trend?q=artist`);
            const result = await response.json();
            
            if (result.success && result.data?.artists) {
                this.artists = result.data.artists;
                return this.artists;
            }
        } catch (error) {
            console.error('获取艺人趋势数据失败:', error);
        }
        return this.getFallbackArtists();
    }

    /**
     * 获取备用静态艺人数据
     */
    getFallbackArtists() {
        return [
            {
                id: 'asap-rocky',
                name: 'A$AP Rocky',
                fans: 12400000,
                trend: 12.4,
                avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuAOrEBg2HKcOHNSfqc1Vr236wIoNZO3lhD79GTC4-GbqC1GaNWrueExMgLbtKrODTjKIUs3BVFEvqUoCem4jjQ-PpQwEYgGjtcnbOdQXxYjiu18_xO2Lwp5x-myudwjSULU3CQQQ8KsMelgLgtyNF1QcLf_im2l5fRqTHKvpNsk4DimuksjoP8rIfsKUhK0c7jsEBuJX_twl1hzX79onJsTXbSeSyubYPkJGWjSMQYCNNP_vlgieFBalkDYM79Q-Ka4Pfi7MMwkLUWX',
                type: 'hiphop'
            },
            {
                id: 'nyjah-huston',
                name: 'Nyjah Huston',
                fans: 5100000,
                trend: 8.2,
                avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuAAM3_i6rD5cD9jKNTqSnnU6UDEdDYLLyRprXzNHhl8BgXRCpzEhQYwT8n7YGTLYUJeLELJHu77ESVqQn7VMcV0aGYbjLCS4ceFnb3nQ6Yg25Yjo8y6njxDnKYRDY_oV2wD1jTwyVPXfqE6eTFoVyCr79IxF2H1d4YmSlWFm6F78PzoMhKhh0o6zHL4SBKxmnpmDLsyN7VOjR_yv0tIeIAfBNZQ0DcJqoDw21wAa-mQMmbCEXFcLH1iV_WvWLdUHDnvg6WfzWjMyKnF',
                type: 'skateboard'
            }
        ];
    }

    /**
     * 渲染艺人排行榜
     */
    render() {
        if (!this.container) return;
        
        const borderColors = {
            'hiphop': 'border-secondary-container',
            'skateboard': 'border-primary-fixed',
            'graffiti': 'border-[#FF6B35]'
        };
        
        const html = this.artists.map(artist => {
            const borderColor = borderColors[artist.type] || 'border-secondary-container';
            const typeColors = {
                'hiphop': '#6B00D7',
                'skateboard': '#FFE600',
                'graffiti': '#FF6B35'
            };
            const typeColor = typeColors[artist.type] || '#6B00D7';
            
            return `
                <div class="flex items-center gap-3 p-3 bg-surface-container-low border-l-2 ${borderColor} hover:bg-surface-container transition-colors cursor-pointer">
                    <img class="w-10 h-10 grayscale hover:grayscale-0 transition-all cursor-pointer" 
                         src="${artist.avatar}" 
                         alt="${artist.name}"
                         onerror="this.src='https://via.placeholder.com/40'"/>
                    <div class="flex-1">
                        <p class="font-headline font-bold text-sm">${artist.name}</p>
                        <p class="text-[10px] opacity-60">${this.formatNumber(artist.fans)} 粉丝</p>
                    </div>
                    <div class="text-right">
                        <span class="text-[10px] font-headline" style="color: ${typeColor}">+${artist.trend}%</span>
                    </div>
                </div>
            `;
        }).join('');
        
        this.container.innerHTML = html;
    }

    /**
     * 格式化数字
     */
    formatNumber(num) {
        if (num >= 1000000) {
            return (num / 1000000).toFixed(1) + 'M';
        } else if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num.toString();
    }
}

// ==================== 话题热度榜模块 ====================

class TopicRanking {
    constructor(containerSelector) {
        this.container = document.querySelector(containerSelector);
        this.topics = [];
    }

    /**
     * 获取话题数据
     */
    async fetchTopics() {
        // 话题数据通常需要专门的数据源，暂时使用静态数据
        this.topics = this.getStaticTopics();
        return this.topics;
    }

    /**
     * 静态话题数据
     */
    getStaticTopics() {
        return [
            { tag: '#VansStyle73', views: 1200000000 },
            { tag: '#HipHopAwards', views: 840000000 },
            { tag: '#StreetArtNYC', views: 430000000 },
            { tag: '#SkateLife', views: 320000000 },
            { tag: '#Underground', views: 280000000 }
        ];
    }

    /**
     * 渲染话题排行榜
     */
    render() {
        if (!this.container) return;
        
        const html = this.topics.map(topic => `
            <div class="flex justify-between items-center py-2 border-b border-surface-container-highest hover:bg-surface-container-low cursor-pointer transition-colors">
                <span class="font-headline text-xs text-primary-fixed">${topic.tag}</span>
                <span class="text-[10px] opacity-50">${this.formatNumber(topic.views)} 阅读</span>
            </div>
        `).join('');
        
        this.container.innerHTML = html;
    }

    /**
     * 格式化数字
     */
    formatNumber(num) {
        if (num >= 1000000000) {
            return (num / 1000000000).toFixed(1) + 'B';
        } else if (num >= 1000000) {
            return (num / 1000000).toFixed(0) + 'M';
        } else if (num >= 1000) {
            return (num / 1000).toFixed(0) + 'K';
        }
        return num.toString();
    }
}

// ==================== 实时动态流模块 ====================

class LiveFeed {
    constructor(containerSelector) {
        this.container = document.querySelector(containerSelector);
        this.posts = [];
        this.page = 1;
        this.limit = 10;
    }

    /**
     * 获取动态数据：优先从 /api/posts 真实接口取数，失败回退到静态数据
     */
    async fetchPosts() {
        try {
            const apiBase = (window.location.protocol === 'file:') ? 'http://localhost:5000' : '';
            const resp = await fetch(apiBase + '/api/posts?limit=' + this.limit + '&page=' + this.page);
            const result = await resp.json();
            if (result && result.success && Array.isArray(result.data) && result.data.length > 0) {
                this.posts = result.data.map(p => this._adaptApiPost(p));
                return this.posts;
            }
        } catch (e) {
            console.warn('实时动态流 API 失败，使用静态数据:', e);
        }
        this.posts = this.getStaticPosts();
        return this.posts;
    }

    /**
     * 把后端 post 格式适配成 LiveFeed 渲染所需的格式
     */
    _adaptApiPost(p) {
        const typeColorMap = {
            'hiphop':    '#FFE600',
            'skateboard':'#6B00D7',
            'graffiti':  '#FF6B35',
            'fashion':   '#00D7FF',
            'breaking':  '#D7FF00',
            'street':    '#FF006B',
            'music':     '#A78BFA',
            'general':   '#9CA3AF'
        };
        const nick = p.author || p.nickname || p.user_nickname || ('USER_' + (p.user_id || '?'));
        const avatar = this._generateAvatar(nick);
        const time = this._formatRelativeTime(p.created_at);
        return {
            id: 'post-' + p.id,
            author: {
                name: nick,
                avatar: avatar,
                location: this._extractLocation(p.title, p.content)
            },
            content: (p.content || p.title || '').slice(0, 180),
            type: p.category || 'general',
            typeColor: typeColorMap[p.category] || '#9CA3AF',
            image: p.image_url || null,
            likes: p.likes || 0,
            comments: p.comment_count || p.comments_count || 0,
            time: time
        };
    }

    _generateAvatar(name) {
        const initial = (name || 'U')[0].toUpperCase();
        const colors = ['#FFE600','#6B00D7','#FF6B35','#00D7FF','#D7FF00','#FF006B'];
        const color = colors[initial.charCodeAt(0) % colors.length];
        const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60">'
          + '<rect width="60" height="60" fill="' + color + '"/>'
          + '<text x="30" y="38" font-family="Space Grotesk,sans-serif" font-size="24" font-weight="900" fill="#131313" text-anchor="middle">' + initial + '</text>'
          + '</svg>';
        return 'data:image/svg+xml,' + encodeURIComponent(svg);
    }

    _extractLocation(title, content) {
        const cities = ['纽约','伦敦','东京','柏林','首尔','洛杉矶','巴黎','上海','香港',
                        '迈阿密','孟菲斯','圣保罗','开普敦','孟买','莫斯科','墨西哥城',
                        '巴塞罗那','阿姆斯特丹','悉尼','迪拜','多伦多','曼谷','新加坡','雅加达'];
        const text = (title || '') + (content || '');
        for (const c of cities) {
            if (text.includes(c)) return c;
        }
        return '全球';
    }

    _formatRelativeTime(ts) {
        if (!ts) return '刚刚';
        try {
            const d = new Date(ts.replace(' ', 'T'));
            const diff = (Date.now() - d.getTime()) / 1000;
            if (diff < 60) return '刚刚';
            if (diff < 3600) return Math.floor(diff / 60) + '分钟前';
            if (diff < 86400) return Math.floor(diff / 3600) + '小时前';
            if (diff < 86400 * 30) return Math.floor(diff / 86400) + '天前';
            return d.toISOString().slice(0, 10);
        } catch (e) {
            return '近期';
        }
    }

    /**
     * 静态帖子数据
     */
    getStaticPosts() {
        return [
            {
                id: 'post-1',
                author: {
                    name: 'BEAT_GEN_01',
                    avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuD6utIcWmXCWyx7GG2DFrRJ8SPjKf_0aXUAM50XjVf1qk31TwphfNP8pwW5EOvUYKOQ0_T_OnM4huM9-eKcSarTcGZwp87e5d2rumN_D4G9PVLkwVyqMa8Pv1qk8f6RjkWwSSg1q0XO1xBBEgungpqJYPlG2Ewky4Ju1I_jRhzQ49A1SiBKujsjZ84YhdlIHge8nlwoLYs86zJarKTmYDye7ExAWwrcARdV_49i96ngTZ8YVOIL3qhooJnR911vb_cEhVgbuzhqdVTD',
                    location: '纽约'
                },
                content: '刚刚在布鲁克林捕捉到最纯正的地下说唱现场，那种冲击力是录音室永远无法模拟的。#HipHopLives #Underground',
                type: 'hiphop',
                typeColor: '#FFE600',
                image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuAK4H6KrXGlMzu7lqD60p1ncywI9kXZHoFLjZ8v6RyxDmOCULHgKZqr6MP9VpLrhl0L6N-5GJoKlssrw1CaDJvOQDEoJzKVMCaavHPXq23WWtn6PGv1XYSJe-Ji3y1dh4dXRuL5EN6MAv3-o-Db1CLr6N7cUPs1MTI0vhF6txd4oe8G-z-M9dh1SI0-kaKtJi2ojIN26q9sFj81t-k67ZT3649wWN6KU8xwfvKA6e4rMJYAHGVqAth0vzXVHrYqQ8-IGGNF7gmnVsPy',
                likes: 1200,
                comments: 234,
                time: '2分钟前'
            },
            {
                id: 'post-2',
                author: {
                    name: 'SKATEFree',
                    avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuAuRZPCUu1J9Vj3WkY2TIXrXj5-VpPXiPxUwDtJctaImDl_oXh-VSkjCznJ7cKDM8Z8rlYhQ3PqJ397RlnrPLFQhaTXKYUslKCkhR-ojEHTm9yqL7TGF8oorniRvLUzStN-x3hBULOkmEbsxAVhefiTCxsn7ZzNLP_f3zLIwJgoD8B2MRr_D4MKNtAiEZzsSXiCPxrRCNHKYdzq_0ORqzlRQjFke5hk2salQ9f21pRrAFYhTpkoenbP1TWvxApsHcCFg1dcQJe2FW4p',
                    location: '伦敦'
                },
                content: '新的滑板公园刚刚落成，这里的U型池设计简直是天才之作。快来体验！ #SouthbankSkate #SkateLife',
                type: 'skateboard',
                typeColor: '#6B00D7',
                image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBSF1cHTBCxt2w2R_0qXR089lbpvFMDv-q1hADHx3JyASBFVQPOq0Qai9ZkD-NLaJM4z2-clf-aPMchO4eioAPMBHOvXSRZyoM-jEjNf1-D_33nHhPgLHzqAz-f6BuN9f23QpY9-JWICPa0-QXMCdRIQ4ggc7QAOIMjhZiTtIHDGCKeSJ-XSbdZ8QQ_JBOtercEj3-SexvyhZ89ziFS6s2yCwQrUnJG9UO8N6FX2VuZwsqJgyLWC4guDhBExbkTPmsYM_jToVcjmmIZ',
                likes: 856,
                comments: 89,
                time: '12分钟前'
            },
            {
                id: 'post-3',
                author: {
                    name: 'VANDAL_TAG',
                    avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuA1WG8Q33DUsoMRdzwxp-0GS_slQEhi0I5tZ-CYi9oXkdBaPDb1e0yZ3gZ3HEQWIr1CExa3_Y_9DeQBfrZ-cgd-pWTo6scdcBQYV33Rn7YruQY6HWti0TbvoANPNhMkivRviGBZi35JPvMM5F1gj1padf3qIuaeFni7u9yOneyvPBToniypxhQjZfAuSggpZBPmKrQ0j6WScXEEfxGOCyQLzaZEXzyCbsIRbR7faTQ0gIvygFUsAEKAUMoFDzgtUmh4VvEvH4nGTW1p',
                    location: '柏林'
                },
                content: '柏林墙上的新作品，关于自由与抗争的永恒命题。#GraffitiArt #BerlinStreet',
                type: 'graffiti',
                typeColor: '#FF6B35',
                image: null,
                likes: 3400,
                comments: 156,
                time: '28分钟前'
            }
        ];
    }

    /**
     * 渲染动态流
     */
    render() {
        if (!this.container) return;
        
        const html = this.posts.map(post => this.renderPost(post)).join('');
        
        // 在标题后插入帖子
        const title = this.container.querySelector('h2');
        if (title) {
            const postsContainer = document.createElement('div');
            postsContainer.className = 'space-y-6';
            postsContainer.innerHTML = html;
            title.insertAdjacentElement('afterend', postsContainer);
        }
    }

    /**
     * 渲染单个帖子
     */
    renderPost(post) {
        const imageHtml = post.image ? `
            <div class="aspect-video bg-surface-container-highest overflow-hidden">
                <img class="w-full h-full object-cover grayscale group-hover:grayscale-0 transition-all" 
                     src="${post.image}" 
                     alt="${post.type}"/>
            </div>
        ` : '';
        
        return `
            <article class="bg-surface-container-low border-l-4 p-6 hover:bg-surface-container transition-colors group" 
                     style="border-left-color: ${post.typeColor}">
                <div class="flex justify-between mb-4">
                    <div class="flex items-center gap-3">
                        <div class="w-12 h-12 bg-surface-container-highest">
                            <img class="w-full h-full grayscale group-hover:grayscale-0 transition-all"
                                 src="${post.author.avatar}"
                                 alt="${post.author.name}"
                                 onerror="this.onerror=null;this.src='data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2760%27 height=%2760%27%3E%3Crect width=%2760%27 height=%2760%27 fill=%27%23FFE600%27/%3E%3C/svg%3E';"/>
                        </div>
                        <div>
                            <p class="font-headline font-bold">${post.author.name}</p>
                            <p class="text-[10px] opacity-50">${post.time} · ${post.author.location}</p>
                        </div>
                    </div>
                    <span class="px-2 py-1 h-fit text-[10px] font-headline font-bold text-white" 
                          style="background-color: ${post.typeColor}">
                        ${this.getTypeName(post.type)}
                    </span>
                </div>
                <p class="text-sm leading-relaxed mb-4">${post.content}</p>
                ${imageHtml}
                <div class="flex gap-6 mt-4">
                    <button class="flex items-center gap-1 text-[10px] font-headline opacity-60 hover:opacity-100 hover:text-red-400 transition-all" 
                            onclick="handleLike('${post.id}', this)">
                        <span class="material-symbols-outlined text-sm">favorite</span>
                        <span>${this.formatNumber(post.likes)}</span>
                    </button>
                    <button class="flex items-center gap-1 text-[10px] font-headline opacity-60 hover:opacity-100 transition-all">
                        <span class="material-symbols-outlined text-sm">chat_bubble</span>
                        <span>${this.formatNumber(post.comments)}</span>
                    </button>
                    <button class="flex items-center gap-1 text-[10px] font-headline opacity-60 hover:opacity-100 transition-all">
                        <span class="material-symbols-outlined text-sm">share</span>
                        <span>分享</span>
                    </button>
                </div>
            </article>
        `;
    }

    /**
     * 获取类型中文名
     */
    getTypeName(type) {
        const typeMap = {
            'hiphop': '嘻哈',
            'skateboard': '滑板',
            'graffiti': '涂鸦',
            'street': '街头',
            'fashion': '时尚',
            'breaking': '霹雳舞',
            'music': '音乐',
            'general': '综合'
        };
        return typeMap[type] || type;
    }

    /**
     * 格式化数字
     */
    formatNumber(num) {
        if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num.toString();
    }
}

// ==================== 全局统计模块 ====================

class GlobalStats {
    constructor() {
        this.stats = {
            totalActivities: 2847,
            activeArtists: 1203
        };
    }

    /**
     * 从API获取统计数据
     */
    async fetchStats() {
        try {
            const response = await fetch(`${API_BASE_URL}/api/stats`);
            const result = await response.json();
            
            if (result.success) {
                this.stats.totalActivities = result.data.cities + result.data.favorites;
                this.stats.activeArtists = result.data.users;
                return this.stats;
            }
        } catch (error) {
            console.error('获取统计数据失败:', error);
        }
        return this.stats;
    }

    /**
     * 更新页面上的统计数字
     */
    updateDisplay() {
        const activityEl = document.querySelector('[data-stat="activities"]');
        const artistsEl = document.querySelector('[data-stat="artists"]');
        
        if (activityEl) {
            activityEl.textContent = this.formatNumber(this.stats.totalActivities);
        }
        if (artistsEl) {
            artistsEl.textContent = this.formatNumber(this.stats.activeArtists);
        }
    }

    /**
     * 格式化数字
     */
    formatNumber(num) {
        if (num >= 1000) {
            return num.toLocaleString();
        }
        return num.toString();
    }
}

// ==================== 全局函数 ====================

/**
 * 点赞处理
 */
async function handleLike(postId, buttonEl) {
    // 获取当前用户
    const savedUser = localStorage.getItem('cultureflow_user');
    if (!savedUser) {
        alert('请先登录');
        return;
    }

    try {
        const userData = JSON.parse(savedUser);
        const response = await fetch(`${API_BASE_URL}/api/behaviors`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: userData.user_id,
                action_type: 'like',
                target_id: postId,
                target_type: 'post'
            })
        });

        const result = await response.json();
        if (result.success) {
            const countEl = buttonEl.querySelector('span:last-child');
            const currentCount = parseInt(countEl.textContent.replace(/[K]/g, '')) || 0;
            const newCount = currentCount + 1;
            countEl.textContent = newCount >= 1000 ? (newCount / 1000).toFixed(1) + 'K' : newCount;

            // 添加心形动画
            const icon = buttonEl.querySelector('.material-symbols-outlined');
            icon.style.color = '#ff4444';
            icon.style.transition = 'transform 0.2s';
            icon.style.transform = 'scale(1.3)';
            setTimeout(() => {
                icon.style.transform = 'scale(1)';
            }, 200);
        }
    } catch (error) {
        console.error('点赞失败:', error);
        // 仍然更新UI作为本地反馈
        const countEl = buttonEl.querySelector('span:last-child');
        const currentCount = parseInt(countEl.textContent.replace(/[K]/g, '')) || 0;
        countEl.textContent = (currentCount + 1) >= 1000 ? ((currentCount + 1) / 1000).toFixed(1) + 'K' : currentCount + 1;
        const icon = buttonEl.querySelector('.material-symbols-outlined');
        icon.style.color = '#ff4444';
    }
}

/**
 * 打开城市详情
 */
function openCityDetail(cityId) {
    // 跳转到地图页面并定位到该城市
    window.location.href = `map.html?city=${cityId}`;
}

/**
 * 初始化趋势页面
 */
async function initTrendPage() {
    console.log('初始化趋势页面...');
    
    // 初始化各模块
    const cityRanking = new CityRanking('#city-ranking-list');
    const artistRanking = new ArtistRanking('#artist-ranking-list');
    const topicRanking = new TopicRanking('#topic-ranking-list');
    const liveFeed = new LiveFeed('#live-feed-container');
    const globalStats = new GlobalStats();
    
    // 并行加载数据
    await Promise.all([
        cityRanking.fetchCities(),
        artistRanking.fetchTrends(),
        topicRanking.fetchTopics(),
        liveFeed.fetchPosts(),
        globalStats.fetchStats()
    ]);
    
    // 渲染页面
    cityRanking.render(5);
    artistRanking.render();
    topicRanking.render();
    liveFeed.render();
    globalStats.updateDisplay();
    
    console.log('趋势页面初始化完成');
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', initTrendPage);

// 导出模块供外部使用
window.TrendModule = {
    CityRanking,
    ArtistRanking,
    TopicRanking,
    LiveFeed,
    GlobalStats,
    initTrendPage
};
