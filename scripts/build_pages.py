#!/usr/bin/env python3
"""Generate GitHub Pages site from README.md"""

import re
from pathlib import Path

def extract_title(readme: str) -> str:
    m = re.search(r'^#\s+(.+)$', readme, re.MULTILINE)
    return m.group(1).strip() if m else 'Model Router'

def extract_desc(readme: str) -> str:
    m = re.search(r'^>\s+(.+)$', readme, re.MULTILINE)
    return m.group(1).strip() if m else 'OpenAI 兼容 API 代理——根据规则自动将请求路由到不同后端模型。'

def escape_html(s: str) -> str:
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;')

def main():
    readme = Path('README.md').read_text(encoding='utf-8')
    title = escape_html(extract_title(readme))
    desc = escape_html(extract_desc(readme))

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{desc}">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #0d1117;
      --fg: #e6edf3;
      --muted: #8b949e;
      --accent: #58a6ff;
      --accent-hover: #79c0ff;
      --card: #161b22;
      --border: #30363d;
      --success: #3fb950;
      --warning: #d29922;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Inter', system-ui, sans-serif;
      background: var(--bg);
      color: var(--fg);
      line-height: 1.6;
      min-height: 100vh;
    }}
    .hero {{
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 2rem;
      text-align: center;
      position: relative;
      overflow: hidden;
    }}
    .hero::before {{
      content: '';
      position: absolute;
      inset: 0;
      background: 
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(88, 166, 255, 0.15), transparent),
        radial-gradient(ellipse 60% 40% at 80% 100%, rgba(63, 185, 80, 0.1), transparent);
      pointer-events: none;
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.5rem 1rem;
      background: rgba(88, 166, 255, 0.1);
      border: 1px solid rgba(88, 166, 255, 0.3);
      border-radius: 999px;
      font-size: 0.875rem;
      font-weight: 500;
      color: var(--accent);
      margin-bottom: 1.5rem;
      font-family: 'JetBrains Mono', monospace;
    }}
    .badge svg {{ width: 14px; height: 14px; }}
    h1 {{
      font-size: clamp(2.5rem, 6vw, 4rem);
      font-weight: 700;
      letter-spacing: -0.02em;
      margin-bottom: 1rem;
      background: linear-gradient(135deg, var(--fg) 0%, var(--accent) 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }}
    .subtitle {{
      font-size: clamp(1.1rem, 2.5vw, 1.375rem);
      color: var(--muted);
      max-width: 60ch;
      margin-bottom: 2.5rem;
      font-weight: 400;
    }}
    .cta-group {{
      display: flex;
      flex-wrap: wrap;
      gap: 1rem;
      justify-content: center;
      margin-bottom: 3rem;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.875rem 1.75rem;
      border-radius: 8px;
      font-size: 1rem;
      font-weight: 600;
      text-decoration: none;
      transition: all 0.2s ease;
      font-family: 'Inter', system-ui, sans-serif;
    }}
    .btn-primary {{
      background: var(--accent);
      color: var(--bg);
      border: none;
    }}
    .btn-primary:hover {{
      background: var(--accent-hover);
      transform: translateY(-2px);
      box-shadow: 0 8px 24px rgba(88, 166, 255, 0.3);
    }}
    .btn-secondary {{
      background: transparent;
      color: var(--fg);
      border: 1px solid var(--border);
    }}
    .btn-secondary:hover {{
      background: var(--card);
      border-color: var(--accent);
      color: var(--accent);
    }}
    .features {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 1.5rem;
      max-width: 900px;
      width: 100%;
      margin-top: 2rem;
    }}
    .feature-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.5rem;
      transition: all 0.2s ease;
    }}
    .feature-card:hover {{
      border-color: var(--accent);
      transform: translateY(-4px);
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.3);
    }}
    .feature-icon {{
      width: 40px;
      height: 40px;
      background: rgba(88, 166, 255, 0.1);
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 1rem;
      color: var(--accent);
    }}
    .feature-icon svg {{ width: 20px; height: 20px; }}
    .feature-title {{
      font-size: 1.1rem;
      font-weight: 600;
      margin-bottom: 0.5rem;
    }}
    .feature-desc {{
      color: var(--muted);
      font-size: 0.9375rem;
    }}
    .footer {{
      margin-top: 3rem;
      padding-top: 2rem;
      border-top: 1px solid var(--border);
      color: var(--muted);
      font-size: 0.875rem;
    }}
    .footer a {{ color: var(--accent); text-decoration: none; }}
    .footer a:hover {{ text-decoration: underline; }}
    @media (max-width: 640px) {{
      .hero {{ padding: 1.5rem; }}
      .features {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <main class="hero">
    <div class="badge">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
      </svg>
      Model Router — 多模型路由代理
    </div>
    <h1>{title}</h1>
    <p class="subtitle">{desc}</p>
    <div class="cta-group">
      <a class="btn btn-primary" href="https://github.com/wholegale39/model-router">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>
        GitHub 仓库
      </a>
      <a class="btn btn-secondary" href="https://github.com/wholegale39/model-router/pkgs/container/model-router">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>
        Docker 镜像
      </a>
    </div>
    <div class="features">
      <article class="feature-card">
        <div class="feature-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
        </div>
        <h3 class="feature-title">透明路由</h3>
        <p class="feature-desc">Agent 只认 localhost:8771，路由器根据规则自动分发到 DeepSeek、OpenAI、OpenRouter 等后端</p>
      </article>
      <article class="feature-card">
        <div class="feature-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
        </div>
        <h3 class="feature-title">自动 Fallback</h3>
        <p class="feature-desc">后端失败自动重试指数退避，不可用时自动切换到备用模型，保证调用不中断</p>
      </article>
      <article class="feature-card">
        <div class="feature-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
        </div>
        <h3 class="feature-title">成本统计</h3>
        <p class="feature-desc">按模型统计 token 消耗与美元成本，账目清晰可查，支持预算控制</p>
      </article>
    </div>
    <footer class="footer">
      <p>MIT Licensed | <a href="https://github.com/wholegale39/model-router">查看源码</a> | <a href="https://github.com/wholegale39/model-router/issues">反馈问题</a></p>
    </footer>
  </main>
</body>
</html>'''

    Path('_site').mkdir(exist_ok=True)
    Path('_site/index.html').write_text(html, encoding='utf-8')
    print('Generated _site/index.html')

if __name__ == '__main__':
    main()