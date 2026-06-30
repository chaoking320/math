# 数学知识库 - 静态网站生成脚本
# 用法: python generate_site.py

import os
import re
import json
import shutil
from pathlib import Path

SITE_DIR = Path("D:/Workspace/mine/数学/math-site")
DOCS_DIR = Path("D:/Workspace/mine/数学/知识点")
OUTPUT_DIR = SITE_DIR / "output"

TEMPLATES = {}

# ── 模板 ──────────────────────────────────────────

TEMPLATES['base'] = '''<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>__TITLE__ - 数学知识库</title>
    <meta name="description" content="从小学到大学的系统性数学学习平台，沪教版教材体系，含完整知识点与配套练习。">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Noto+Sans+SC:wght@300;400;500;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
    <link rel="stylesheet" href="__PATH_PREFIX__styles.css">
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
            onload="renderMathInElement(document.body, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]});"></script>
</head>
<body>
    <!-- 阅读进度条 -->
    <div id="reading-progress" class="reading-progress"></div>

    <!-- 动态背景 -->
    <div class="bg-canvas" aria-hidden="true">
        <div class="bg-orb bg-orb-1"></div>
        <div class="bg-orb bg-orb-2"></div>
        <div class="bg-orb bg-orb-3"></div>
        <div class="bg-grid"></div>
    </div>

    <div class="layout">
        <!-- 侧边栏遮罩（移动端） -->
        <div class="sidebar-overlay" id="sidebar-overlay" onclick="closeSidebar()"></div>

        <aside class="sidebar" id="sidebar">
            <div class="sidebar-header">
                <div class="sidebar-brand">
                    <div class="brand-icon">∑</div>
                    <div class="brand-text">
                        <span class="brand-title">数学知识库</span>
                        <span class="brand-sub">Math Knowledge Base</span>
                    </div>
                </div>
                <div class="sidebar-actions">
                    <button id="dark-toggle" onclick="toggleDarkMode()" class="icon-btn" title="切换主题" aria-label="切换主题">
                        <span class="icon-moon">🌙</span>
                        <span class="icon-sun">☀️</span>
                    </button>
                </div>
            </div>

            <!-- 搜索框 -->
            <div class="sidebar-search">
                <div class="search-box">
                    <span class="search-icon">🔍</span>
                    <input type="text" id="nav-search" placeholder="搜索章节..." autocomplete="off" aria-label="搜索章节">
                </div>
            </div>

            <nav class="sidebar-nav" id="sidebar-nav">__SIDEBAR__</nav>

            <div class="sidebar-footer">
                <a href="__PATH_PREFIX__index.html" class="home-link">🏠 返回首页</a>
            </div>
        </aside>

        <main class="main-content">
            <header class="top-bar">
                <button class="menu-toggle" onclick="toggleSidebar()" id="menu-btn" aria-label="打开菜单">
                    <span></span><span></span><span></span>
                </button>
                <div class="breadcrumb" id="breadcrumb"></div>
            </header>

            <article class="content" id="main-article">__CONTENT__</article>

            <footer class="footer">
                <div class="footer-inner">
                    <span class="footer-logo">∑</span>
                    <span>数学知识库 · 从小学到大学 · 沪教版教材体系</span>
                </div>
            </footer>
        </main>
    </div>

    <script>
// ── 主题管理 ────────────────────────────────
(function() {
    var saved = localStorage.getItem('math-theme');
    if (saved === 'light') {
        document.documentElement.setAttribute('data-theme', 'light');
    } else {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
})();

function toggleDarkMode() {
    var html = document.documentElement;
    var isDark = html.getAttribute('data-theme') === 'dark';
    html.setAttribute('data-theme', isDark ? 'light' : 'dark');
    localStorage.setItem('math-theme', isDark ? 'light' : 'dark');
}

// ── 侧边栏 ────────────────────────────────
function toggleSidebar() {
    var sidebar = document.getElementById('sidebar');
    var overlay = document.getElementById('sidebar-overlay');
    var btn = document.getElementById('menu-btn');
    var isOpen = sidebar.classList.contains('open');
    sidebar.classList.toggle('open', !isOpen);
    overlay.classList.toggle('active', !isOpen);
    btn.classList.toggle('active', !isOpen);
}

function closeSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebar-overlay').classList.remove('active');
    document.getElementById('menu-btn').classList.remove('active');
}

// ── 侧边栏搜索过滤 ────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    var input = document.getElementById('nav-search');
    if (!input) return;
    input.addEventListener('input', function() {
        var q = this.value.trim().toLowerCase();
        var sections = document.querySelectorAll('.sidebar-section');
        sections.forEach(function(sec) {
            var links = sec.querySelectorAll('.sidebar-link');
            var anyVisible = false;
            links.forEach(function(link) {
                var text = link.textContent.toLowerCase();
                var match = !q || text.includes(q);
                link.style.display = match ? '' : 'none';
                if (match) anyVisible = true;
            });
            sec.style.display = anyVisible || !q ? '' : 'none';
            if (!q) sec.classList.remove('search-expanded');
            else if (anyVisible) sec.classList.add('search-expanded');
        });
    });
});

// ── 阅读进度条 ────────────────────────────
(function() {
    var bar = document.getElementById('reading-progress');
    if (!bar) return;
    function updateProgress() {
        var doc = document.documentElement;
        var scrollTop = doc.scrollTop || document.body.scrollTop;
        var scrollHeight = doc.scrollHeight - doc.clientHeight;
        var progress = scrollHeight > 0 ? (scrollTop / scrollHeight) * 100 : 0;
        bar.style.width = progress + '%';
    }
    window.addEventListener('scroll', updateProgress, { passive: true });
})();

// ── 3D 卡片倾斜与点击交互效果 ────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.tilt-card').forEach(function(card) {
        card.addEventListener('mousemove', function(e) {
            var rect = card.getBoundingClientRect();
            var x = (e.clientX - rect.left) / rect.width - 0.5;
            var y = (e.clientY - rect.top) / rect.height - 0.5;
            card.style.transform = 'perspective(600px) rotateY(' + (x * 12) + 'deg) rotateX(' + (-y * 12) + 'deg) translateY(-4px)';
        });
        card.addEventListener('mouseleave', function() {
            card.style.transform = '';
        });
    });

    // 让卡片整块区域均可点击跳转
    document.querySelectorAll('.stage-card, .path-card').forEach(function(card) {
        card.style.cursor = 'pointer';
        card.addEventListener('click', function(e) {
            if (e.target.tagName === 'A' || e.target.closest('a')) return;
            var link = card.querySelector('a');
            if (link) {
                link.click();
            }
        });
    });
});

// ── 计数器动画 ────────────────────────────
function animateCounter(el, target, suffix) {
    suffix = suffix || '';
    var start = 0;
    var duration = 1800;
    var startTime = null;
    function step(timestamp) {
        if (!startTime) startTime = timestamp;
        var progress = Math.min((timestamp - startTime) / duration, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        var current = Math.floor(eased * target);
        el.textContent = current.toLocaleString() + suffix;
        if (progress < 1) requestAnimationFrame(step);
        else el.textContent = target.toLocaleString() + suffix;
    }
    requestAnimationFrame(step);
}

document.addEventListener('DOMContentLoaded', function() {
    var counters = document.querySelectorAll('[data-count]');
    var observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting && !entry.target.dataset.counted) {
                entry.target.dataset.counted = '1';
                var target = parseInt(entry.target.dataset.count);
                var suffix = entry.target.dataset.suffix || '';
                animateCounter(entry.target, target, suffix);
            }
        });
    }, { threshold: 0.5 });
    counters.forEach(function(el) { observer.observe(el); });
});

// ── 侧边栏折叠 ────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.section-title').forEach(function(title) {
        title.addEventListener('click', function() {
            var section = this.closest('.sidebar-section');
            section.classList.toggle('collapsed');
        });
    });
    // 高亮当前页面的章节默认展开
    var activeLink = document.querySelector('.sidebar-link.active');
    if (activeLink) {
        var section = activeLink.closest('.sidebar-section');
        if (section) section.classList.remove('collapsed');
        // 其他章节默认折叠
        document.querySelectorAll('.sidebar-section').forEach(function(s) {
            if (s !== section) s.classList.add('collapsed');
        });
    }
    // 首页所有展开
    if (!activeLink) {
        document.querySelectorAll('.sidebar-section').forEach(function(s) {
            s.classList.add('collapsed');
        });
    }
});

// ── 面包屑 ────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    var activeLink = document.querySelector('.sidebar-link.active');
    var bc = document.getElementById('breadcrumb');
    if (bc && activeLink) {
        var sectionTitle = activeLink.closest('.sidebar-section').querySelector('.section-title');
        bc.innerHTML = '<a href="/index.html">首页</a><span class="bc-sep">›</span><span>' +
            (sectionTitle ? sectionTitle.textContent.replace(/[▾▸]/g,'').trim() : '') +
            '</span><span class="bc-sep">›</span><span class="bc-current">' + activeLink.textContent + '</span>';
    }
});

// ── 练习区交互 ────────────────────────────
function toggleAnswer(btn) {
    var card = btn.closest('.exercise-card');
    var answer = card.querySelector('.exercise-answer');
    var isHidden = !answer.classList.contains('visible');
    answer.classList.toggle('visible', isHidden);
    btn.textContent = isHidden ? '🙈 隐藏答案' : '👀 查看答案';
    btn.classList.toggle('answer-shown', isHidden);
}

function toggleAllAnswers(show) {
    document.querySelectorAll('.exercise-answer').forEach(function(a) {
        a.classList.toggle('visible', show);
    });
    document.querySelectorAll('.answer-btn').forEach(function(b) {
        b.textContent = show ? '🙈 隐藏答案' : '👀 查看答案';
        b.classList.toggle('answer-shown', show);
    });
    var toggleBtn = document.querySelector('.toggle-all-btn');
    if (toggleBtn) toggleBtn.textContent = show ? '📝 收起全部答案' : '📝 展开全部答案';
}

// ── 页面淡入 ────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    var article = document.getElementById('main-article');
    if (article) {
        article.style.opacity = '0';
        article.style.transform = 'translateY(16px)';
        setTimeout(function() {
            article.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            article.style.opacity = '1';
            article.style.transform = '';
        }, 80);
    }
});
    </script>
</body>
</html>'''

