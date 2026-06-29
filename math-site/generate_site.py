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
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>__TITLE__ - 数学知识库</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
    <link rel="stylesheet" href="/styles.css">
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
            onload="renderMathInElement(document.body, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]});"></script>
</head>
<body>
    <div class="layout">
        <aside class="sidebar" id="sidebar">
            <div class="sidebar-header">
                <div style="display:flex;align-items:center;justify-content:space-between;">
                    <h2>📐 数学知识库</h2>
                    <button id="dark-toggle" onclick="toggleDarkMode()" style="background:none;border:1px solid var(--border);border-radius:6px;padding:0.25rem 0.5rem;cursor:pointer;font-size:1rem;line-height:1;">🌙</button>
                </div>
            </div>
            <nav class="sidebar-nav">__SIDEBAR__</nav>
        </aside>
        <main class="main-content">
            <button class="menu-toggle" onclick="toggleSidebar()">☰</button>
            <article class="content">__CONTENT__</article>
            <footer class="footer">
                <p>数学知识库 · 从小学到大学 · 沪教版教材体系</p>
            </footer>
        </main>
    </div>
    <script>
function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('open');
}

// 深色模式切换
function toggleDarkMode() {
    var html = document.documentElement;
    var btn = document.getElementById('dark-toggle');
    if (html.getAttribute('data-theme') === 'dark') {
        html.removeAttribute('data-theme');
        btn.textContent = '🌙';
        localStorage.setItem('math-theme', 'light');
    } else {
        html.setAttribute('data-theme', 'dark');
        btn.textContent = '☀️';
        localStorage.setItem('math-theme', 'dark');
    }
}

// 初始化主题
(function() {
    var saved = localStorage.getItem('math-theme');
    if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme:dark)').matches)) {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
})();

        // ── 练习区交互 ────────────────────────────

        // 切换单个答案
        function toggleAnswer(btn) {
            var answer = btn.nextElementSibling;
            var isHidden = answer.style.display === 'none' || answer.style.display === '';
            answer.style.display = isHidden ? 'block' : 'none';
            btn.textContent = isHidden ? '🙈 隐藏答案' : '👀 查看答案';
            btn.classList.toggle('answer-shown', isHidden);
        }

        // 展开/收起所有答案
        function toggleAllAnswers(show) {
            var answers = document.querySelectorAll('.exercise-answer');
            var buttons = document.querySelectorAll('.answer-btn');
            for (var i = 0; i < answers.length; i++) {
                answers[i].style.display = show ? 'block' : 'none';
            }
            for (var i = 0; i < buttons.length; i++) {
                buttons[i].textContent = show ? '🙈 隐藏答案' : '👀 查看答案';
                buttons[i].classList.toggle('answer-shown', show);
            }
            var toggleBtn = document.querySelector('.toggle-all-btn');
            if (toggleBtn) {
                toggleBtn.textContent = show ? '📝 收起全部答案' : '📝 展开全部答案';
            }
        }

        // 自动展开首次访问的练习区提示
        document.addEventListener('DOMContentLoaded', function() {
            // 无额外操作，保持默认折叠
        });
    </script>
</body>
</html>'''

TEMPLATES['styles'] = ''':root {
  --primary: #4f46e5;
  --primary-light: #818cf8;
  --primary-dark: #3730a3;
  --bg: #ffffff;
  --bg-secondary: #f8fafc;
  --sidebar-bg: #f8fafc;
  --text: #1e293b;
  --text-muted: #64748b;
  --border: #e2e8f0;
  --hover: #ede9fe;
  --green: #22c55e;
  --green-light: #f0fdf4;
  --green-dark: #15803d;
  --green-border: #86efac;
  --orange: #f59e0b;
  --red: #ef4444;
  --card-shadow: 0 1px 3px rgba(0,0,0,0.08);
  --card-shadow-hover: 0 4px 12px rgba(0,0,0,0.1);
  --radius: 8px;
  --radius-lg: 12px;
}

[data-theme="dark"] {
  --primary: #818cf8;
  --primary-light: #6366f1;
  --primary-dark: #6366f1;
  --bg: #0f172a;
  --bg-secondary: #1e293b;
  --sidebar-bg: #1e293b;
  --text: #e2e8f0;
  --text-muted: #94a3b8;
  --border: #334155;
  --hover: #334155;
  --green-light: #052e16;
  --green-border: #166534;
  --card-shadow: 0 1px 3px rgba(0,0,0,0.3);
  --card-shadow-hover: 0 4px 12px rgba(0,0,0,0.4);
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: var(--text); background: var(--bg); line-height: 1.7; }
.layout { display: flex; min-height: 100vh; }

