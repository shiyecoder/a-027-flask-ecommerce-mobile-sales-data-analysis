/**
 * 全局配置文件
 * 定义后端API地址和全局工具函数
 */
const BASE_URL = '';
const API = '/api';

/**
 * 全局时间格式化函数
 * 统一处理系统中所有时间的显示格式
 * @param {string|Date} dateStr - 日期字符串或Date对象
 * @param {string} format - 格式模板，默认 'YYYY-MM-DD HH:mm:ss'
 * @returns {string} 格式化后的时间字符串
 */
function formatTime(dateStr, format = 'YYYY-MM-DD HH:mm:ss') {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;

    const pad = (n) => String(n).padStart(2, '0');
    const map = {
        'YYYY': d.getFullYear(),
        'MM': pad(d.getMonth() + 1),
        'DD': pad(d.getDate()),
        'HH': pad(d.getHours()),
        'mm': pad(d.getMinutes()),
        'ss': pad(d.getSeconds())
    };

    let result = format;
    for (const [key, val] of Object.entries(map)) {
        result = result.replace(key, val);
    }
    return result;
}

/**
 * 格式化日期（仅日期部分）
 */
function formatDate(dateStr) {
    return formatTime(dateStr, 'YYYY-MM-DD');
}

/**
 * 格式化金额（添加千分位逗号）
 */
function formatMoney(num) {
    if (num === null || num === undefined) return '0.00';
    return Number(num).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

/**
 * 格式化数字（添加千分位逗号，无小数）
 */
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    return Number(num).toLocaleString('zh-CN');
}

/**
 * 统一的API请求封装
 * 自动携带Token，处理401跳转登录
 */
async function request(url, options = {}) {
    const token = localStorage.getItem('token');
    const defaultHeaders = { 'Content-Type': 'application/json' };
    if (token) {
        defaultHeaders['Authorization'] = 'Bearer ' + token;
    }

    // 文件上传时不设置Content-Type，让浏览器自动设置
    if (options.body instanceof FormData) {
        delete defaultHeaders['Content-Type'];
    }

    const config = {
        ...options,
        headers: { ...defaultHeaders, ...(options.headers || {}) }
    };

    try {
        const resp = await fetch(API + url, config);
        const data = await resp.json();

        // Token过期或未登录，跳转到登录页
        if (data.code === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login.html';
            return null;
        }
        return data;
    } catch (err) {
        console.error('请求失败:', err);
        return { code: 500, msg: '网络请求失败' };
    }
}

/**
 * GET请求
 */
async function get(url) {
    return request(url);
}

/**
 * POST请求
 */
async function post(url, data) {
    return request(url, { method: 'POST', body: JSON.stringify(data) });
}

/**
 * PUT请求
 */
async function put(url, data) {
    return request(url, { method: 'PUT', body: JSON.stringify(data) });
}

/**
 * DELETE请求
 */
async function del(url) {
    return request(url, { method: 'DELETE' });
}

/**
 * 文件上传请求
 */
async function upload(url, formData) {
    return request(url, { method: 'POST', body: formData });
}

/**
 * 获取当前登录用户信息
 */
function getCurrentUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

/**
 * 退出登录
 */
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/login.html';
}

/**
 * 显示提示消息
 */
function showMsg(msg, type = 'success') {
    const div = document.createElement('div');
    div.className = `msg-toast msg-${type}`;
    div.textContent = msg;
    document.body.appendChild(div);
    setTimeout(() => div.classList.add('msg-show'), 10);
    setTimeout(() => {
        div.classList.remove('msg-show');
        setTimeout(() => div.remove(), 300);
    }, 2500);
}