TEMPLATES['styles'] = ''':root {
  /* ── 配色系统（暗黑宇宙主题） ── */
  --hue: 240;
  --bg-base: #07080f;
  --bg-surface: rgba(255,255,255,0.04);
  --bg-surface-hover: rgba(255,255,255,0.08);
  --bg-card: rgba(255,255,255,0.05);
  --bg-sidebar: rgba(10,11,20,0.85);
  --glass-border: rgba(255,255,255,0.08);
  --glass-border-hover: rgba(255,255,255,0.18);

  --primary: #818cf8;          /* indigo-400 */
  --primary-glow: rgba(129,140,248,0.35);
  --primary-dark: #4f46e5;
  --accent-violet: #a78bfa;    /* violet-400 */
  --accent-cyan: #22d3ee;      /* cyan-400 */
  --accent-green: #34d399;     /* emerald-400 */
  --accent-amber: #fbbf24;     /* amber-400 */
  --accent-rose: #fb7185;      /* rose-400 */

  --text: #e2e8f0;
  --text-muted: #64748b;
  --text-subtle: #94a3b8;
  --border: rgba(255,255,255,0.08);
  --border-strong: rgba(255,255,255,0.15);

  --green: #34d399;
  --green-glow: rgba(52,211,153,0.3);
  --green-bg: rgba(52,211,153,0.08);
  --green-border: rgba(52,211,153,0.25);

  --shadow-sm: 0 1px 3px rgba(0,0,0,0.4);
  --shadow-md: 0 4px 16px rgba(0,0,0,0.5);
  --shadow-lg: 0 8px 32px rgba(0,0,0,0.6);
  --shadow-glow: 0 0 20px var(--primary-glow);
  --radius: 10px;
  --radius-lg: 16px;
  --radius-xl: 24px;
}

/* ── 亮色主题覆盖 ── */
[data-theme="light"] {
  --bg-base: #f0f4ff;
  --bg-surface: rgba(255,255,255,0.7);
  --bg-surface-hover: rgba(255,255,255,0.9);
  --bg-card: rgba(255,255,255,0.75);
  --bg-sidebar: rgba(240,244,255,0.92);
  --glass-border: rgba(79,70,229,0.12);
  --glass-border-hover: rgba(79,70,229,0.25);

  --primary: #4f46e5;
  --primary-glow: rgba(79,70,229,0.2);
  --accent-violet: #7c3aed;
  --accent-cyan: #0891b2;
  --accent-green: #059669;
  --accent-amber: #d97706;

  --text: #1e293b;
  --text-muted: #64748b;
  --text-subtle: #94a3b8;
  --border: rgba(79,70,229,0.1);
  --border-strong: rgba(79,70,229,0.2);

  --green: #059669;
  --green-glow: rgba(5,150,105,0.2);
  --green-bg: rgba(5,150,105,0.06);
  --green-border: rgba(5,150,105,0.2);

  --shadow-sm: 0 1px 4px rgba(79,70,229,0.08);
  --shadow-md: 0 4px 16px rgba(79,70,229,0.1);
  --shadow-lg: 0 8px 32px rgba(79,70,229,0.12);
}

/* ── Reset ── */
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }
html { scroll-behavior: smooth; }

body {
  font-family: 'Inter', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--text);
  background: var(--bg-base);
  line-height: 1.75;
  overflow-x: hidden;
  min-height: 100vh;
}

/* ── 动态背景 ── */
.bg-canvas {
  position: fixed; inset: 0; z-index: 0;
  pointer-events: none; overflow: hidden;
}
.bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.18;
  animation: orbFloat 20s ease-in-out infinite;
}
.bg-orb-1 {
  width: 600px; height: 600px;
  background: radial-gradient(circle, #4f46e5, #7c3aed);
  top: -200px; left: -150px;
  animation-delay: 0s;
}
.bg-orb-2 {
  width: 500px; height: 500px;
  background: radial-gradient(circle, #0891b2, #06b6d4);
  top: 30%; right: -200px;
  animation-delay: -7s;
  animation-duration: 25s;
}
.bg-orb-3 {
  width: 400px; height: 400px;
  background: radial-gradient(circle, #7c3aed, #a855f7);
  bottom: -100px; left: 30%;
  animation-delay: -14s;
  animation-duration: 18s;
}
[data-theme="light"] .bg-orb { opacity: 0.07; }

.bg-grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(129,140,248,0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(129,140,248,0.04) 1px, transparent 1px);
  background-size: 48px 48px;
}
[data-theme="light"] .bg-grid {
  background-image:
    linear-gradient(rgba(79,70,229,0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(79,70,229,0.05) 1px, transparent 1px);
}

@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -40px) scale(1.05); }
  66% { transform: translate(-20px, 20px) scale(0.95); }
}

/* ── 阅读进度条 ── */
.reading-progress {
  position: fixed; top: 0; left: 0; z-index: 9999;
  height: 3px; width: 0%;
  background: linear-gradient(90deg, var(--primary), var(--accent-violet), var(--accent-cyan));
  transition: width 0.1s linear;
  border-radius: 0 2px 2px 0;
  box-shadow: 0 0 8px var(--primary-glow);
}

/* ── 布局 ── */
.layout {
  display: flex; min-height: 100vh;
  position: relative; z-index: 1;
}

/* ── 侧栏遮罩 ── */
.sidebar-overlay {
  display: none; position: fixed; inset: 0;
  background: rgba(0,0,0,0.6); z-index: 99;
  backdrop-filter: blur(4px);
}
.sidebar-overlay.active { display: block; }

/* ── 侧边栏 ── */
.sidebar {
  width: 272px; flex-shrink: 0;
  background: var(--bg-sidebar);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-right: 1px solid var(--glass-border);
  display: flex; flex-direction: column;
  height: 100vh; position: sticky; top: 0;
  overflow: hidden;
  transition: transform 0.3s cubic-bezier(0.4,0,0.2,1);
}

.sidebar-header {
  padding: 1.25rem 1rem;
  border-bottom: 1px solid var(--glass-border);
  display: flex; align-items: center; justify-content: space-between;
  flex-shrink: 0;
}

.sidebar-brand {
  display: flex; align-items: center; gap: 0.75rem;
}

.brand-icon {
  width: 40px; height: 40px;
  background: linear-gradient(135deg, var(--primary), var(--accent-violet));
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.4rem; font-weight: 700; color: white;
  box-shadow: 0 4px 12px var(--primary-glow);
  font-family: 'Inter', serif;
  flex-shrink: 0;
}

.brand-text { display: flex; flex-direction: column; line-height: 1.2; }
.brand-title { font-size: 0.95rem; font-weight: 700; color: var(--text); }
.brand-sub { font-size: 0.68rem; color: var(--text-muted); letter-spacing: 0.05em; }

.sidebar-actions { display: flex; gap: 0.5rem; }

.icon-btn {
  width: 32px; height: 32px;
  background: var(--bg-surface);
  border: 1px solid var(--glass-border);
  border-radius: 8px; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.9rem; transition: all 0.2s;
  position: relative; overflow: hidden;
}
.icon-btn:hover {
  background: var(--bg-surface-hover);
  border-color: var(--glass-border-hover);
  box-shadow: var(--shadow-sm);
}
[data-theme="dark"] .icon-sun { display: none; }
[data-theme="light"] .icon-moon { display: none; }

/* ── 侧栏搜索 ── */
.sidebar-search {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--glass-border);
  flex-shrink: 0;
}
.search-box {
  display: flex; align-items: center; gap: 0.5rem;
  background: var(--bg-surface);
  border: 1px solid var(--glass-border);
  border-radius: 8px; padding: 0.45rem 0.75rem;
  transition: all 0.2s;
}
.search-box:focus-within {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-glow);
  background: var(--bg-surface-hover);
}
.search-icon { font-size: 0.8rem; opacity: 0.5; flex-shrink: 0; }
#nav-search {
  background: none; border: none; outline: none;
  color: var(--text); font-size: 0.82rem;
  width: 100%; font-family: inherit;
}
#nav-search::placeholder { color: var(--text-muted); }

/* ── 侧栏导航 ── */
.sidebar-nav {
  flex: 1; overflow-y: auto; padding: 0.75rem 0.75rem;
  scrollbar-width: thin; scrollbar-color: var(--glass-border) transparent;
}
.sidebar-nav::-webkit-scrollbar { width: 4px; }
.sidebar-nav::-webkit-scrollbar-track { background: transparent; }
.sidebar-nav::-webkit-scrollbar-thumb { background: var(--glass-border); border-radius: 2px; }

.sidebar-section { margin-bottom: 0.25rem; }

.section-title {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.5rem 0.75rem;
  font-size: 0.78rem; font-weight: 700;
  color: var(--text-muted);
  cursor: pointer; border-radius: 8px;
  transition: all 0.2s; letter-spacing: 0.04em;
  text-transform: uppercase; user-select: none;
}
.section-title::after {
  content: '▾';
  font-size: 0.7rem; opacity: 0.6;
  transition: transform 0.25s ease;
}
.section-title:hover {
  color: var(--text); background: var(--bg-surface);
}
.sidebar-section.collapsed .section-title::after {
  transform: rotate(-90deg);
}

.section-items {
  padding: 0.25rem 0; overflow: hidden;
  max-height: 600px;
  transition: max-height 0.3s ease, opacity 0.2s ease;
  opacity: 1;
}
.sidebar-section.collapsed .section-items {
  max-height: 0; opacity: 0;
}

.sidebar-link {
  display: flex; align-items: center;
  padding: 0.38rem 0.75rem; margin: 0.1rem 0;
  font-size: 0.82rem; color: var(--text-subtle);
  text-decoration: none; border-radius: 7px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  transition: all 0.18s; position: relative;
}
.sidebar-link::before {
  content: ''; position: absolute; left: 0; top: 50%;
  transform: translateY(-50%) scaleY(0);
  width: 2px; height: 60%; background: var(--primary);
  border-radius: 0 2px 2px 0; transition: transform 0.2s ease;
}
.sidebar-link:hover {
  background: var(--bg-surface);
  color: var(--text);
}
.sidebar-link:hover::before { transform: translateY(-50%) scaleY(1); }
.sidebar-link.active {
  background: linear-gradient(90deg, rgba(129,140,248,0.18), rgba(129,140,248,0.06));
  color: var(--primary);
  font-weight: 600;
  box-shadow: inset 0 0 0 1px rgba(129,140,248,0.15);
}
.sidebar-link.active::before { transform: translateY(-50%) scaleY(1); }
[data-theme="light"] .sidebar-link.active {
  background: linear-gradient(90deg, rgba(79,70,229,0.12), rgba(79,70,229,0.04));
  box-shadow: inset 0 0 0 1px rgba(79,70,229,0.12);
}

.sidebar-footer {
  padding: 0.75rem 1rem;
  border-top: 1px solid var(--glass-border);
  flex-shrink: 0;
}
.home-link {
  display: flex; align-items: center; gap: 0.5rem;
  font-size: 0.8rem; color: var(--text-muted);
  text-decoration: none; padding: 0.4rem 0.5rem;
  border-radius: 6px; transition: all 0.2s;
}
.home-link:hover { color: var(--primary); background: var(--bg-surface); }

/* ── 主内容区 ── */
.main-content {
  flex: 1; display: flex; flex-direction: column;
  min-width: 0; max-width: 900px;
}

/* ── 顶部栏 ── */
.top-bar {
  display: none; /* 桌面端隐藏 */
  align-items: center; gap: 1rem;
  padding: 0.75rem 1.5rem;
  background: var(--bg-sidebar);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--glass-border);
  position: sticky; top: 0; z-index: 50;
}

.menu-toggle {
  width: 36px; height: 36px; background: var(--bg-surface);
  border: 1px solid var(--glass-border); border-radius: 8px;
  cursor: pointer; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 4px;
  transition: all 0.2s; flex-shrink: 0;
}
.menu-toggle span {
  display: block; width: 18px; height: 2px;
  background: var(--text); border-radius: 1px;
  transition: all 0.25s cubic-bezier(0.4,0,0.2,1);
}
.menu-toggle.active span:nth-child(1) { transform: rotate(45deg) translate(4px, 4px); }
.menu-toggle.active span:nth-child(2) { opacity: 0; transform: scaleX(0); }
.menu-toggle.active span:nth-child(3) { transform: rotate(-45deg) translate(4px, -4px); }

.breadcrumb { font-size: 0.8rem; color: var(--text-muted); display: flex; align-items: center; gap: 0.25rem; }
.breadcrumb a { color: var(--text-muted); text-decoration: none; }
.breadcrumb a:hover { color: var(--primary); }
.bc-sep { opacity: 0.4; margin: 0 0.2rem; }
.bc-current { color: var(--text); font-weight: 500; }

/* ── 文章内容 ── */
.content {
  flex: 1;
  padding: 2.5rem 3rem;
  font-size: 0.95rem;
}

.content h1 {
  font-size: 2rem; font-weight: 800; line-height: 1.2;
  margin-bottom: 1rem;
  background: linear-gradient(135deg, var(--text), var(--primary));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid var(--glass-border);
  position: relative;
}
.content h1::after {
  content: ''; position: absolute; bottom: -1px; left: 0;
  width: 60px; height: 2px;
  background: linear-gradient(90deg, var(--primary), var(--accent-violet));
  border-radius: 1px;
}

.content h2 {
  font-size: 1.25rem; font-weight: 700; margin: 2rem 0 0.75rem;
  padding: 0.5rem 0.75rem 0.5rem 1rem;
  position: relative;
  background: var(--bg-surface);
  border-radius: 0 var(--radius) var(--radius) 0;
  border-left: 3px solid var(--primary);
  color: var(--text);
}

.content h3 {
  font-size: 1.05rem; font-weight: 600; margin: 1.5rem 0 0.5rem;
  color: var(--accent-violet);
  display: flex; align-items: center; gap: 0.5rem;
}
.content h3::before {
  content: '◆'; font-size: 0.5em; opacity: 0.7;
}

.content h4 { font-size: 0.95rem; font-weight: 600; margin: 1rem 0 0.4rem; color: var(--accent-cyan); }
.content h5 { font-size: 0.9rem; font-weight: 600; margin: 0.75rem 0 0.3rem; color: var(--text-subtle); }

.content p { margin: 0.6rem 0; line-height: 1.9; }

.content ul, .content ol {
  padding-left: 1.5rem; margin: 0.75rem 0;
}
.content li {
  margin: 0.3rem 0; line-height: 1.8;
}
.content ul li::marker { color: var(--primary); }
.content ol li::marker { color: var(--accent-violet); font-weight: 600; }

.content strong { color: var(--accent-amber); font-weight: 700; }
.content em { color: var(--accent-cyan); font-style: italic; }

.content table {
  width: 100%; border-collapse: collapse; margin: 1.25rem 0;
  font-size: 0.875rem; border-radius: var(--radius); overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.content thead th {
  background: linear-gradient(135deg, var(--primary-dark), var(--primary));
  color: white; padding: 0.65rem 1rem;
  text-align: left; font-weight: 600; font-size: 0.82rem;
  letter-spacing: 0.03em;
}
.content td {
  padding: 0.5rem 1rem;
  border-bottom: 1px solid var(--glass-border);
}
.content tr:nth-child(even) td { background: var(--bg-surface); }
.content tr:hover td { background: var(--bg-surface-hover); }

.content blockquote {
  margin: 1rem 0; padding: 1rem 1.25rem;
  border-left: 3px solid var(--accent-violet);
  background: rgba(167,139,250,0.07);
  border-radius: 0 var(--radius) var(--radius) 0;
  color: var(--text-subtle);
  font-style: italic;
  box-shadow: inset 0 0 0 1px rgba(167,139,250,0.1);
}
[data-theme="light"] .content blockquote { background: rgba(124,58,237,0.05); }

.content code {
  background: rgba(129,140,248,0.12);
  border: 1px solid rgba(129,140,248,0.2);
  color: var(--accent-cyan);
  padding: 0.15rem 0.45rem; border-radius: 5px;
  font-size: 0.85em; font-family: 'JetBrains Mono', 'Fira Code', monospace;
}

.content pre {
  background: rgba(0,0,0,0.4); border: 1px solid var(--glass-border);
  border-radius: var(--radius); padding: 1.25rem;
  overflow-x: auto; margin: 1rem 0;
}
.content pre code {
  background: none; border: none; color: #a8ff78; padding: 0;
  font-size: 0.88em;
}
[data-theme="light"] .content pre { background: rgba(15,23,42,0.06); }

.content hr {
  margin: 2rem 0; border: none;
  border-top: 1px solid var(--glass-border);
}

/* ── KaTeX 公式高亮 ── */
.katex-display {
  margin: 1.25rem 0 !important;
  padding: 1rem 1.5rem;
  background: rgba(129,140,248,0.06);
  border: 1px solid rgba(129,140,248,0.12);
  border-radius: var(--radius);
  overflow-x: auto;
}
[data-theme="light"] .katex-display { background: rgba(79,70,229,0.04); }

/* ── 练习区 ── */
.exercise-section {
  margin-top: 3rem;
  padding: 2rem;
  background: var(--green-bg);
  border: 1px solid var(--green-border);
  border-radius: var(--radius-lg);
  box-shadow: 0 0 30px rgba(52,211,153,0.05);
}
.exercise-section > h2 {
  border-left-color: var(--green) !important;
  background: rgba(52,211,153,0.08) !important;
  color: var(--green) !important;
}
.exercise-section > h3 {
  color: var(--green) !important;
}
.exercise-section > h3::before { color: var(--green); }

.toggle-all-wrapper {
  display: flex; gap: 0.5rem; margin-bottom: 1.5rem;
}
.toggle-all-btn {
  padding: 0.45rem 1.2rem;
  font-size: 0.82rem; font-weight: 600; color: #0d1117;
  background: linear-gradient(135deg, var(--green), #22c55e);
  border: none; border-radius: 20px; cursor: pointer;
  transition: all 0.2s; box-shadow: 0 2px 8px var(--green-glow);
}
.toggle-all-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px var(--green-glow);
}

.exercise-card {
  margin: 1rem 0; padding: 1.25rem 1.5rem;
  border: 1px solid var(--green-border);
  border-radius: var(--radius);
  background: var(--bg-card);
  backdrop-filter: blur(8px);
  transition: all 0.25s;
  position: relative; overflow: hidden;
}
.exercise-card::before {
  content: ''; position: absolute; top: 0; left: 0;
  width: 3px; height: 100%;
  background: linear-gradient(180deg, var(--green), transparent);
  border-radius: 2px 0 0 2px;
}
.exercise-card:hover {
  border-color: var(--green);
  box-shadow: 0 4px 20px var(--green-glow);
  transform: translateX(2px);
}
.exercise-card .exercise-question {
  font-weight: 600; line-height: 1.9;
}

.answer-btn {
  display: inline-flex; align-items: center; gap: 0.4rem;
  margin-top: 0.75rem; padding: 0.35rem 1rem;
  font-size: 0.8rem; font-weight: 600; color: var(--green);
  background: var(--green-bg); border: 1px solid var(--green-border);
  border-radius: 20px; cursor: pointer; transition: all 0.2s;
}
.answer-btn:hover { background: var(--green-border); }
.answer-btn.answer-shown {
  color: var(--accent-rose);
  background: rgba(251,113,133,0.08);
  border-color: rgba(251,113,133,0.25);
}

.exercise-answer {
  max-height: 0; overflow: hidden;
  opacity: 0; margin-top: 0;
  padding: 0 1rem; border-radius: var(--radius);
  background: rgba(52,211,153,0.06);
  border-left: 3px solid var(--green);
  transition: max-height 0.35s ease, opacity 0.3s ease, margin-top 0.3s ease, padding 0.3s ease;
  line-height: 1.9;
}
.exercise-answer.visible {
  max-height: 600px; opacity: 1;
  margin-top: 0.75rem; padding: 0.85rem 1rem;
}

.difficulty-badge {
  display: inline-block;
  padding: 0.1rem 0.6rem;
  font-size: 0.7rem; font-weight: 700; border-radius: 10px; margin-left: 0.5rem;
  letter-spacing: 0.04em;
}
.difficulty-badge.easy { background: rgba(52,211,153,0.15); color: var(--green); border: 1px solid var(--green-border); }
.difficulty-badge.medium { background: rgba(251,191,36,0.12); color: var(--accent-amber); border: 1px solid rgba(251,191,36,0.25); }
.difficulty-badge.hard { background: rgba(251,113,133,0.12); color: var(--accent-rose); border: 1px solid rgba(251,113,133,0.25); }

.learn-tip {
  margin: 1rem 0; padding: 1rem 1.25rem;
  border-left: 3px solid var(--accent-amber);
  background: rgba(251,191,36,0.07);
  border-radius: 0 var(--radius) var(--radius) 0;
}
.learn-tip strong { color: var(--accent-amber); }

/* ── 首页特定样式 ── */
.hero-section {
  padding: 3rem 0 2rem;
  text-align: center;
}
.hero-badge {
  display: inline-flex; align-items: center; gap: 0.5rem;
  background: rgba(129,140,248,0.1);
  border: 1px solid rgba(129,140,248,0.2);
  border-radius: 20px; padding: 0.3rem 1rem;
  font-size: 0.78rem; color: var(--primary); font-weight: 600;
  margin-bottom: 1.5rem; letter-spacing: 0.05em;
}
.hero-title {
  font-size: 3rem; font-weight: 900; line-height: 1.1;
  background: linear-gradient(135deg, #e2e8f0 0%, var(--primary) 40%, var(--accent-violet) 70%, var(--accent-cyan) 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text; margin-bottom: 1rem;
  text-shadow: none;
  border: none !important; padding: 0 !important;
}
.hero-title::after { display: none !important; }
[data-theme="light"] .hero-title {
  background: linear-gradient(135deg, #1e293b 0%, var(--primary) 50%, var(--accent-violet) 100%);
  -webkit-background-clip: text; background-clip: text;
}
.hero-sub {
  font-size: 1rem; color: var(--text-muted); margin-bottom: 0.5rem;
  font-weight: 400; letter-spacing: 0.02em;
}

/* ── 统计数字栏 ── */
.hero-stats {
  display: flex; align-items: center; justify-content: center;
  gap: 2rem; margin: 2rem 0;
  flex-wrap: wrap;
}
.hero-stat {
  text-align: center;
}
.hero-stat-num {
  font-size: 2rem; font-weight: 800;
  background: linear-gradient(135deg, var(--primary), var(--accent-violet));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text; display: block;
}
.hero-stat-label {
  font-size: 0.75rem; color: var(--text-muted); margin-top: 0.1rem;
  letter-spacing: 0.05em;
}
.hero-stat-divider {
  width: 1px; height: 40px;
  background: var(--glass-border);
}

/* ── 学段卡片 ── */
.stage-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.25rem; margin: 2.5rem 0;
}

.stage-card {
  position: relative; overflow: hidden;
  border-radius: var(--radius-lg);
  padding: 1.5rem;
  background: var(--bg-card);
  backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border);
  transition: all 0.3s cubic-bezier(0.4,0,0.2,1);
  cursor: pointer;
  display: flex; flex-direction: column;
}
.stage-card::before {
  content: ''; position: absolute;
  inset: 0; opacity: 0; transition: opacity 0.3s;
  border-radius: inherit;
  pointer-events: none;
}
.stage-card.green::before  { background: radial-gradient(circle at 50% 0%, rgba(52,211,153,0.12), transparent 70%); }
.stage-card.blue::before   { background: radial-gradient(circle at 50% 0%, rgba(34,211,238,0.10), transparent 70%); }
.stage-card.purple::before { background: radial-gradient(circle at 50% 0%, rgba(167,139,250,0.12), transparent 70%); }
.stage-card.amber::before  { background: radial-gradient(circle at 50% 0%, rgba(251,191,36,0.10), transparent 70%); }

.stage-card:hover { transform: translateY(-6px); border-color: var(--glass-border-hover); }
.stage-card:hover::before { opacity: 1; }
.stage-card:hover { box-shadow: var(--shadow-lg); }

.stage-card-top {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 1rem;
}
.stage-icon {
  width: 48px; height: 48px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.5rem; flex-shrink: 0;
}
.stage-card.green .stage-icon  { background: rgba(52,211,153,0.15); box-shadow: 0 4px 12px rgba(52,211,153,0.2); }
.stage-card.blue .stage-icon   { background: rgba(34,211,238,0.12); box-shadow: 0 4px 12px rgba(34,211,238,0.2); }
.stage-card.purple .stage-icon { background: rgba(167,139,250,0.15); box-shadow: 0 4px 12px rgba(167,139,250,0.2); }
.stage-card.amber .stage-icon  { background: rgba(251,191,36,0.12); box-shadow: 0 4px 12px rgba(251,191,36,0.2); }

.stage-done-badge {
  font-size: 0.68rem; font-weight: 700; padding: 0.15rem 0.6rem;
  border-radius: 10px; letter-spacing: 0.05em;
}
.stage-card.green .stage-done-badge  { background: rgba(52,211,153,0.15); color: var(--accent-green); }
.stage-card.blue .stage-done-badge   { background: rgba(34,211,238,0.12); color: var(--accent-cyan); }
.stage-card.purple .stage-done-badge { background: rgba(167,139,250,0.15); color: var(--accent-violet); }
.stage-card.amber .stage-done-badge  { background: rgba(251,191,36,0.12); color: var(--accent-amber); }

.stage-card h3 { font-size: 1.05rem; font-weight: 700; margin-bottom: 0.25rem; }
.stage-card p  { font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.75rem; flex: 1; }

.stage-progress {
  height: 4px; background: var(--bg-surface);
  border-radius: 2px; overflow: hidden; margin-bottom: 0.4rem;
}
.stage-progress-fill {
  height: 100%; border-radius: 2px;
  transition: width 1.2s cubic-bezier(0.4,0,0.2,1);
}
.stage-card.green .stage-progress-fill  { background: linear-gradient(90deg, #34d399, #22c55e); }
.stage-card.blue .stage-progress-fill   { background: linear-gradient(90deg, #22d3ee, #0ea5e9); }
.stage-card.purple .stage-progress-fill { background: linear-gradient(90deg, #a78bfa, #818cf8); }
.stage-card.amber .stage-progress-fill  { background: linear-gradient(90deg, #fbbf24, #f59e0b); }

.stage-progress-label { font-size: 0.72rem; color: var(--text-muted); margin-bottom: 0.75rem; }

.stage-link {
  display: inline-flex; align-items: center; gap: 0.35rem;
  font-size: 0.82rem; font-weight: 600;
  text-decoration: none; transition: gap 0.2s;
  margin-top: auto;
}
.stage-card.green .stage-link  { color: var(--accent-green); }
.stage-card.blue .stage-link   { color: var(--accent-cyan); }
.stage-card.purple .stage-link { color: var(--accent-violet); }
.stage-card.amber .stage-link  { color: var(--accent-amber); }
.stage-link:hover { gap: 0.6rem; }

/* ── 学习路径 ── */
.section-heading {
  font-size: 1.4rem; font-weight: 800; margin: 3rem 0 1.5rem;
  display: flex; align-items: center; gap: 0.75rem;
}
.section-heading::after {
  content: ''; flex: 1; height: 1px;
  background: linear-gradient(90deg, var(--glass-border), transparent);
}

.path-timeline {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1rem; margin-bottom: 2rem;
}
.path-card {
  background: var(--bg-card);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-lg); padding: 1.25rem;
  backdrop-filter: blur(8px);
  transition: all 0.25s;
  position: relative; overflow: hidden;
}
.path-card:hover { border-color: var(--glass-border-hover); box-shadow: var(--shadow-md); transform: translateY(-2px); }
.path-badge {
  display: inline-block; padding: 0.2rem 0.7rem;
  border-radius: 6px; font-size: 0.72rem; font-weight: 700;
  color: white; margin-bottom: 0.75rem; letter-spacing: 0.05em;
}
.path-card h4 { font-size: 0.95rem; font-weight: 700; margin-bottom: 0.75rem; }
.path-steps {
  display: flex; align-items: center; flex-wrap: wrap;
  gap: 0.35rem; margin-bottom: 0.75rem;
}
.step {
  background: var(--bg-surface); padding: 0.2rem 0.6rem;
  border-radius: 5px; border: 1px solid var(--glass-border);
  font-size: 0.78rem;
}
.step-arrow { color: var(--text-muted); font-size: 0.85rem; }
.path-link {
  font-size: 0.82rem; color: var(--primary); text-decoration: none;
  font-weight: 600; display: inline-flex; align-items: center; gap: 0.3rem;
  transition: gap 0.2s;
}
.path-link:hover { gap: 0.5rem; }

/* ── 页脚 ── */
.footer {
  padding: 2rem 3rem;
  border-top: 1px solid var(--glass-border);
  margin-top: auto;
}
.footer-inner {
  display: flex; align-items: center; gap: 0.75rem;
  font-size: 0.78rem; color: var(--text-muted);
}
.footer-logo {
  font-size: 1.2rem; font-weight: 800;
  background: linear-gradient(135deg, var(--primary), var(--accent-violet));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* ── 响应式 ── */
@media (max-width: 900px) {
  .sidebar {
    position: fixed; z-index: 100;
    transform: translateX(-100%);
  }
  .sidebar.open { transform: translateX(0); box-shadow: var(--shadow-lg); }
  .top-bar { display: flex; }
  .content { padding: 1.5rem; }
  .footer { padding: 1.5rem; }
  .hero-title { font-size: 2rem; }
  .hero-stats { gap: 1rem; }
  .stage-cards { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 540px) {
  .stage-cards { grid-template-columns: 1fr; }
  .path-timeline { grid-template-columns: 1fr; }
  .hero-stat-divider { display: none; }
  .hero-stats { gap: 1.5rem; }
}
'''

