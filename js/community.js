/**
 * CULTUREFLOW - Community Page JavaScript Module
 * 社区页面模块化脚本
 */

// ============================================================================
// CONFIGURATION
// ============================================================================
const CommunityConfig = {
    API_BASE: '/api',
    POSTS_PER_PAGE: 10,
    SCROLL_THRESHOLD: 200,
    LIKE_ANIMATION_DURATION: 300,
    DEBOUNCE_DELAY: 150,
};

// ============================================================================
// SAMPLE DATA - 真实感社区数据
// ============================================================================
const sampleUsers = [
    {
        id: 'u001',
        name: 'ASAP_ROCKY_官方',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuCyiAq3KyUTxQGMIR8EutiK7Ep-A5tuQtmBX9rqQF9IJO5KqyAlmO5NG-YpWnSt_d-DKr_c1dV7R0wrHvLJPKNb4r11K6cOLYOijwLm0fA0Ba7-8NRk8jvhcSQp8xqAiTvnwP8pVXXjfuFahZTJsU2RvZ6B9nGCi73CTwV4LJXlhcIp0T2oC71vvumWxjNQpdwPyqKwxvBMnChoOz5ChuiHac3OaCeb8SVsx5JekrN0qrZL7OD9gB9UpZ1czRp7tkTgjFNwrSer_T-7',
        handle: '@asaprocky',
        location: '纽约 哈林区',
        verified: true,
        followers: 12500000,
        badge: 'VERIFIED_ARTIST',
    },
    {
        id: 'u002',
        name: '菜鸟撕裂者_SH',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuC9epKAj4MMPkDx9KSYdavc4zpbIlpKkw6sWKchrkACXehUy-rw9OT6x9ZwG43naYVOhA2zR4h6JmYqSNjYR_gj7JpH43qKaQdBpiaOt0o7er7VZjkS4SYu52y8_H820PBMpcA4H1dR2kKSAdTRlt-ll7uYmh603v-NUS_d10Bu2LxZRrvzNEKm859LRtI1E7MK82d-At1kHCnPobpImeM7ERrzh9593HfR4JP3ZGGmWxvk-UiBerHxdN6r4oNjYKlTxnkcyF7SNvrs',
        handle: '@sk8noob_sh',
        location: '上海 SMP滑板公园',
        verified: false,
        followers: 342,
        badge: 'SKATER',
    },
    {
        id: 'u003',
        name: 'NYJAH_HUSTON_官方',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBAM5MzGJECVsDFm4wC5a-eA1KR0YQ0C4dWcVS5p0lYjMeFxklJcXDzH2choCcY58h4Z0n_b9iY-PLUvcosZvAzEMte30xDt28N5C3k9qm17cW4xl3sPGntf-iVbI9or0k-kXUilahK2h0qcS4nVwU_aopZro4dd-pTOmstWUM-QJrspuv0H_jD9lZLfHWT3B929Vj6hj4iIdldQnuNIwk5Nv65aTpPyT5xw6NFgI-R2_pw-V5geNfGFLjTux1rtshpqa7Z1SJxh3te',
        handle: '@nyjah_huston',
        location: '洛杉矶',
        verified: true,
        followers: 3200000,
        badge: 'PRO_SKATER',
    },
    {
        id: 'u004',
        name: 'XGAMES_官方',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuDj2JxnDS3HD5ehxM6wZJv5m2fLacXsVRelaIusSDbX3GAATKdO2TgsrXoow1o64y3YOX5c7oLnOmNForEUGoDQN7sdO0ZIj9J7DQ7B8chFdHO22Uecl_tQPwe9nYluAzAxF7fcxUYJCTnuTNrOGx4sYAhOvsOwWN4JHVBf3ctgHSdqW1U71seroWTH5IsbRbTMuvgBsOVio1ypgtnJjgSDi-aZ4aA_u4oWrp_UONx-8uWq6QWVPUHEmpEUj-oEaoem2rQv_aMC8J5J',
        handle: '@xgamges',
        location: '全球',
        verified: true,
        followers: 5800000,
        badge: 'EVENT_ORG',
    },
    {
        id: 'u005',
        name: '2026奥运观察',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuDpBQoUxigPfAPXiOyt0hG2eUzucWP7dwqoQoPiaGBn6rVoyJtl_9xqj_7NfNjM9qNE6B0j2n29DpeYYLVDlRTJRxZarMHemVqH1yyDeyrLPU4M0wBMBxsXfyAhXmvDh_jEhU9XNDNb2X4AfVoj5otXahx9cyA9uroY0CMh39Vv385UHxCYWxQu5quYKMlfIc_fxaMwweUmMoHoKkSzNZxBgohUvyl8B_MQqsT65YJS-WgA50usEFyO8zWCmXrdI-GYhQVi5Rk4GCaR',
        handle: '@olympic2026',
        location: '全球',
        verified: true,
        followers: 8900000,
        badge: 'SPORTS_MEDIA',
    },
    {
        id: 'u006',
        name: '破坏之王_VANDAL',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBD1CAtMqzD6CUtihpSHxSS9zFDOPb-iyP7XUvE-pR-FU2mnNrq-zkzfjx0yOPdn0oZIpuBYNFYgre12wIRqLbU3PZmwrxR143A83SPNl9z6CDAoarpJxmJRdA282sTzHkX64FSgTBkkV9bi3CtnaIVsva2vWzXiboB1Zu62e4loB4Gxw2btfe0fo749u-0HlKKXmreFTqHkUO0ObP5y8VB-G-cRflLIYGuiO5GEluGCR5yYgdVX8pnnMsKoOW_LJzwuf44Ht6IWFKg',
        handle: '@vandal_king',
        location: '北京 798艺术区',
        verified: false,
        followers: 8240,
        badge: 'GRAFFITI_LEGEND',
    },
    {
        id: 'current_user',
        name: '心流建筑师_ARCHITECT',
        avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuD-V9L-MpY00fWddg_9N2VttslRNsKWYeT544Vkkkb8Q9k_pYJnXyUFUdopiLHSXXqxvraUMGnlDYSxBc02nFMsfSpWhei-uRjHi-EnljPt4WQwNwpCeiAV1P92tT73hUCmY98AWKYJ9ZpWhAxp-SGq1Z0xZP-_2k0S6GtiZnPxi1xnhLoX3XtK5yeGRAHUgLp39HR5s_HuHKddcGfy88_J__DtHxDNZSdE7U9mqM8_l37iNMXUny9Xg20RwIQVzl0EblYM9EMujDw4',
        handle: '@flow_architect',
        location: '我的街区',
        verified: false,
        followers: 128,
        badge: 'CREATOR',
    }
];

