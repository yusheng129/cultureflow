/**
 * CultureFlow Utils Module
 * 通用工具函数和组件
 */

// ============================================================================
// API BASE URL
// ============================================================================
const API_BASE = 'http://localhost:5000';

// ============================================================================
// STORAGE UTILITIES
// ============================================================================
const Storage = {
    TOKEN_KEY: 'cultureflow_token',
    USER_KEY: 'cultureflow_user',
    
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.error('Storage set error:', e);
        }
    },
    
    get(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (e) {
            console.error('Storage get error:', e);
            return defaultValue;
        }
    },
    
    remove(key) {
        localStorage.removeItem(key);
    },
    
    clear() {
        localStorage.removeItem(this.TOKEN_KEY);
        localStorage.removeItem(this.USER_KEY);
    }
};

// ============================================================================
// API REQUEST UTILITIES
// ============================================================================
const API = {
    /**
     * 通用请求封装
     */
    async request(endpoint, options = {}) {
        const url = `${API_BASE}${endpoint}`;
        const token = Storage.get(Storage.TOKEN_KEY);
        
        const defaultHeaders = {
            'Content-Type': 'application/json',
        };
        
        if (token) {
            defaultHeaders['Authorization'] = `Bearer ${token}`;
        }
        
        const config = {
            ...options,
            headers: {
                ...defaultHeaders,
                ...options.headers,
            },
        };
        
        try {
            const response = await fetch(url, config);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || '请求失败');
            }
            
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },
    
    /**
     * GET 请求
     */
    get(endpoint, params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const url = queryString ? `${endpoint}?${queryString}` : endpoint;
        return this.request(url, { method: 'GET' });
    },
    
    /**
     * POST 请求
     */
    post(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data),
        });
    },
    
    /**
     * PUT 请求
     */
    put(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    },
    
    /**
     * DELETE 请求
     */
    delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    },
    
    // 简化的 API 方法
    async getCities() {
        return this.get('/api/cities');
    },
    
    async getCity(cityId) {
        return this.get(`/api/cities/${cityId}`);
    },
    
    async searchCities(params) {
        return this.get('/api/cities/search', params);
    },
    
    async getStats() {
        return this.get('/api/stats');
    },
    
    async getFavorites(userId) {
        return this.get('/api/favorites', { user_id: userId });
    },
    
    async addFavorite(userId, cityId) {
        return this.post('/api/favorites', { user_id: userId, city_id: cityId });
    },
    
    async removeFavorite(userId, cityId) {
        return this.delete(`/api/favorites?user_id=${userId}&city_id=${cityId}`);
    },
    
    async recordBehavior(userId, actionType, targetId, targetType) {
        return this.post('/api/behaviors', {
            user_id: userId,
            action_type: actionType,
            target_id: targetId,
            target_type: targetType
        });
    },
    
    async getBehaviors(userId) {
        return this.get('/api/behaviors', { user_id: userId });
    },
    
    async getUserProfile(userId) {
        return this.get('/api/user/profile', { user_id: userId });
    }
};