# ── Markdown 到 HTML 转换 ──────────────────────

def md_to_html(text):
    """简单但够用的markdown转HTML，不含MDX冲突"""
    lines = text.split('\n')
    html = []
    i = 0
    in_table = False
    in_code_block = False
    code_block_content = []
    in_ul = False
    in_ol = False

    while i < len(lines):
        line = lines[i]
        
        # Code block
        if line.strip().startswith('```'):
            if in_code_block:
                html.append(f'<pre><code>{"".join(code_block_content)}</code></pre>')
                code_block_content = []
                in_code_block = False
                i += 1
                continue
            else:
                in_code_block = True
                i += 1
                continue
        if in_code_block:
            code_block_content.append(line + '\n')
            i += 1
            continue

        # Horizontal rule
        if line.strip() == '---':
            html.append('<hr>')
            i += 1
            continue

        # Headers
        if line.startswith('###### '):
            html.append(f'<h6>{line[7:]}</h6>')
        elif line.startswith('##### '):
            html.append(f'<h5>{line[6:]}</h5>')
        elif line.startswith('#### '):
            html.append(f'<h4>{line[5:]}</h4>')
        elif line.startswith('### '):
            html.append(f'<h3>{markup_inline(line[4:])}</h3>')
        elif line.startswith('## '):
            html.append(f'<h2>{markup_inline(line[3:])}</h2>')
        elif line.startswith('# '):
            html.append(f'<h1>{markup_inline(line[2:])}</h1>')

        # Raw HTML passthrough (for <details>, <div>, <span>, <button> etc.)
        elif line.strip().startswith('<') and (line.strip().endswith('>') or line.strip().startswith('</')):
            html.append(line)

        # Tables
        elif '|' in line and '---' not in line and line.strip().startswith('|'):
            if not in_table:
                html.append('<table>')
                in_table = True
            cells = [c.strip() for c in line.split('|')[1:-1]]
            is_header = False
            if i + 1 < len(lines) and '---' in lines[i+1] and '|' in lines[i+1]:
                is_header = True
                i += 1  # skip separator
            tag = 'th' if is_header else 'td'
            html.append(f'<tr>{"".join(f"<{tag}>{markup_inline(c)}</{tag}>" for c in cells)}</tr>')
        elif in_table and (not line.strip() or not line.strip().startswith('|')):
            html.append('</table>')
            in_table = False
            if not line.strip():
                i += 1
                continue

        # Ordered list
        elif re.match(r'^\d+[\.、] ', line):
            _ol_text = re.sub(r'^\d+[\.、] ', '', line)
            html.append(f'<li>{markup_inline(_ol_text)}</li>')

        # Checkbox list
        elif line.strip().startswith('- [ ]'):
            html.append(f'<li><input type="checkbox" disabled> {markup_inline(line[5:].strip())}</li>')
        elif line.strip().startswith('- [x]'):
            html.append(f'<li><input type="checkbox" checked disabled> {markup_inline(line[5:].strip())}</li>')
        elif line.strip().startswith('- ') or line.strip().startswith('* '):
            html.append(f'<li>{markup_inline(line.strip()[2:])}</li>')
        elif line.strip() and not in_table:
            html.append(f'<p>{markup_inline(line)}</p>')

        elif not line.strip() and not in_table:
            pass  # skip empty lines

        i += 1

    if in_table:
        html.append('</table>')
    if in_code_block:
        html.append('<pre><code>' + ''.join(code_block_content) + '</code></pre>')

    return '\n'.join(html)


