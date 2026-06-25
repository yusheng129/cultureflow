/**
 * CultureFlow Auth Module
 * 全局认证状态管理和用户服务
 */

// ============================================================================
// AUTH SERVICE
// ============================================================================
const AuthService = {
    // Storage keys
    TOKEN_KEY: 'cultureflow_token',
    USER_KEY: 'cultureflow_user',
    
    // API Base URL
    API_BASE: 'http://localhost:5000',
    
    /**
     * 获取当前用户
     */
    getUser() {
        try {
            const user = localStorage.getItem(this.USER_KEY);
            return user ? JSON.parse(user) : null;
        } catch (e) {
            console.error('Get user error:', e);
            return null;
        }
    },
    
    /**
     * 获取 Token
     */
    getToken() {
        return localStorage.getItem(this.TOKEN_KEY);
    },
    
    /**
     * 检查是否已登录
     */
    isLoggedIn() {
        const token = this.getToken();
        const user = this.getUser();
        return !!(token && user);
    },
    
    /**
     * 保存用户登录信息
     */
    saveUser(userData, token) {
        localStorage.setItem(this.USER_KEY, JSON.stringify(userData));
        localStorage.setItem(this.TOKEN_KEY, token);
        
        // 触发事件通知其他组件
        window.dispatchEvent(new CustomEvent('authChanged', { detail: { user: userData, loggedIn: true } }));
    },
    
    /**
     * 清除登录信息
     */
    logout() {
        localStorage.removeItem(this.USER_KEY);
        localStorage.removeItem(this.TOKEN_KEY);
        
        // 触发事件通知其他组件
        window.dispatchEvent(new CustomEvent('authChanged', { detail: { user: null, loggedIn: false } }));
    },
    
    /**
     * 更新用户信息
     */
    updateUser(updates) {
        const currentUser = this.getUser();
        if (currentUser) {
            const updatedUser = { ...currentUser, ...updates };
            localStorage.setItem(this.USER_KEY, JSON.stringify(updatedUser));
            window.dispatchEvent(new CustomEvent('authChanged', { detail: { user: updatedUser, loggedIn: true } }));
            return updatedUser;
        }
        return null;
    },
    
    /**
     * 注册
     */
    async register(email, password, nickname) {
        try {
            Loading.show('注册中...');
            
            const response = await fetch(`${this.API_BASE}/api/user/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password, nickname })
            });
            
            const result = await response.json();
            
            Loading.hide();
            
            if (result.success) {
                // 注册成功后自动登录
                await this.login(email, password);
                return { success: true };
            } else {
                Toast.error(result.error || '注册失败');
                return { success: false, error: result.error };
            }
        } catch (error) {
            Loading.hide();
            console.error('Register error:', error);
            Toast.error('注册失败，请稍后重试');
            return { success: false, error: error.message };
        }
    },
    
    /**
     * 登录
     */
    async login(email, password) {
        try {
            Loading.show('登录中...');
            
            const response = await fetch(`${this.API_BASE}/api/user/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password })
            });
            
            const result = await response.json();
            
            Loading.hide();
            
            if (result.success) {
                this.saveUser({
                    user_id: result.data.user_id,
                    email: result.data.email,
                    nickname: result.data.nickname
                }, result.data.token);
                
                Toast.success('登录成功');
                return { success: true };
            } else {
                Toast.error(result.error || '登录失败');
                return { success: false, error: result.error };
            }
        } catch (error) {
            Loading.hide();
            console.error('Login error:', error);
            Toast.error('登录失败，请稍后重试');
            return { success: false, error: error.message };
        }
    },
    
    /**
     * 登出
     */
    async logoutWithAPI() {
        // 清除本地状态
        this.logout();
        Toast.success('已退出登录');
        
        // 跳转到首页
        window.location.href = 'index.html';
    },
    
    /**
     * 检查并刷新用户信息
     */
    async refreshProfile() {
        const user = this.getUser();
        if (!user || !user.user_id) return null;
        
        try {
            const response = await fetch(`${this.API_BASE}/api/user/profile?user_id=${user.user_id}`);
            const result = await response.json();
            
            if (result.success) {
                this.updateUser(result.data);
                return result.data;
            }
        } catch (error) {
            console.error('Refresh profile error:', error);
        }
        
        return null;
    },
    
    /**
     * 检查认证状态（用于页面加载时）
     */
    checkAuth() {
        return this.isLoggedIn();
    }
};