const samplePosts = [
    {
        id: 'p001',
        user: sampleUsers[0],
        title: 'TRAVIS SCOTT 的新专辑极具建筑美学。',
        content: '第三首和第四首曲目之间的纹理转换简直是疯狂。我们正在见证当下文化的音景转变。没有界限，只有纯粹的能量...',
        images: [
            'https://lh3.googleusercontent.com/aida-public/AB6AXuArvBkKkV8cTIcoSavDXVnFgx4kFh-AT_XReeUZ2t2Ax6z-YYJ1tL8bxXQCXFnVvVkhBHrj0kKQBljdd7Ih9gJsZ8WP7_loNSpZYtKp3elk-9cxL7aTSBZj3QpCCLrcBP7QG72aowLVFuW-NCHOPVtuvLUc85omtubPI8JoIGmM0CfxBHsdxrOZMCqjp8TQa-FJDI2PAS55pYwtTmsEIsnd5urzrl9DyawJKSHitRGucrojq8AUljLG_Zg-cwMzIx9t55KUimeG8JZU'
        ],
        tags: ['HIPHOP', 'DISCUSSION'],
        timeAgo: '2小时前',
        likes: 12400,
        comments: 842,
        shares: 234,
        color: '#FFE600',
        type: 'image',
    },
    {
        id: 'p002',
        user: sampleUsers[1],
        title: '求助：新手滑板指南 - 街式该选哪种板面？',
        content: '刚开始在 SMP 公园练习。我应该选更宽的板面来增加稳定性，还是选窄一点的方便做翻板动作？目前在纠结 8.25 还是 8.5...',
        images: [
            'https://lh3.googleusercontent.com/aida-public/AB6AXuBhvfvBRqHOeaWclX9mc_MXLC3rMqrB1CnSwCmXPjzbFSupijLZMJqTeYBMfnEWKphqdzPViajYgPe0DHCbJ3l6wcxMVf985Bjm-SVhKWzfF0KXGOYaPkJwclgnNIlK3IB1P1_DkXyq_zFV7o4N_a3vThTU7q-U9nQFykj1SVAvx-3OCQaNBRlqz0fxvZF4kkXevUJAYVmdCiCyZjnsinpk6zb7gAhXtCLSKiQQFTx23As9QEfMCBE5g4dMvRMrs1xnlgWk7hwwzcVG',
            'https://lh3.googleusercontent.com/aida-public/AB6AXuBIlXYqqPeB0myCnaIfyN40NuL5BwRazyr5OAQCwi9-9cXKBx9Gj7NGTyAuA--6aaDTUQ5CwZo_bcdLnnsK4c2IVs6XaeeKnf5orqSyDiSxIHlAp-8UZ2Zmo-vwOL2r6tXlZUBIID-TVLqGMZTygiq8VTtJ5hrCYzDBc19hn03vRHExm3YrZLhrARQn1dTY7H7sEhzKCJ_dDYuMhCrnAbqC-laKF52C1DFdEIOWvUN3Uz8NQNFjNXWkQNS_Sx0EBT9GQUJvQFLLLz2P'
        ],
        tags: ['SKATE', 'HELP'],
        timeAgo: '5小时前',
        likes: 256,
        comments: 45,
        shares: 12,
        color: '#00B4D8',
        type: 'gallery',
    },
    {
        id: 'p003',
        user: sampleUsers[2],
        title: '最近一次练习的原始片段。',
        content: '在私人公园滑了一些干净的线条。那个 kickflip nosegrind 感觉太完美了。文化高于一切。',
        images: [
            'https://lh3.googleusercontent.com/aida-public/AB6AXuAnbMM6N6WdPP1pDYsH_drf79HRBMe2DL72BSAZ-9NeGgifA8dOuibloar-SN8e6C66HVT42C_gju2ENC_dWyGmChCecvJOdur3QP-BjVtlZ5aUmwo6JeCnfCADNLrW0Yy0lRsQubVafeHo5-8MNAhP2bOgi650_BEWBttJbnLNOMd9YXwHqDJEeQjIHt7NMGVe11fOdE776CqKvPiV1s_diaReczaI09jaF4kjpS9ZKfQ6mO6zyAKJ3VX0fqt96W1-2ajBV8egQKFF'
        ],
        tags: ['SKATE', 'SHARE'],
        timeAgo: '12小时前',
        likes: 45600,
        comments: 1892,
        shares: 567,
        color: '#6B00D7',
        type: 'video',
    },
    {
        id: 'p004',
        user: sampleUsers[3],
        title: 'X GAMES 2026：资格赛下周开启。',
        content: '',
        images: [],
        tags: ['EVENT'],
        timeAgo: '昨天',
        likes: 23400,
        comments: 1203,
        shares: 890,
        color: '#E63946',
        type: 'event',
        eventData: {
            countdown: { days: 6, hours: 14 }
        }
    },
    {
        id: 'p005',
        user: sampleUsers[4],
        title: '重磅：奥运首秀嘻哈协议最终敲定。',
        content: '关于城市文化演示的官方评审标准已流出。重点在于原始风格而非单纯的技术严谨性...',
        images: [],
        tags: ['HIPHOP', 'EVENT'],
        timeAgo: '1小时前',
        likes: 2100,
        comments: 345,
        shares: 123,
        color: '#FFE600',
        type: 'article',
    },
    {
        id: 'p006',
        user: sampleUsers[5],
        title: '798艺术区的最新涂鸦装置。',
        content: '这是上周末完成的作品。用了我标志性的锯齿线条风格。希望能为这个社区带来一些色彩。',
        images: [
            'https://lh3.googleusercontent.com/aida-public/AB6AXuDYJv8sdejKOie5NqbOL6fecA3U9XK8zekEa5T1vaCLtA6SVk_H_u2NSoMZLuDKrNKRNzk62MzJEDnuYZpeWS2DO8ZZQkQCgo8jAcm45IxnoJ9vqDwgY-xVOiiNP9qRq3V99EvF6G-UnFq6QHTu2OtWArqKbkyXUtqBwwFwKoFM4krKcYBMYX8M-deMJxONGjb6AaVQNn9aM7kHBtfO3kRblQvmAOaJLB9x2xj-6RHOchgkveQCtQHRCPRjyPctlgjcyugc7ROG1bsi'
        ],
        tags: ['GRAFFITI', 'ART'],
        timeAgo: '3小时前',
        likes: 1820,
        comments: 89,
        shares: 45,
        color: '#FF6B6B',
        type: 'image',
    },
];