/* Sidebar */
.sidebar {
  width: 280px; flex-shrink: 0;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  overflow-y: auto;
  height: 100vh;
  position: sticky; top: 0;
}
.sidebar-header {
  padding: 1.25rem;
  border-bottom: 1px solid var(--border);
}
.sidebar-header h2 { font-size: 1.1rem; }
.sidebar-nav { padding: 0.75rem; }
.sidebar-section { margin-bottom: 0.5rem; }
.section-title {
  display: block; padding: 0.4rem 0.5rem;
  font-weight: 600; font-size: 0.85rem;
  color: var(--text-muted);
  cursor: pointer;
  border-radius: 6px;
}
.section-title:hover { background: var(--hover); }
.section-items { padding-left: 0.5rem; }
.sidebar-link {
  display: block; padding: 0.3rem 0.5rem;
  font-size: 0.82rem;
  color: var(--text);
  text-decoration: none;
  border-radius: 4px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.sidebar-link:hover { background: var(--hover); color: var(--primary); }
.sidebar-link.active { background: var(--primary); color: white; }

/* Main */
.main-content {
  flex: 1; padding: 2rem 3rem; max-width: 920px;
}
.menu-toggle { display: none; }
.content { font-size: 0.95rem; }
.content h1 { font-size: 1.8rem; margin: 1.5rem 0 0.75rem; }
.content h2 { font-size: 1.3rem; margin: 1.5rem 0 0.5rem; padding-left: 0.5rem; border-left: 3px solid var(--primary); }
.content h3 { font-size: 1.1rem; margin: 1rem 0 0.25rem; color: #334155; }
.content p { margin: 0.5rem 0; }
.content ul, .content ol { padding-left: 1.5rem; margin: 0.5rem 0; }
.content li { margin: 0.25rem 0; }
.content table { width: 100%; border-collapse: collapse; margin: 0.75rem 0; font-size: 0.85rem; }
.content th { background: var(--primary); color: white; padding: 0.5rem 0.75rem; text-align: left; }
.content td { padding: 0.4rem 0.75rem; border: 1px solid var(--border); }
.content tr:nth-child(even) { background: #f8fafc; }
.content blockquote {
  margin: 0.75rem 0; padding: 0.75rem 1rem;
  border-left: 3px solid var(--primary-light);
  background: #f0f0ff; border-radius: 0 6px 6px 0;
}
.content code { background: #f1f5f9; padding: 0.15rem 0.35rem; border-radius: 3px; font-size: 0.85em; }
.content hr { margin: 1.5rem 0; border: none; border-top: 1px solid var(--border); }

/* ── 练习区样式 ────────────────────────────── */

.exercise-section {
  margin-top: 2.5rem;
  padding-top: 0.5rem;
  border-top: 2px solid var(--green);
}
.exercise-section > h2 {
  border-left-color: var(--green) !important;
}
.exercise-section > h3 {
  margin-top: 1.5rem;
  color: var(--green);
  font-weight: 700;
}

.exercise-card {
  margin: 1rem 0;
  padding: 1rem 1.25rem;
  border: 1px solid var(--green-border);
  border-radius: 8px;
  background: var(--green-light);
  transition: box-shadow 0.2s;
}
.exercise-card:hover {
  box-shadow: 0 2px 8px rgba(34,197,94,0.12);
}

.exercise-card .exercise-question {
  font-weight: 600;
  margin-bottom: 0.5rem;
  line-height: 1.8;
}

.answer-btn {
  display: inline-block;
  margin-top: 0.5rem;
  padding: 0.3rem 0.9rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--green);
  background: #dcfce7;
  border: 1px solid var(--green-border);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.2s;
  user-select: none;
}
.answer-btn:hover {
  background: #bbf7d0;
  color: #15803d;
}
.answer-btn.answer-shown {
  background: #fef2f2;
  border-color: #fca5a5;
  color: #dc2626;
}
.answer-btn.answer-shown:hover {
  background: #fee2e2;
}

.exercise-answer {
  display: none;
  margin-top: 0.75rem;
  padding: 0.75rem 1rem;
  background: #f0fdf4;
  border-left: 3px solid var(--green);
  border-radius: 0 6px 6px 0;
  font-size: 0.9rem;
  line-height: 1.9;
  animation: fadeIn 0.25s ease;
}
.exercise-answer strong:first-child {
  color: var(--green);
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}

.toggle-all-wrapper {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}
.toggle-all-btn {
  padding: 0.4rem 1.2rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: white;
  background: var(--green);
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}
.toggle-all-btn:hover {
  background: #16a34a;
}

.difficulty-badge {
  display: inline-block;
  padding: 0.1rem 0.5rem;
  font-size: 0.72rem;
  font-weight: 600;
  border-radius: 10px;
  margin-left: 0.5rem;
}
.difficulty-badge.easy { background: #dcfce7; color: #15803d; }
.difficulty-badge.medium { background: #fef3c7; color: #b45309; }
.difficulty-badge.hard { background: #fee2e2; color: #dc2626; }

/* ── 学习提示区域 ── */
.learn-tip {
  margin: 0.75rem 0;
  padding: 0.75rem 1rem;
  border-left: 3px solid var(--orange);
  background: #fffbeb;
  border-radius: 0 6px 6px 0;
}
.learn-tip strong { color: #b45309; }

/* ── 首页卡片 ────────────────────────────── */

.home-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin: 1.5rem 0;
}
.home-card {
  border-radius: var(--radius-lg);
  padding: 1.25rem;
  border: 1px solid var(--border);
  transition: transform 0.2s, box-shadow 0.2s;
  cursor: default;
}
.home-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--card-shadow-hover);
}
.home-card-icon { font-size: 1.8rem; margin-bottom: 0.25rem; }
.home-card h3 { margin: 0.25rem 0; font-size: 1.05rem; }
.home-card p { font-size: 0.8rem; color: var(--text-muted); margin: 0.25rem 0; }
.home-card a {
  display: inline-block;
  margin-top: 0.5rem;
  font-size: 0.82rem;
  color: var(--primary);
  text-decoration: none;
  font-weight: 500;
}
.home-card a:hover { text-decoration: underline; }

.progress-bar {
  height: 6px;
  background: var(--border);
  border-radius: 3px;
  margin: 0.5rem 0;
  overflow: hidden;
}
.progress-fill {
  height: 100%;
  background: var(--green);
  border-radius: 3px;
  transition: width 0.5s;
}
.progress-label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

/* ── 学习路径 ── */
.path-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
}
.path-card {
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.25rem;
  transition: box-shadow 0.2s;
  background: var(--bg);
}
.path-card:hover { box-shadow: var(--card-shadow-hover); }
.path-badge {
  display: inline-block;
  color: white;
  padding: 0.15rem 0.6rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}
.path-card h4 { margin: 0.5rem 0; font-size: 1.05rem; }
.path-card a {
  display: inline-block;
  margin-top: 0.5rem;
  font-size: 0.82rem;
  color: var(--primary);
  text-decoration: none;
  font-weight: 500;
}
.path-steps {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.25rem;
  margin: 0.5rem 0;
  font-size: 0.85rem;
}
.step {
  background: var(--bg-secondary);
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  border: 1px solid var(--border);
}
.step-arrow { color: var(--text-muted); font-size: 0.9rem; }

/* ── 统计 ── */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
}
.stat-card {
  text-align: center;
  padding: 1.25rem;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border);
  background: var(--bg);
  transition: transform 0.2s;
}
.stat-card:hover { transform: translateY(-2px); }
.stat-number {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--primary);
}
.stat-label {
  font-size: 0.82rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

/* ── 页脚 ── */
.footer {
  margin-top: 3rem; padding: 1.5rem 0;
  border-top: 1px solid var(--border);
  text-align: center; font-size: 0.8rem; color: var(--text-muted);
}

/* ── 响应式 ── */
@media (max-width: 768px) {
  .sidebar { position: fixed; z-index: 100; transform: translateX(-100%); transition: transform 0.2s; }
  .sidebar.open { transform: translateX(0); }
  .main-content { padding: 1rem; }
  .menu-toggle { display: block; position: fixed; top: 0.5rem; left: 0.5rem; z-index: 200; background: white; border: 1px solid var(--border); border-radius: 6px; padding: 0.4rem 0.7rem; font-size: 1.2rem; cursor: pointer; }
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
        elif re.match(r'^\d+[\.\、] ', line):
            html.append(f'<li>{markup_inline(re.sub(r"^\d+[\.\、] ", "", line))}</li>')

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


def render_sidebar(nav, current_file=''):
    html = ''
    for section in nav:
        html += f'<div class="sidebar-section">'
        html += f'<div class="section-title">{section["title"]}</div>'
        html += '<div class="section-items">'
        for child in section['children']:
            cls = 'active' if child['file'] == current_file else ''
            html += f'<a class="sidebar-link {cls}" href="/{child["file"]}.html">{child["title"]}</a>'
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
    
    # 首页内容
    home_content = '''
<h1>📐 数学知识库</h1>
<p style="font-size:1.1rem;color:var(--text-muted);margin-bottom:1.5rem;">从小学到大学 · 系统性数学学习平台 · 沪教版教材体系</p>

<div class="home-cards">
    <div class="home-card" style="background:linear-gradient(135deg,#f0fdf4,#dcfce7);">
        <div class="home-card-icon">🏫</div>
        <h3>小学数学</h3>
        <p>沪教版五四制 5年9册</p>
        <div class="progress-bar"><div class="progress-fill" style="width:100%"></div></div>
        <span class="progress-label">9/9 全部完成</span>
        <a href="/小学/五年级上册-知识点.html">继续学习 →</a>
    </div>
    <div class="home-card" style="background:linear-gradient(135deg,#eff6ff,#dbeafe);">
        <div class="home-card-icon">🏛️</div>
        <h3>初中数学</h3>
        <p>沪教版五四制 4年8册</p>
        <div class="progress-bar"><div class="progress-fill" style="width:100%"></div></div>
        <span class="progress-label">8/8 全部完成</span>
        <a href="/初中/六年级上册-知识点.html">开始学习 →</a>
    </div>
    <div class="home-card" style="background:linear-gradient(135deg,#faf5ff,#f3e8ff);">
        <div class="home-card-icon">🎓</div>
        <h3>高中数学</h3>
        <p>人教A版 7册</p>
        <div class="progress-bar"><div class="progress-fill" style="width:100%"></div></div>
        <span class="progress-label">7/7 全部完成</span>
        <a href="/高中/必修第一册-知识点.html">开始学习 →</a>
    </div>
    <div class="home-card" style="background:linear-gradient(135deg,#fefce8,#fef9c3);">
        <div class="home-card-icon">📚</div>
        <h3>大学数学</h3>
        <p>8门核心课程</p>
        <div class="progress-bar"><div class="progress-fill" style="width:100%"></div></div>
        <span class="progress-label">8/8 全部完成</span>
        <a href="/大学/高等数学（上）-知识点.html">开始学习 →</a>
    </div>
</div>

<h2 style="margin-top:2.5rem;">🎯 闺女专属 · 暑假学习路径</h2>
<div class="path-cards">
    <div class="path-card">
        <span class="path-badge" style="background:#22c55e;">优先</span>
        <h4>五年级预习</h4>
        <div class="path-steps">
            <span class="step">小数乘除法</span>
            <span class="step-arrow">→</span>
            <span class="step">简易方程</span>
            <span class="step-arrow">→</span>
            <span class="step">几何面积</span>
        </div>
        <a href="/小学/五年级上册-知识点.html">开始预习 →</a>
    </div>
    <div class="path-card">
        <span class="path-badge" style="background:#3b82f6;">复习</span>
        <h4>四年级巩固</h4>
        <div class="path-steps">
            <span class="step">小数意义</span>
            <span class="step-arrow">→</span>
            <span class="step">基础运算</span>
            <span class="step-arrow">→</span>
            <span class="step">综合练习</span>
        </div>
        <a href="/小学/四年级上下册-知识点.html">开始复习 →</a>
    </div>
</div>

<h2 style="margin-top:2.5rem;">📊 学习统计</h2>
<div class="stats-grid">
    <div class="stat-card"><div class="stat-number">32</div><div class="stat-label">已完成的册数</div></div>
    <div class="stat-card"><div class="stat-number">1,600+</div><div class="stat-label">配套练习题</div></div>
    <div class="stat-card"><div class="stat-number">🎯</div><div class="stat-label">交互式答题</div></div>
    <div class="stat-card"><div class="stat-number">📖</div><div class="stat-label">完整知识点讲解</div></div>
</div>
'''
    
    # 写入首页
    page = (TEMPLATES['base']
            .replace('__TITLE__', '首页')
            .replace('__SIDEBAR__', render_sidebar(nav, ''))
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
                    .replace('__SIDEBAR__', render_sidebar(nav, file_key))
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