// ============================================================================
// TOAST NOTIFICATION
// ============================================================================
const Toast = {
    container: null,
    
    init() {
        if (!this.container) {
            this.container = document.createElement('div');
            this.container.id = 'toast-container';
            this.container.className = 'fixed top-24 left-1/2 transform -translate-x-1/2 z-[500] flex flex-col gap-2';
            document.body.appendChild(this.container);
        }
    },
    
    show(message, type = 'info', duration = 3000) {
        this.init();
        
        const colors = {
            success: 'bg-green-600',
            error: 'bg-red-600',
            warning: 'bg-yellow-600',
            info: 'bg-blue-600'
        };
        
        const icons = {
            success: 'check_circle',
            error: 'error',
            warning: 'warning',
            info: 'info'
        };
        
        const toast = document.createElement('div');
        toast.className = `${colors[type]} text-white px-6 py-3 rounded-none flex items-center gap-3 shadow-2xl transform transition-all duration-300 translate-y-[-20px] opacity-0`;
        
        toast.innerHTML = `
            <span class="material-symbols-outlined text-lg">${icons[type]}</span>
            <span class="font-headline font-bold text-sm uppercase">${message}</span>
        `;
        
        this.container.appendChild(toast);
        
        // 动画显示
        requestAnimationFrame(() => {
            toast.classList.remove('translate-y-[-20px]', 'opacity-0');
        });
        
        // 自动移除
        setTimeout(() => {
            toast.classList.add('opacity-0', 'translate-y-[-20px]');
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },
    
    success(message) {
        this.show(message, 'success');
    },
    
    error(message) {
        this.show(message, 'error', 4000);
    },
    
    warning(message) {
        this.show(message, 'warning');
    },
    
    info(message) {
        this.show(message, 'info');
    }
};

// ============================================================================
// LOADING OVERLAY
// ============================================================================
const Loading = {
    overlay: null,
    
    show(message = '加载中...') {
        if (!this.overlay) {
            this.overlay = document.createElement('div');
            this.overlay.id = 'loading-overlay';
            this.overlay.className = 'fixed inset-0 bg-black/80 z-[600] flex flex-col items-center justify-center gap-4 opacity-0 transition-opacity duration-300';
            
            this.overlay.innerHTML = `
                <div class="w-16 h-16 border-4 border-primary border-t-transparent animate-spin"></div>
                <p class="text-primary font-headline font-bold uppercase text-sm tracking-widest">${message}</p>
            `;
            
            document.body.appendChild(this.overlay);
        }
        
        this.overlay.querySelector('p').textContent = message;
        this.overlay.classList.remove('opacity-0');
        this.overlay.style.pointerEvents = 'auto';
    },
    
    hide() {
        if (this.overlay) {
            this.overlay.classList.add('opacity-0');
            this.overlay.style.pointerEvents = 'none';
        }
    },
    
    update(message) {
        if (this.overlay) {
            this.overlay.querySelector('p').textContent = message;
        }
    }
};

// ============================================================================
// MODAL UTILITIES
// ============================================================================
const Modal = {
    show(id) {
        const modal = document.getElementById(id);
        if (modal) {
            modal.classList.remove('hidden');
            modal.classList.add('flex');
            document.body.style.overflow = 'hidden';
        }
    },
    
    hide(id) {
        const modal = document.getElementById(id);
        if (modal) {
            modal.classList.add('hidden');
            modal.classList.remove('flex');
            document.body.style.overflow = '';
        }
    },
    
    toggle(id) {
        const modal = document.getElementById(id);
        if (modal) {
            if (modal.classList.contains('hidden')) {
                this.show(id);
            } else {
                this.hide(id);
            }
        }
    },
    
    closeOnBackdrop(id) {
        const modal = document.getElementById(id);
        if (modal) {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    this.hide(id);
                }
            });
        }
    }
};

