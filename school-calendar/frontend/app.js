const API_BASE = '/api';

function getToken() {
    return localStorage.getItem('token');
}

function getUserName() {
    return localStorage.getItem('userName');
}

function getUserRole() {
    return localStorage.getItem('userRole');
}

async function apiFetch(path, options = {}) {
    const token = getToken();
    const headers = { ...options.headers };
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    if (!(options.body instanceof FormData) && options.body) {
        headers['Content-Type'] = 'application/json';
    }
    const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
    if (res.status === 401) {
        localStorage.clear();
        window.location.href = '/static/login.html';
        return null;
    }
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Request failed' }));
        throw new Error(err.detail || 'Request failed');
    }
    return res.json();
}

function logout() {
    localStorage.clear();
    window.location.href = '/static/login.html';
}

function navigateTo(pageId) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    const page = document.getElementById(pageId);
    if (page) page.classList.add('active');
    const navItem = document.querySelector(`[data-page="${pageId}"]`);
    if (navItem) navItem.classList.add('active');
    const titles = {
        dashboard: '학사 일정',
        teachers: '담임 배정표',
        approval: '품의 결재선 안내',
        pay: '강사 수당표',
    };
    const h1 = document.querySelector('.top-bar h1');
    if (h1) h1.textContent = titles[pageId] || '학교 일정 공유 시스템';
}