const hotTopics = [
    {
        tag: '#2026嘻哈大赏',
        title: '终极文化偶像投票正式开启。',
        posts: 15420,
        trending: true,
    },
    {
        tag: '#奥运滑板项目',
        title: '街头风格 vs. 专业裁判评选标准。',
        posts: 8923,
        trending: true,
    },
    {
        tag: '#街头艺术家联盟',
        title: '新生代涂鸦创作者扶持计划启动。',
        posts: 3421,
        trending: false,
    },
];

const followRecommendations = [
    {
        user: {
            id: 'rec001',
            name: 'KENDRICK_LAMAR',
            handle: '@kendricklamar',
            avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBD1CAtMqzD6CUtihpSHxSS9zFDOPb-iyP7XUvE-pR-FU2mnNrq-zkzfjx0yOPdn0oZIpuBYNFYgre12wIRqLbU3PZmwrxR143A83SPNl9z6CDAoarpJxmJRdA282sTzHkX64FSgTBkkV9bi3CtnaIVsva2vWzXiboB1Zu62e4loB4Gxw2btfe0fo749u-0HlKKXmreFTqHkUO0ObP5y8VB-G-cRflLIYGuiO5GEluGCR5yYgdVX8pnnMsKoOW_LJzwuf44Ht6IWFKg',
            badge: 'PGLANG / 康普顿',
        },
        mutualFriends: 124,
    },
    {
        user: {
            id: 'rec002',
            name: 'TONY_HAWK_官方',
            handle: '@tonyhawk',
            avatar: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBAM5MzGJECVsDFm4wC5a-eA1KR0YQ0C4dWcVS5p0lYjMeFxklJcXDzH2choCcY58h4Z0n_b9iY-PLUvcosZvAzEMte30xDt28N5C3k9qm17cW4xl3sPGntf-iVbI9or0k-kXUilahK2h0qcS4nVwU_aopZro4dd-pTOmstWUM-QJrspuv0H_jD9lZLfHWT3B929Vj6hj4iIdldQnuNIwk5Nv65aTpPyT5xw6NFgI-R2_pw-V5geNfGFLjTux1rtshpqa7Z1SJxh3te',
            badge: '传奇 / 鸟人',
        },
        mutualFriends: 89,
    },
];

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * 防抖函数
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * 格式化数字 (K, M)
 */
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