def markup_inline(text):
    """处理行内标记：粗体、斜体、代码、图片、链接"""
    # Bold: **text**
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    # Italic: *text*
    text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<em>\1</em>', text)
    # Inline code: `text`
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    # Spoiler/hint emoji
    text = text.replace('💡', '<span class="hint-icon">💡</span>')
    text = text.replace('⭐', '<span class="star">⭐</span>')
    text = text.replace('⚠️', '<span class="warn">⚠️</span>')
    return text


# ── 导航结构 ────────────────────────────────────

def build_nav():
    """从文件系统读取知识点目录结构"""
    nav = []
    nav.append({'title': '🏫 小学数学', 'children': [
        {'title': '一年级上册', 'file': '小学/一年级上册-知识点'},
        {'title': '一年级下册', 'file': '小学/一年级下册-知识点'},
        {'title': '二年级上册', 'file': '小学/二年级上册-知识点'},
        {'title': '二年级下册', 'file': '小学/二年级下册-知识点'},
        {'title': '三年级上册', 'file': '小学/三年级上册-知识点'},
        {'title': '三年级下册', 'file': '小学/三年级下册-知识点'},
        {'title': '四年级', 'file': '小学/四年级上下册-知识点'},
        {'title': '五年级上册 ⭐', 'file': '小学/五年级上册-知识点'},
        {'title': '五年级下册', 'file': '小学/五年级下册-知识点'},
    ]})
    nav.append({'title': '🏛️ 初中数学', 'children': [
        {'title': '六年级上册', 'file': '初中/六年级上册-知识点'},
        {'title': '六年级下册', 'file': '初中/六年级下册-知识点'},
        {'title': '七年级上册', 'file': '初中/七年级上册-知识点'},
        {'title': '七年级下册', 'file': '初中/七年级下册-知识点'},
        {'title': '八年级上册', 'file': '初中/八年级上册-知识点'},
        {'title': '八年级下册', 'file': '初中/八年级下册-知识点'},
        {'title': '九年级上册', 'file': '初中/九年级上册-知识点'},
        {'title': '九年级下册', 'file': '初中/九年级下册-知识点'},
    ]})
    nav.append({'title': '🎓 高中数学', 'children': [
        {'title': '必修第一册', 'file': '高中/必修第一册-知识点'},
        {'title': '必修第二册', 'file': '高中/必修第二册-知识点'},
        {'title': '必修第三册', 'file': '高中/必修第三册-知识点'},
        {'title': '必修第四册', 'file': '高中/必修第四册-知识点'},
        {'title': '选择性必修第一册', 'file': '高中/选择性必修第一册-知识点'},
        {'title': '选择性必修第二册', 'file': '高中/选择性必修第二册-知识点'},
        {'title': '选择性必修第三册', 'file': '高中/选择性必修第三册-知识点'},
    ]})
    nav.append({'title': '📚 大学数学', 'children': [
        {'title': '高等数学（上）', 'file': '大学/高等数学（上）-知识点'},
        {'title': '高等数学（下）', 'file': '大学/高等数学（下）-知识点'},
        {'title': '线性代数', 'file': '大学/线性代数-知识点'},
        {'title': '概率论与数理统计', 'file': '大学/概率论与数理统计-知识点'},
        {'title': '运筹学', 'file': '大学/运筹学-知识点'},
        {'title': '离散数学', 'file': '大学/离散数学-知识点'},
        {'title': '常微分方程', 'file': '大学/常微分方程-知识点'},
        {'title': '复变函数', 'file': '大学/复变函数-知识点'},
    ]})
    return nav