// ============================================================================
// AUTH UI HELPERS
// ============================================================================
const AuthUI = {
    /**
     * 初始化认证状态 UI
     */
    init() {
        this.updateHeaderAuth();
        
        // 监听登录状态变化
        window.addEventListener('authChanged', (e) => {
            this.updateHeaderAuth();
        });
    },
    
    /**
     * 更新头部登录状态
     */
    updateHeaderAuth() {
        const isLoggedIn = AuthService.isLoggedIn();
        const user = AuthService.getUser();
        
        // 更新头部图标区域
        const headerIcons = document.querySelector('header .flex.items-center.gap-4');
        if (headerIcons) {
            if (isLoggedIn) {
                headerIcons.innerHTML = `
                    <span class="material-symbols-outlined text-primary cursor-pointer" onclick="AuthUI.showSearch()">search</span>
                    <a href="profile.html" class="flex items-center gap-2 text-primary hover:text-white transition-colors">
                        <span class="material-symbols-outlined">account_circle</span>
                        <span class="font-headline font-bold text-sm hidden md:inline">${user?.nickname || '用户'}</span>
                    </a>
                `;
            } else {
                headerIcons.innerHTML = `
                    <span class="material-symbols-outlined text-primary cursor-pointer" onclick="AuthUI.showSearch()">search</span>
                    <span class="material-symbols-outlined text-primary cursor-pointer" onclick="AuthUI.showAuthModal()">account_circle</span>
                `;
            }
        }
    },
    
    /**
     * 显示搜索
     */
    showSearch() {
        // 可以实现全局搜索功能
        const searchInput = document.querySelector('input[placeholder*="搜索"]');
        if (searchInput) {
            searchInput.focus();
        }
    },
    
    /**
     * 显示认证模态框
     */
    showAuthModal() {
        const modal = document.getElementById('auth-modal');
        if (modal) {
            modal.classList.remove('hidden');
            modal.classList.add('flex');
            document.body.style.overflow = 'hidden';
        }
    },
    
    /**
     * 关闭认证模态框
     */
    closeAuthModal() {
        const modal = document.getElementById('auth-modal');
        if (modal) {
            modal.classList.add('hidden');
            modal.classList.remove('flex');
            document.body.style.overflow = '';
            
            // 重置表单
            const loginForm = document.getElementById('form-login');
            const registerForm = document.getElementById('form-register');
            if (loginForm) loginForm.reset();
            if (registerForm) registerForm.reset();
        }
    },
    
    /**
     * 切换登录/注册标签
     */
    switchTab(tab) {
        const loginTab = document.getElementById('tab-login');
        const registerTab = document.getElementById('tab-register');
        const loginForm = document.getElementById('form-login');
        const registerForm = document.getElementId('form-register');
        
        if (tab === 'login') {
            loginTab?.classList.add('text-primary', 'border-primary');
            loginTab?.classList.remove('text-white/40');
            registerTab?.classList.add('text-white/40');
            registerTab?.classList.remove('text-primary', 'border-primary');
            loginForm?.classList.remove('hidden');
            registerForm?.classList.add('hidden');
        } else {
            registerTab?.classList.add('text-primary', 'border-primary');
            registerTab?.classList.remove('text-white/40');
            loginTab?.classList.add('text-white/40');
            loginTab?.classList.remove('text-primary', 'border-primary');
            registerForm?.classList.remove('hidden');
            loginForm?.classList.add('hidden');
        }
    },
    
    /**
     * 处理登录表单提交
     */
    async handleLogin(e) {
        e.preventDefault();
        
        const email = document.getElementById('login-email')?.value;
        const password = document.getElementById('login-password')?.value;
        
        if (!email || !password) {
            Toast.warning('请填写邮箱和密码');
            return;
        }
        
        const result = await AuthService.login(email, password);
        
        if (result.success) {
            this.closeAuthModal();
            
            // 如果有重定向，发送到重定向页面
            const redirect = new URLSearchParams(window.location.search).get('redirect');
            if (redirect) {
                window.location.href = redirect;
            }
        }
    },
    
    /**
     * 处理注册表单提交
     */
    async handleRegister(e) {
        e.preventDefault();
        
        const nickname = document.getElementById('register-nickname')?.value;
        const email = document.getElementById('register-email')?.value;
        const password = document.getElementById('register-password')?.value;
        const confirm = document.getElementById('register-confirm')?.value;
        
        if (!nickname || !email || !password || !confirm) {
            Toast.warning('请填写所有字段');
            return;
        }
        
        if (password !== confirm) {
            Toast.warning('两次密码输入不一致');
            return;
        }
        
        if (password.length < 6) {
            Toast.warning('密码至少需要6位');
            return;
        }
        
        const result = await AuthService.register(email, password, nickname);
        
        if (result.success) {
            this.closeAuthModal();
            
            const redirect = new URLSearchParams(window.location.search).get('redirect');
            if (redirect) {
                window.location.href = redirect;
            } else {
                Toast.info('注册成功，欢迎加入 CultureFlow！');
            }
        }
    }
};

// ============================================================================
// PROTECTED ROUTE HELPER
// ============================================================================
const ProtectedRoute = {
    /**
     * 检查是否需要重定向到登录页
     */
    requireAuth(redirectUrl = 'auth.html') {
        if (!AuthService.isLoggedIn()) {
            // 保存当前页面路径，登录后可以返回
            const currentPage = window.location.pathname;
            const redirect = `${redirectUrl}?redirect=${encodeURIComponent(currentPage)}`;
            window.location.href = redirect;
            return false;
        }
        return true;
    },
    
    /**
     * 只在未登录时显示（用于登录页）
     */
    requireGuest(redirectUrl = 'index.html') {
        if (AuthService.isLoggedIn()) {
            window.location.href = redirectUrl;
            return false;
        }
        return true;
    }
};

// ============================================================================
// EXPORT
// ============================================================================
window.AuthService = AuthService;
window.AuthUI = AuthUI;
window.ProtectedRoute = ProtectedRoute;

// ============================================================================
// AUTO INITIALIZE
// ============================================================================
document.addEventListener('DOMContentLoaded', () => {
    AuthUI.init();
});