// ============================================================================
// CONFIRM DIALOG
// ============================================================================
const Confirm = {
    show(options = {}) {
        const { title = '确认', message = '确定要执行此操作吗？', onConfirm = () => {}, onCancel = () => {} } = options;
        
        const overlay = document.createElement('div');
        overlay.className = 'fixed inset-0 bg-black/80 z-[700] flex items-center justify-center p-6';
        overlay.id = 'confirm-dialog';
        
        overlay.innerHTML = `
            <div class="bg-surface border-4 border-outline max-w-md w-full p-8 relative">
                <button class="absolute top-4 right-4 text-white/40 hover:text-white text-2xl" onclick="Confirm.cancel()">×</button>
                <h3 class="font-headline font-black text-2xl uppercase text-white mb-4">${title}</h3>
                <p class="text-white/70 font-body mb-8">${message}</p>
                <div class="flex gap-4 justify-end">
                    <button class="px-6 py-3 bg-surface border border-outline text-white font-headline font-bold uppercase text-sm hover:bg-outline transition-colors" onclick="Confirm.cancel()">取消</button>
                    <button class="px-6 py-3 bg-primary text-black font-headline font-bold uppercase text-sm hover:bg-white transition-colors" onclick="Confirm.accept()">确定</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(overlay);
        document.body.style.overflow = 'hidden';
        
        // 存储回调
        this._onConfirm = onConfirm;
        this._onCancel = onCancel;
        
        // 点击背景关闭
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                this.cancel();
            }
        });
    },
    
    accept() {
        if (this._onConfirm) {
            this._onConfirm();
        }
        this.close();
    },
    
    cancel() {
        if (this._onCancel) {
            this._onCancel();
        }
        this.close();
    },
    
    close() {
        const overlay = document.getElementById('confirm-dialog');
        if (overlay) {
            overlay.remove();
            document.body.style.overflow = '';
        }
    }
};

// ============================================================================
// NUMBER FORMAT UTILITIES
// ============================================================================
const Format = {
    /**
     * 格式化数字 (K, M, B)
     */
    number(num) {
        if (num >= 1000000000) {
            return (num / 1000000000).toFixed(1) + 'B';
        }
        if (num >= 1000000) {
            return (num / 1000000).toFixed(1) + 'M';
        }
        if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num.toString();
    },
    
    /**
     * 格式化日期
     */
    date(dateString, format = 'short') {
        const date = new Date(dateString);
        
        if (format === 'short') {
            const now = new Date();
            const diff = now - date;
            
            const seconds = Math.floor(diff / 1000);
            const minutes = Math.floor(seconds / 60);
            const hours = Math.floor(minutes / 60);
            const days = Math.floor(hours / 24);
            
            if (seconds < 60) return '刚刚';
            if (minutes < 60) return `${minutes}分钟前`;
            if (hours < 24) return `${hours}小时前`;
            if (days < 7) return `${days}天前`;
        }
        
        return date.toLocaleDateString('zh-CN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    },
    
    /**
     * 相对时间
     */
    timeAgo(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        
        const seconds = Math.floor(diff / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);
        const weeks = Math.floor(days / 7);
        const months = Math.floor(days / 30);
        
        if (seconds < 60) return '刚刚';
        if (minutes < 60) return `${minutes}分钟前`;
        if (hours < 24) return `${hours}小时前`;
        if (days < 7) return `${days}天前`;
        if (weeks < 4) return `${weeks}周前`;
        if (months < 12) return `${months}个月前`;
        
        return date.toLocaleDateString('zh-CN');
    }
};

// ============================================================================
// DEBOUNCE & THROTTLE
// ============================================================================
function debounce(func, wait = 300) {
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

function throttle(func, limit = 300) {
    let inThrottle;
    return function executedFunction(...args) {
        if (!inThrottle) {
            func(...args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// ============================================================================
// COPY TO CLIPBOARD
// ============================================================================
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        Toast.success('已复制到剪贴板');
        return true;
    } catch (err) {
        Toast.error('复制失败');
        return false;
    }
}

// ============================================================================
// NETWORK STATUS
// ============================================================================
const Network = {
    isOnline: true,
    
    init() {
        this.isOnline = navigator.onLine;
        
        window.addEventListener('online', () => {
            this.isOnline = true;
            Toast.success('网络已连接');
        });
        
        window.addEventListener('offline', () => {
            this.isOnline = false;
            Toast.warning('网络已断开');
        });
    },
    
    check() {
        return this.isOnline && navigator.onLine;
    }
};

// ============================================================================
// ERROR HANDLER
// ============================================================================
const ErrorHandler = {
    handle(error, fallbackMessage = '操作失败') {
        console.error('Error:', error);
        
        if (!navigator.onLine) {
            Toast.warning('网络已断开，请检查网络连接');
            return;
        }
        
        if (error.message.includes('401')) {
            Toast.error('请先登录');
            Storage.clear();
            setTimeout(() => {
                window.location.href = 'auth.html';
            }, 1500);
            return;
        }
        
        if (error.message.includes('404')) {
            Toast.error('资源不存在');
            return;
        }
        
        if (error.message.includes('500')) {
            Toast.error('服务器错误，请稍后重试');
            return;
        }
        
        Toast.error(fallbackMessage);
    },
    
    async wrapper(promise, options = {}) {
        const { loading = false, loadingMessage = '处理中...', successMessage = '', errorMessage = '操作失败' } = options;
        
        try {
            if (loading) {
                Loading.show(loadingMessage);
            }
            
            const result = await promise;
            
            if (loading) {
                Loading.hide();
            }
            
            if (successMessage) {
                Toast.success(successMessage);
            }
            
            return { success: true, data: result };
        } catch (error) {
            if (loading) {
                Loading.hide();
            }
            
            this.handle(error, errorMessage);
            return { success: false, error };
        }
    }
};

// ============================================================================
// EXPORT
// ============================================================================
window.CultureFlowUtils = {
    API_BASE,
    Storage,
    API,
    Toast,
    Loading,
    Modal,
    Confirm,
    Format,
    debounce,
    throttle,
    copyToClipboard,
    Network,
    ErrorHandler
};

// 初始化网络状态监听
document.addEventListener('DOMContentLoaded', () => {
    Network.init();
});