/**
 * 获取用户颜色
 */
function getUserColor(user) {
    const colors = ['#FFE600', '#00B4D8', '#6B00D7', '#E63946', '#FF6B6B', '#2ECC71'];
    const hash = user.id.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
    return colors[hash % colors.length];
}

/**
 * 生成唯一ID
 */
function generateId() {
    return 'id_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

// ============================================================================
// POST RENDERING
// ============================================================================

/**
 * 渲染单个帖子
 */
function renderPost(post, prepend = false) {
    const postContainer = document.getElementById('post-container');
    if (!postContainer) return null;

    const article = document.createElement('article');
    article.className = `post-card bg-surface-container-low border-l-4 transition-all duration-300`;
    article.setAttribute('data-post-id', post.id);
    article.setAttribute('data-tags', post.tags.join(','));
    article.style.borderLeftColor = post.color;

    let mediaContent = '';
    
    if (post.type === 'image' && post.images.length > 0) {
        mediaContent = `
            <div class="aspect-video w-full overflow-hidden bg-black mb-4 cursor-pointer" onclick="Community.openLightbox('${post.images[0]}')">
                <img class="w-full h-full object-cover grayscale hover:grayscale-0 transition-all duration-500" src="${post.images[0]}" alt="${post.title}"/>
            </div>
        `;
    } else if (post.type === 'gallery' && post.images.length > 0) {
        mediaContent = `
            <div class="grid grid-cols-2 gap-2 mb-4">
                ${post.images.map(img => `
                    <img class="w-full h-48 object-cover grayscale hover:grayscale-0 transition-all cursor-pointer" onclick="Community.openLightbox(this.src)" src="${img}" alt="Gallery image"/>
                `).join('')}
            </div>
        `;
    } else if (post.type === 'video') {
        mediaContent = `
            <div class="aspect-video relative overflow-hidden bg-black mb-4 group cursor-pointer">
                <img class="w-full h-full object-cover" src="${post.images[0]}" alt="${post.title}"/>
                <div class="absolute inset-0 flex items-center justify-center">
                    <div class="w-16 h-16 bg-primary-fixed flex items-center justify-center group-hover:scale-110 transition-transform">
                        <span class="material-symbols-outlined text-black text-4xl">play_arrow</span>
                    </div>
                </div>
            </div>
        `;
    } else if (post.type === 'event' && post.eventData) {
        const { days, hours } = post.eventData.countdown;
        mediaContent = `
            <div class="bg-[#E63946] p-6 mb-4 flex justify-between items-center">
                <div>
                    <p class="font-headline font-black text-white text-xl uppercase">赛事倒计时</p>
                    <div class="flex gap-4 mt-2">
                        <div class="text-center"><p class="text-2xl font-black">${String(days).padStart(2, '0')}</p><p class="text-[10px] font-bold">天</p></div>
                        <div class="text-center"><p class="text-2xl font-black">${String(hours).padStart(2, '0')}</p><p class="text-[10px] font-bold">小时</p></div>
                    </div>
                </div>
                <button class="bg-white text-[#E63946] px-6 py-2 font-headline font-black uppercase text-sm">提醒我</button>
            </div>
        `;
    }

    const expandButton = post.content.length > 100 ? `
        <button class="text-primary-fixed text-[10px] font-black uppercase mb-4 flex items-center gap-1" onclick="Community.toggleExpand(this)">
            展开全文 <span class="material-symbols-outlined text-xs">arrow_drop_down</span>
        </button>
    ` : '';

    const contentPreview = post.content.length > 100 
        ? `<p class="content-text text-on-surface-variant text-sm leading-relaxed mb-4 line-clamp-2">${post.content}</p>`
        : `<p class="content-text text-on-surface-variant text-sm leading-relaxed mb-4">${post.content}</p>`;

    article.innerHTML = `
        <div class="p-6">
            <div class="flex justify-between items-start mb-4">
                <div class="flex gap-3">
                    <img alt="${post.user.name}" class="w-10 h-10 bg-black" src="${post.user.avatar}"/>
                    <div>
                        <h4 class="font-headline font-bold text-sm uppercase" style="color: ${post.color}">${post.user.name}</h4>
                        <p class="text-[10px] text-outline uppercase font-label">${post.timeAgo} • ${post.user.location}</p>
                    </div>
                </div>
                <div class="relative">
                    <button class="material-symbols-outlined text-outline cursor-pointer hover:text-primary-fixed" onclick="Community.toggleMenu(this)">more_horiz</button>
                    <div class="dropdown-menu absolute right-0 top-8 bg-surface-container-high w-40 z-10 border border-outline-variant shadow-xl">
                        <button class="w-full text-left px-4 py-2 text-xs hover:bg-primary-fixed hover:text-black font-bold uppercase">收藏帖子</button>
                        <button class="w-full text-left px-4 py-2 text-xs hover:bg-primary-fixed hover:text-black font-bold uppercase">举报</button>
                        <button class="w-full text-left px-4 py-2 text-xs hover:bg-primary-fixed hover:text-black font-bold uppercase">分享</button>
                    </div>
                </div>
            </div>
            <h3 class="text-2xl font-headline font-black leading-tight mb-2 tracking-tighter uppercase">${post.title}</h3>
            ${contentPreview}
            ${expandButton}
            ${mediaContent}
            <div class="flex justify-between items-center pt-4 border-t border-outline-variant">
                <div class="flex gap-6">
                    <button class="flex items-center gap-2 group" onclick="Community.toggleLike(this, '${post.id}')">
                        <span class="material-symbols-outlined" style="color: ${post.color}">thumb_up</span>
                        <span class="count font-label text-xs font-bold">${formatNumber(post.likes)}</span>
                    </button>
                    <button class="flex items-center gap-2">
                        <span class="material-symbols-outlined">chat_bubble</span>
                        <span class="font-label text-xs font-bold">${formatNumber(post.comments)}</span>
                    </button>
                    <button class="flex items-center gap-2">
                        <span class="material-symbols-outlined">share</span>
                        <span class="font-label text-xs font-bold">${formatNumber(post.shares)}</span>
                    </button>
                </div>
                <div class="flex gap-2">
                    ${post.tags.slice(0, 2).map(tag => `
                        <span class="px-2 py-0.5 text-[10px] font-bold uppercase" style="background-color: ${post.color}20; color: ${post.color}">#${tag}</span>
                    `).join('')}
                </div>
            </div>
        </div>
    `;

    if (prepend) {
        postContainer.insertBefore(article, postContainer.firstChild);
    } else {
        postContainer.appendChild(article);
    }

    return article;
}

/**
 * 渲染加载动画骨架
 */
function renderLoadingSkeleton() {
    const container = document.getElementById('post-container');
    if (!container) return;

    const skeleton = document.createElement('div');
    skeleton.className = 'shimmer h-64 w-full border-l-4 border-outline-variant';
    skeleton.id = 'loading-skeleton';
    container.appendChild(skeleton);
}

/**
 * 移除加载动画骨架
 */
function removeLoadingSkeleton() {
    const skeleton = document.getElementById('loading-skeleton');
    if (skeleton) skeleton.remove();
}

// ============================================================================
// POST COMPOSER
// ============================================================================

/**
 * 渲染发布框
 */
function renderPostComposer() {
    const composerContainer = document.getElementById('post-composer');
    if (!composerContainer) return;

    const currentUser = sampleUsers.find(u => u.id === 'current_user');
    
    composerContainer.innerHTML = `
        <div class="bg-surface-container-low p-6 border-l-4 border-[#FFE600]">
            <div class="flex gap-4">
                <img alt="Me" class="w-12 h-12 bg-black" src="${currentUser.avatar}"/>
                <div class="flex-1">
                    <input 
                        type="text" 
                        class="w-full bg-transparent border-0 text-white font-headline font-black text-lg uppercase p-2 placeholder:text-outline/50 focus:outline-none"
                        placeholder="有什么新鲜事？"
                        id="composer-input"
                        onclick="Community.openComposerModal()"
                        readonly
                    />
                    <div class="flex gap-4 mt-4">
                        <button class="flex items-center gap-2 text-primary-fixed hover:bg-primary-fixed/10 px-3 py-2 transition-colors" onclick="Community.openComposerModal('image')">
                            <span class="material-symbols-outlined text-sm">image</span>
                            <span class="text-xs font-bold uppercase">图片</span>
                        </button>
                        <button class="flex items-center gap-2 text-primary-fixed hover:bg-primary-fixed/10 px-3 py-2 transition-colors" onclick="Community.openComposerModal('video')">
                            <span class="material-symbols-outlined text-sm">videocam</span>
                            <span class="text-xs font-bold uppercase">视频</span>
                        </button>
                        <button class="flex items-center gap-2 text-primary-fixed hover:bg-primary-fixed/10 px-3 py-2 transition-colors" onclick="Community.openComposerModal('location')">
                            <span class="material-symbols-outlined text-sm">location_on</span>
                            <span class="text-xs font-bold uppercase">位置</span>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// ============================================================================
// SIDEBAR RENDERING
// ============================================================================

/**
 * 渲染热门话题侧边栏
 */
function renderHotTopicsSidebar() {
    const hotTopicsSection = document.querySelector('section:has(.material-symbols-outlined.text-primary-fixed)');
    if (!hotTopicsSection) return;

    // 检查是否已存在热门话题
    if (hotTopicsSection.innerHTML.includes('hot-topic-item')) return;

    const topicsHTML = hotTopics.map(topic => `
        <a class="group border-l-2 border-outline-variant hover:border-primary-fixed pl-4 transition-all hot-topic-item" href="#">
            <p class="text-outline text-[10px] font-bold uppercase tracking-widest">${topic.tag}</p>
            <p class="font-headline font-bold text-sm text-white group-hover:text-primary-fixed transition-colors">${topic.title}</p>
            <p class="text-[10px] text-outline mt-1">${formatNumber(topic.posts)} 帖子</p>
        </a>
    `).join('');

    hotTopicsSection.innerHTML += topicsHTML;
}

/**
 * 渲染推荐关注侧边栏
 */
function renderFollowRecommendations() {
    const followSection = document.querySelector('section:has(.material-symbols-outlined.text-primary-fixed)');
    if (!followSection) return;

    // 检查是否已存在推荐
    if (followSection.innerHTML.includes('follow-rec-item')) return;

    const recommendationsHTML = followRecommendations.map(rec => `
        <div class="flex items-center justify-between follow-rec-item">
            <div class="flex items-center gap-3">
                <img alt="${rec.user.name}" class="w-10 h-10 bg-black" src="${rec.user.avatar}"/>
                <div>
                    <p class="text-sm font-bold">${rec.user.name}</p>
                    <p class="text-[10px] text-outline">${rec.user.badge}</p>
                </div>
            </div>
            <button class="border border-primary-fixed text-primary-fixed px-3 py-1 text-[10px] font-black uppercase hover:bg-primary-fixed hover:text-black transition-colors" onclick="Community.followUser('${rec.user.id}', this)">关注</button>
        </div>
    `).join('');

    followSection.innerHTML += recommendationsHTML;
}

// ============================================================================
// FILTER & SEARCH
// ============================================================================

/**
 * 过滤帖子
 */
function filterPostsByTag(tag) {
    const posts = document.querySelectorAll('.post-card');
    
    posts.forEach(post => {
        const tags = post.getAttribute('data-tags');
        const shouldShow = tag === '' || (tags && tags.includes(tag.toUpperCase()));
        
        if (shouldShow) {
            post.style.opacity = '1';
            post.style.transform = 'scale(1)';
            post.style.pointerEvents = 'auto';
        } else {
            post.style.opacity = '0.15';
            post.style.transform = 'scale(0.95)';
            post.style.pointerEvents = 'none';
        }
    });
}

/**
 * 搜索帖子
 */
function searchPosts(query) {
    const posts = document.querySelectorAll('.post-card');
    const lowerQuery = query.toLowerCase();
    
    posts.forEach(post => {
        const title = post.querySelector('h3')?.textContent.toLowerCase() || '';
        const content = post.querySelector('.content-text')?.textContent.toLowerCase() || '';
        const shouldShow = title.includes(lowerQuery) || content.includes(lowerQuery);
        
        post.style.display = shouldShow ? 'block' : 'none';
    });
}

// ============================================================================
// INTERACTIVE FEATURES
// ============================================================================

/**
 * 切换点赞状态
 */
async function toggleLike(button, postId) {
    const savedUser = localStorage.getItem('cultureflow_user');
    if (!savedUser) {
        showToast('请先登录');
        return;
    }

    const userData = JSON.parse(savedUser);
    const icon = button.querySelector('.material-symbols-outlined');
    const countSpan = button.querySelector('.count');
    let count = parseInt(countSpan.textContent.replace(/[K,M]/g, '')) * (countSpan.textContent.includes('K') ? 1000 : countSpan.textContent.includes('M') ? 1000000 : 1);

    const isLiked = icon.style.fontVariationSettings && icon.style.fontVariationSettings.includes("'FILL' 1");

    if (isLiked) {
        icon.style.fontVariationSettings = "'FILL' 0";
        count--;
        icon.style.transform = 'scale(1)';
    } else {
        icon.style.fontVariationSettings = "'FILL' 1";
        count++;
        icon.style.transform = 'scale(1.3)';
        setTimeout(() => icon.style.transform = 'scale(1)', 200);

        // 发送点赞到后端 API
        try {
            await fetch(`${API_BASE}/api/behaviors`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: userData.user_id,
                    action_type: 'like',
                    target_id: postId,
                    target_type: 'post'
                })
            });
        } catch (e) {
            console.error('点赞失败:', e);
        }
    }

    countSpan.textContent = formatNumber(count);
}

/**
 * 切换展开/收起
 */
function toggleExpand(button) {
    const text = button.previousElementSibling;
    const isExpanded = text.classList.contains('line-clamp-2');
    
    if (isExpanded) {
        text.classList.remove('line-clamp-2');
        button.innerHTML = '收起内容 <span class="material-symbols-outlined text-xs">arrow_drop_up</span>';
    } else {
        text.classList.add('line-clamp-2');
        button.innerHTML = '展开全文 <span class="material-symbols-outlined text-xs">arrow_drop_down</span>';
    }
}

/**
 * 切换菜单
 */
function toggleMenu(button) {
    const menu = button.nextElementSibling;
    const allMenus = document.querySelectorAll('.dropdown-menu');
    
    allMenus.forEach(m => { 
        if (m !== menu) m.classList.remove('active'); 
    });
    
    menu.classList.toggle('active');
    
    const closeMenu = (e) => {
        if (!button.contains(e.target) && !menu.contains(e.target)) {
            menu.classList.remove('active');
            document.removeEventListener('click', closeMenu);
        }
    };
    
    setTimeout(() => document.addEventListener('click', closeMenu), 0);
}

/**
 * 打开灯箱
 */
function openLightbox(src) {
    const lightbox = document.getElementById('lightbox');
    const img = document.getElementById('lightbox-img');
    
    if (!lightbox || !img) return;
    
    img.src = src;
    lightbox.classList.remove('hidden');
    lightbox.classList.add('flex');
    document.body.style.overflow = 'hidden';
}

/**
 * 关闭灯箱
 */
function closeLightbox() {
    const lightbox = document.getElementById('lightbox');
    if (!lightbox) return;
    
    lightbox.classList.add('hidden');
    lightbox.classList.remove('flex');
    document.body.style.overflow = '';
}

/**
 * 关注用户
 */
function followUser(userId, button) {
    const isFollowing = button.textContent.trim() === '已关注';
    
    if (isFollowing) {
        button.textContent = '关注';
        button.classList.remove('bg-primary-fixed', 'text-black');
        button.classList.add('border', 'border-primary-fixed', 'text-primary-fixed');
    } else {
        button.textContent = '已关注';
        button.classList.add('bg-primary-fixed', 'text-black');
        button.classList.remove('border', 'border-primary-fixed', 'text-primary-fixed');
    }
    
    // 发送关注请求到后端（模拟）
    console.log(`User ${userId} ${isFollowing ? 'unfollowed' : 'followed'}`);
}

// ============================================================================
// INFINITE SCROLL
// ============================================================================

/**
 * 设置无限滚动
 */
function setupInfiniteScroll() {
    const trigger = document.getElementById('infinite-scroll-trigger');
    if (!trigger) return;

    const observer = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting) {
            loadMorePosts();
        }
    }, { threshold: 0.1 });

    observer.observe(trigger);
}

/**
 * 加载更多帖子
 */
function loadMorePosts() {
    renderLoadingSkeleton();
    
    // 模拟API请求延迟
    setTimeout(() => {
        removeLoadingSkeleton();
        
        // 随机添加1-3个新帖子
        const numNewPosts = Math.floor(Math.random() * 3) + 1;
        for (let i = 0; i < numNewPosts; i++) {
            const randomPost = samplePosts[Math.floor(Math.random() * samplePosts.length)];
            renderPost({ ...randomPost, id: generateId() });
        }
    }, 800);
}

// ============================================================================
// PUBLISH MODAL
// ============================================================================

/**
 * 打开发布模态框
 */
function openPublishModal() {
    const modal = document.getElementById('publish-modal');
    if (!modal) return;
    
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    document.body.style.overflow = 'hidden';
}

/**
 * 关闭发布模态框
 */
function closePublishModal() {
    const modal = document.getElementById('publish-modal');
    if (!modal) return;
    
    modal.classList.add('hidden');
    modal.classList.remove('flex');
    document.body.style.overflow = '';
    
    // 重置表单
    const form = document.getElementById('publish-form');
    if (form) form.reset();
}

/**
 * 处理发布
 */
function handlePublish(event) {
    event.preventDefault();
    
    const title = document.getElementById('post-title')?.value;
    const body = document.getElementById('post-body')?.value;
    const tagInput = document.querySelector('input[name="tag"]:checked');
    
    if (!title || !body) {
        alert('请填写标题和内容');
        return;
    }
    
    const currentUser = sampleUsers.find(u => u.id === 'current_user');
    const tag = tagInput?.value || 'DISCUSSION';
    
    const newPost = {
        id: generateId(),
        user: currentUser,
        title: title,
        content: body,
        images: [],
        tags: [tag],
        timeAgo: '刚刚',
        likes: 0,
        comments: 0,
        shares: 0,
        color: getUserColor(currentUser),
        type: 'article',
    };
    
    renderPost(newPost, true);
    closePublishModal();
    
    // 显示成功提示
    showToast('发布成功！');
}

/**
 * 显示提示
 */
function showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'fixed top-24 left-1/2 transform -translate-x-1/2 bg-primary-fixed text-black px-6 py-3 font-headline font-bold uppercase text-sm z-[500] shadow-2xl';
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transition = 'opacity 0.3s';
        setTimeout(() => toast.remove(), 300);
    }, 2000);
}

// ============================================================================
// AUTH MODAL
// ============================================================================

/**
 * 打开认证模态框
 */
function openAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (!modal) return;
    
    modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

/**
 * 关闭认证模态框
 */
function closeAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (!modal) return;
    
    modal.classList.add('hidden');
    document.body.style.overflow = '';
}

/**
 * 切换认证标签
 */
function toggleAuthTab(tab) {
    const loginForm = document.getElementById('form-login');
    const registerForm = document.getElementById('form-register');
    const loginTab = document.getElementById('tab-login');
    const registerTab = document.getElementById('tab-register');

    if (tab === 'login') {
        loginForm?.classList.remove('hidden');
        registerForm?.classList.add('hidden');
        loginTab?.classList.add('text-primary-fixed', 'border-primary-fixed');
        loginTab?.classList.remove('opacity-40');
        registerTab?.classList.add('opacity-40');
        registerTab?.classList.remove('text-primary-fixed', 'border-primary-fixed');
    } else {
        loginForm?.classList.add('hidden');
        registerForm?.classList.remove('hidden');
        registerTab?.classList.add('text-primary-fixed', 'border-primary-fixed');
        registerTab?.classList.remove('opacity-40');
        loginTab?.classList.add('opacity-40');
        loginTab?.classList.remove('text-primary-fixed', 'border-primary-fixed');
    }
}

/**
 * 处理登录（委托给 AuthService）
 */
async function handleLogin() {
    const email = document.getElementById('login-email')?.value;
    const password = document.getElementById('login-password')?.value;

    if (!email || !password) {
        showToast('请输入邮箱和密码', 'warning');
        return;
    }

    await AuthService.login(email, password);
}

/**
 * 处理注册（委托给 AuthService）
 */
async function handleRegister() {
    const nickname = document.getElementById('register-nickname')?.value;
    const email = document.getElementById('register-email')?.value;
    const password = document.getElementById('register-password')?.value;
    const confirm = document.getElementById('register-confirm')?.value;

    if (!nickname || !email || !password || !confirm) {
        showToast('请填写所有字段', 'warning');
        return;
    }

    if (password !== confirm) {
        showToast('两次密码输入不一致', 'warning');
        return;
    }

    await AuthService.register(email, password, nickname);
}

// ============================================================================
// COMPOSER MODAL
// ============================================================================

/**
 * 打开发布器模态框
 */
function openComposerModal(type = 'text') {
    openPublishModal();
    
    if (type === 'image') {
        const bodyInput = document.getElementById('post-body');
        if (bodyInput) bodyInput.placeholder = '分享你的图片故事...';
    }
}

// ============================================================================
// INITIALIZATION
// ============================================================================

/**
 * 初始化社区页面
 */
function initCommunityPage() {
    console.log('Initializing Community Page...');
    
    // 修复帖子容器ID
    const postsSection = document.getElementById('posts-list');
    if (postsSection && !document.getElementById('post-container')) {
        postsSection.id = 'post-container';
    }
    
    // 渲染发布框
    renderPostComposer();
    
    // 渲染侧边栏
    renderHotTopicsSidebar();
    renderFollowRecommendations();
    
    // 渲染示例帖子
    samplePosts.forEach(post => renderPost(post));
    
    // 设置无限滚动
    setupInfiniteScroll();
    
    // 移除加载指示器
    const loader = document.querySelector('.loading-indicator');
    if (loader) loader.remove();
    
    console.log('Community Page Initialized');
}

// ============================================================================
// EXPORT PUBLIC API
// ============================================================================
window.Community = {
    // Post operations
    renderPost,
    filterPostsByTag,
    searchPosts,
    
    // Interactive features
    toggleLike,
    toggleExpand,
    toggleMenu,
    openLightbox,
    closeLightbox,
    followUser,
    
    // Modal operations
    openPublishModal,
    closePublishModal,
    handlePublish,
    openAuthModal,
    closeAuthModal,
    toggleAuthTab,
    openComposerModal,
    
    // Utilities
    showToast,
    formatNumber,
    
    // Initialization
    init: initCommunityPage,
};

// ============================================================================
// AUTO INITIALIZE ON DOM READY
// ============================================================================
document.addEventListener('DOMContentLoaded', () => {
    // 延迟初始化以确保DOM完全加载
    setTimeout(initCommunityPage, 100);
});