def render_sidebar(nav, current_file='', path_prefix=''):
    html = ''
    for section in nav:
        html += f'<div class="sidebar-section">'
        html += f'<div class="section-title">{section["title"]}</div>'
        html += '<div class="section-items">'
        for child in section['children']:
            cls = 'active' if child['file'] == current_file else ''
            html += f'<a class="sidebar-link {cls}" href="{path_prefix}{child["file"]}.html">{child["title"]}</a>'
        html += '</div></div>'
    return html


# ── 主流程 ──────────────────────────────────────

def main():
    # 清理并创建输出目录
    recreated = False
    if OUTPUT_DIR.exists():
        try:
            shutil.rmtree(OUTPUT_DIR)
            recreated = True
        except PermissionError:
            pass
    if recreated or not OUTPUT_DIR.exists():
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 写入CSS
    css_dir = OUTPUT_DIR / 'styles.css'
    css_dir.write_text(TEMPLATES['styles'], encoding='utf-8')
    
    nav = build_nav()
    home_links = []
    
    # ── 首页内容（全新英雄区设计）──
    home_content = '''
<div class="hero-section">
    <div class="hero-badge">✦ 系统性学习平台 · 沪教版教材体系</div>
    <h1 class="hero-title">数学知识库</h1>
    <p class="hero-sub">Math Knowledge Base · 从小学到大学 · 完整知识体系 · 交互式练习</p>

    <div class="hero-stats">
        <div class="hero-stat">
            <span class="hero-stat-num" data-count="32" data-suffix="">0</span>
            <span class="hero-stat-label">完成册数</span>
        </div>
        <div class="hero-stat-divider"></div>
        <div class="hero-stat">
            <span class="hero-stat-num" data-count="1600" data-suffix="+">0</span>
            <span class="hero-stat-label">练习题目</span>
        </div>
        <div class="hero-stat-divider"></div>
        <div class="hero-stat">
            <span class="hero-stat-num" data-count="4" data-suffix="">0</span>
            <span class="hero-stat-label">学段覆盖</span>
        </div>
        <div class="hero-stat-divider"></div>
        <div class="hero-stat">
            <span class="hero-stat-num" data-count="100" data-suffix="%">0</span>
            <span class="hero-stat-label">完成进度</span>
        </div>
    </div>
</div>

<div class="stage-cards">
    <div class="stage-card tilt-card green">
        <div class="stage-card-top">
            <div class="stage-icon">🏫</div>
            <span class="stage-done-badge">✓ 全部完成</span>
        </div>
        <h3>小学数学</h3>
        <p>沪教版五四制 · 5年9册<br>数与运算 · 图形 · 量与测量</p>
        <div class="stage-progress"><div class="stage-progress-fill" style="width:100%"></div></div>
        <div class="stage-progress-label">9 / 9 册</div>
        <a class="stage-link" href="小学/五年级上册-知识点.html">继续学习 →</a>
    </div>
    <div class="stage-card tilt-card blue">
        <div class="stage-card-top">
            <div class="stage-icon">🏛️</div>
            <span class="stage-done-badge">✓ 全部完成</span>
        </div>
        <h3>初中数学</h3>
        <p>沪教版五四制 · 4年8册<br>代数 · 几何 · 函数 · 统计</p>
        <div class="stage-progress"><div class="stage-progress-fill" style="width:100%"></div></div>
        <div class="stage-progress-label">8 / 8 册</div>
        <a class="stage-link" href="初中/六年级上册-知识点.html">开始学习 →</a>
    </div>
    <div class="stage-card tilt-card purple">
        <div class="stage-card-top">
            <div class="stage-icon">🎓</div>
            <span class="stage-done-badge">✓ 全部完成</span>
        </div>
        <h3>高中数学</h3>
        <p>人教A版 · 7册<br>函数 · 向量 · 概率 · 解析几何</p>
        <div class="stage-progress"><div class="stage-progress-fill" style="width:100%"></div></div>
        <div class="stage-progress-label">7 / 7 册</div>
        <a class="stage-link" href="高中/必修第一册-知识点.html">开始学习 →</a>
    </div>
    <div class="stage-card tilt-card amber">
        <div class="stage-card-top">
            <div class="stage-icon">📚</div>
            <span class="stage-done-badge">✓ 全部完成</span>
        </div>
        <h3>大学数学</h3>
        <p>8门核心课程<br>高等数学 · 线代 · 概率论</p>
        <div class="stage-progress"><div class="stage-progress-fill" style="width:100%"></div></div>
        <div class="stage-progress-label">8 / 8 门</div>
        <a class="stage-link" href="大学/高等数学（上）-知识点.html">开始学习 →</a>
    </div>
</div>

<div class="section-heading">🎯 闺女专属 · 暑假学习路径</div>
<div class="path-timeline">
    <div class="path-card">
        <span class="path-badge" style="background:linear-gradient(135deg,#34d399,#22c55e);">🔥 优先</span>
        <h4>五年级预习</h4>
        <div class="path-steps">
            <span class="step">小数乘除法</span>
            <span class="step-arrow">→</span>
            <span class="step">简易方程</span>
            <span class="step-arrow">→</span>
            <span class="step">几何面积</span>
        </div>
        <a class="path-link" href="小学/五年级上册-知识点.html">开始预习 →</a>
    </div>
    <div class="path-card">
        <span class="path-badge" style="background:linear-gradient(135deg,#818cf8,#6366f1);">📖 复习</span>
        <h4>四年级巩固</h4>
        <div class="path-steps">
            <span class="step">小数意义</span>
            <span class="step-arrow">→</span>
            <span class="step">基础运算</span>
            <span class="step-arrow">→</span>
            <span class="step">综合练习</span>
        </div>
        <a class="path-link" href="小学/四年级上下册-知识点.html">开始复习 →</a>
    </div>
</div>
'''
    
    # 写入首页
    page = (TEMPLATES['base']
            .replace('__TITLE__', '首页')
            .replace('__PATH_PREFIX__', '')
            .replace('__SIDEBAR__', render_sidebar(nav, '', ''))
            .replace('__CONTENT__', home_content))
    (OUTPUT_DIR / 'index.html').write_text(page, encoding='utf-8')
    
    # 处理每个知识点文件
    sections = {}
    for section in nav:
        for child in section['children']:
            file_key = child['file']
            src_path = Path(f'{DOCS_DIR}/{file_key}.md')
            
            with open(src_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # 提取标题
            title_line = md_content.split('\n')[0].replace('# ', '').strip()
            
            # 转换HTML
            html_content = md_to_html(md_content)
            
            # 渲染页面
            page = (TEMPLATES['base']
                    .replace('__TITLE__', title_line)
                    .replace('__PATH_PREFIX__', '../')
                    .replace('__SIDEBAR__', render_sidebar(nav, file_key, '../'))
                    .replace('__CONTENT__', html_content))
            
            # 写入
            out_path = OUTPUT_DIR / f'{file_key}.html'
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(page, encoding='utf-8')
            home_links.append((title_line, f'{file_key}.html'))
            print(f'  OK {file_key}.html')
    
    total = len(home_links) + 1
    print(f'\n[OK] 完成! 共生成 {total} 个页面')
    print(f'输出目录: {OUTPUT_DIR}')

if __name__ == '__main__':
    main()
