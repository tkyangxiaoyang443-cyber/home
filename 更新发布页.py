# -*- coding: utf-8 -*-
"""地址发布页生成器：addresses.json（唯一数据源）→ index.html。

用法：改好 addresses.json 后运行  python 更新发布页.py
      然后 git add -A && git commit -m "更新地址" && git push
      （所有镜像平台监听同一仓库，push 一次全部自动更新）

设计约束（详见 README）：
- 页面零外部依赖：CSS/JS 全内联，不引任何 CDN 资源；
- 不依赖 JS：地址列表直接渲染成静态 HTML，JS 只做探活标记和复制按钮；
- 地址内联进 HTML 而非运行时 fetch json——避免 CDN 缓存让用户在
  换地址的关键时刻看到旧数据；addresses.json 只作为对外数据接口
  （压缩包内启动器、主站页脚共用同一 schema）。
"""

from __future__ import annotations

import json
import os
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "addresses.json")
OUT = os.path.join(ROOT, "index.html")
LAUNCHER_OUT = os.path.join(ROOT, "启动器.html")   # 塞进压缩包的离线跳转页

TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__SITE_NAME__ · 官方地址发布页</title>
<meta name="description" content="__SITE_NAME__ 官方地址发布页：最新地址与备用入口，请收藏本页。">
<link rel="icon" href="favicon.ico">
<style>
  :root{
    --bg:#f6f7f9; --card:#ffffff; --fg:#1c2430; --muted:#67707e;
    --accent:#2563eb; --accent-fg:#ffffff; --line:#e4e7ec;
    --ok:#16a34a; --unknown:#b45309; --warn-bg:#fff7ed; --warn-line:#fed7aa;
  }
  @media (prefers-color-scheme: dark){
    :root{
      --bg:#10151d; --card:#1a212c; --fg:#e7ecf3; --muted:#8b95a3;
      --accent:#3b82f6; --accent-fg:#ffffff; --line:#2a3342;
      --ok:#4ade80; --unknown:#fbbf24; --warn-bg:#2a2118; --warn-line:#5c4326;
    }
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--fg);
       font:16px/1.7 system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
       display:flex;justify-content:center;padding:32px 16px}
  main{width:100%;max-width:560px}
  h1{font-size:26px;letter-spacing:.5px;text-align:center}
  .tagline{text-align:center;color:var(--muted);margin:6px 0 2px}
  .updated{text-align:center;color:var(--muted);font-size:13px;margin-bottom:22px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:12px;
        padding:18px 20px;margin-bottom:16px}
  .card h2{font-size:14px;color:var(--muted);font-weight:600;margin-bottom:12px;
           letter-spacing:1px}
  .big-btn{display:block;text-align:center;background:var(--accent);
           color:var(--accent-fg);text-decoration:none;font-size:18px;
           font-weight:700;padding:14px;border-radius:10px}
  .big-btn:active{opacity:.85}
  .primary-url{text-align:center;color:var(--muted);font-size:13px;margin-top:8px;
               word-break:break-all}
  ul{list-style:none}
  li{display:flex;align-items:center;gap:8px;padding:9px 0;
     border-bottom:1px solid var(--line);word-break:break-all}
  li:last-child{border-bottom:none}
  li a{color:var(--fg);text-decoration:none;flex:1;font-size:15px}
  li a:hover{color:var(--accent)}
  .dot{width:8px;height:8px;border-radius:50%;background:var(--muted);flex:none}
  .dot.ok{background:var(--ok)}
  .dot.unknown{background:var(--unknown)}
  .st{font-size:12px;color:var(--muted);flex:none;min-width:52px;text-align:right}
  .copy{flex:none;border:1px solid var(--line);background:transparent;
        color:var(--muted);border-radius:6px;font-size:12px;padding:3px 10px;
        cursor:pointer}
  .copy:hover{color:var(--accent);border-color:var(--accent)}
  .tg a{color:var(--accent);font-weight:600;text-decoration:none;font-size:16px}
  .warn{background:var(--warn-bg);border:1px solid var(--warn-line);
        border-radius:12px;padding:14px 16px;font-size:14px;color:var(--fg)}
  footer{text-align:center;color:var(--muted);font-size:12px;margin-top:20px}
</style>
</head>
<body>
<main>
  <h1>__SITE_NAME__</h1>
  <p class="tagline">官方地址发布页 · 请收藏本页（Ctrl+D / 手机加入书签）</p>
  <p class="updated">最后更新：__UPDATED__</p>

  <div class="card">
    <a class="big-btn" href="__PRIMARY__">进入主站</a>
    <p class="primary-url" id="primary-line"><span class="dot" data-url="__PRIMARY__"></span>
      __PRIMARY__ <span class="st" data-url="__PRIMARY__"></span></p>
  </div>

  <div class="card">
    <h2>备用地址（主站打不开时依次尝试）</h2>
    <ul>__BACKUP_ITEMS__</ul>
  </div>

  <div class="card">
    <h2>本页镜像（收藏任意一个即可）</h2>
    <ul>__MIRROR_ITEMS__</ul>
  </div>

__TG_BLOCK__
  <p class="warn">⚠️ 防假冒声明：本站全部地址以本页为准，本页未列出的域名一律与我们无关，
     谨防钓鱼仿冒。地址变更会第一时间更新本页。</p>

  <footer>本页无统计、无 Cookie、不加载任何第三方资源</footer>
</main>

<script type="application/json" id="addr-data">__ADDR_JSON__</script>
<script>
/* 增强层：探活标记 + 复制按钮。JS 被禁用时以上静态内容完整可用。 */
(function(){
  "use strict";
  /* 图片探针：探各地址根目录的 favicon.ico——file:// 与跨域环境都可用。
     onerror 可能只是对方缺 favicon，所以措辞用「无法确认」而非「离线」。 */
  function probe(url, cb){
    var img = new Image(), done = false;
    var t = setTimeout(function(){ if(!done){ done = true; cb(false); } }, 6000);
    img.onload = function(){ if(!done){ done = true; clearTimeout(t); cb(true); } };
    img.onerror = function(){ if(!done){ done = true; clearTimeout(t); cb(false); } };
    img.src = url.replace(/\\/+$/, "") + "/favicon.ico?_=" + Date.now();
  }
  var dots = document.querySelectorAll(".dot[data-url]");
  var sts  = document.querySelectorAll(".st[data-url]");
  function mark(url, ok){
    dots.forEach(function(d){ if(d.dataset.url === url) d.className = "dot " + (ok ? "ok" : "unknown"); });
    sts.forEach(function(s){ if(s.dataset.url === url) s.textContent = ok ? "✓ 可用" : "无法确认"; });
  }
  var seen = {};
  dots.forEach(function(d){
    var u = d.dataset.url;
    if(seen[u]) return; seen[u] = 1;
    try{ if(new URL(u).origin === location.origin) { mark(u, true); return; } }catch(e){}
    probe(u, function(ok){ mark(u, ok); });
  });
  /* 复制按钮 */
  document.querySelectorAll(".copy").forEach(function(btn){
    btn.addEventListener("click", function(){
      var text = btn.dataset.url, done = function(){
        btn.textContent = "已复制"; setTimeout(function(){ btn.textContent = "复制"; }, 1500);
      };
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(done, function(){ fallback(); });
      } else { fallback(); }
      function fallback(){
        var ta = document.createElement("textarea");
        ta.value = text; document.body.appendChild(ta); ta.select();
        try{ document.execCommand("copy"); done(); }catch(e){}
        document.body.removeChild(ta);
      }
    });
  });
})();
</script>
</body>
</html>
"""

ITEM_T = ('<li><span class="dot" data-url="{u}"></span>'
          '<a href="{u}" rel="noopener">{u}</a>'
          '<span class="st" data-url="{u}"></span>'
          '<button class="copy" data-url="{u}">复制</button></li>')

# TG 元素保留：addresses.json 的 tg 字段留空 = 整块隐藏，填回链接即恢复
TG_BLOCK_T = """  <div class="card tg">
    <h2>防失联频道</h2>
    <a href="{tg}">✈️ Telegram：{tg}</a>
  </div>
"""

# ==================== 压缩包内离线启动器 ====================
# 用户解压后双击 → JS 用 favicon 图片探针按顺序探发布页镜像 → 跳到活着的那个；
# 全挂 / JS 被禁 → 显示地址明文兜底（默认可见，JS 只在探测期间临时隐藏）。
# 跳「发布页」而非主站：发布页域名是永久锚点，主站会轮换，跳发布页才能拿到当前主站地址。
LAUNCHER_ITEM_T = ('<li><a href="{u}" rel="noopener">{u}</a>'
                   '<button class="copy" data-url="{u}">复制</button></li>')

LAUNCHER_TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__SITE_NAME__ · 入口</title>
<style>
  :root{
    --bg:#f6f7f9; --card:#ffffff; --fg:#1c2430; --muted:#67707e;
    --accent:#2563eb; --line:#e4e7ec; --warn-bg:#fff7ed; --warn-line:#fed7aa;
  }
  @media (prefers-color-scheme: dark){
    :root{
      --bg:#10151d; --card:#1a212c; --fg:#e7ecf3; --muted:#8b95a3;
      --accent:#3b82f6; --line:#2a3342; --warn-bg:#2a2118; --warn-line:#5c4326;
    }
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--fg);
       font:16px/1.7 system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
       display:flex;justify-content:center;padding:32px 16px}
  main{width:100%;max-width:560px}
  h1{font-size:26px;letter-spacing:.5px;text-align:center;margin-bottom:16px}
  #status{text-align:center;color:var(--muted);padding:24px 0;font-size:15px}
  .spin{display:inline-block;width:16px;height:16px;margin-right:8px;vertical-align:-3px;
        border:2px solid var(--muted);border-top-color:transparent;border-radius:50%;
        animation:sp .8s linear infinite}
  @keyframes sp{to{transform:rotate(360deg)}}
  .lead{color:var(--muted);font-size:14px;margin-bottom:14px;text-align:center}
  .card{background:var(--card);border:1px solid var(--line);border-radius:12px;
        padding:16px 18px;margin-bottom:14px}
  .card h2{font-size:13px;color:var(--muted);font-weight:600;margin-bottom:10px;
           letter-spacing:1px}
  ul{list-style:none}
  li{display:flex;align-items:center;gap:8px;padding:9px 0;
     border-bottom:1px solid var(--line);word-break:break-all}
  li:last-child{border-bottom:none}
  li a{color:var(--accent);text-decoration:none;flex:1;font-size:15px;font-weight:600}
  .copy{flex:none;border:1px solid var(--line);background:transparent;
        color:var(--muted);border-radius:6px;font-size:12px;padding:3px 10px;cursor:pointer}
  .copy:hover{color:var(--accent);border-color:var(--accent)}
  .warn{background:var(--warn-bg);border:1px solid var(--warn-line);
        border-radius:10px;padding:12px 14px;font-size:13px;color:var(--fg)}
  footer{text-align:center;color:var(--muted);font-size:12px;margin-top:18px}
</style>
</head>
<body>
<main>
  <h1>__SITE_NAME__</h1>
  <p id="status" style="display:none"><span class="spin"></span>正在为你查找可用入口，请稍候…</p>
  <div id="manual">
    <p class="lead">打开下面任一地址即可进入（推荐前面的官方发布页）</p>
    <div class="card">
      <h2>官方地址发布页（永久入口）</h2>
      <ul>__MIRROR_ITEMS__</ul>
    </div>
    <div class="card">
      <h2>主站地址（备选）</h2>
      <ul>__SITE_ITEMS__</ul>
    </div>
    <p class="warn">⚠️ 认准以上地址，本列表以外的域名一律与我们无关，谨防仿冒。</p>
  </div>
  <footer>本文件随资源附带，方便你日后找回本站 · 无统计、不联网上报</footer>
</main>

<script type="application/json" id="data">__DATA_JSON__</script>
<script>
(function(){
  "use strict";
  var data = {}; try{ data = JSON.parse(document.getElementById("data").textContent); }catch(e){}
  var mirrors = data.nav_mirrors || [];
  var statusEl = document.getElementById("status"), manualEl = document.getElementById("manual");
  var jumped = false;
  /* JS 可用：先进入"查找中"，探测失败再把明文列表放出来。JS 被禁则列表本就可见。 */
  if(mirrors.length){ statusEl.style.display = ""; manualEl.style.display = "none"; }
  function showManual(){ if(jumped) return; statusEl.style.display="none"; manualEl.style.display=""; }
  /* favicon 图片探针：file:// 与跨域都可用；按顺序试，先活的先跳（优先靠前的镜像）。 */
  function tryNext(i){
    if(jumped) return;
    if(i >= mirrors.length){ showManual(); return; }
    var url = mirrors[i], img = new Image(), done = false;
    var t = setTimeout(function(){ if(!done){ done=true; tryNext(i+1); } }, 4500);
    img.onload  = function(){ if(!done){ done=true; clearTimeout(t); jumped=true; location.href=url; } };
    img.onerror = function(){ if(!done){ done=true; clearTimeout(t); tryNext(i+1); } };
    img.src = url.replace(/\\/+$/, "") + "/favicon.ico?_=" + Date.now();
  }
  tryNext(0);
  /* 复制按钮 */
  document.querySelectorAll(".copy").forEach(function(btn){
    btn.addEventListener("click", function(){
      var text = btn.dataset.url, ok = function(){
        btn.textContent = "已复制"; setTimeout(function(){ btn.textContent = "复制"; }, 1500);
      };
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(ok, fb);
      } else { fb(); }
      function fb(){
        var ta = document.createElement("textarea");
        ta.value = text; document.body.appendChild(ta); ta.select();
        try{ document.execCommand("copy"); ok(); }catch(e){}
        document.body.removeChild(ta);
      }
    });
  });
})();
</script>
</body>
</html>
"""


def main() -> None:
    with open(DATA, "r", encoding="utf-8") as f:
        d = json.load(f)

    d["updated"] = time.strftime("%Y-%m-%d")
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")

    tg = str(d.get("tg") or "").strip()
    html = (TEMPLATE
            .replace("__SITE_NAME__", d["site_name"])
            .replace("__PRIMARY__", d["primary"])
            .replace("__UPDATED__", d["updated"])
            .replace("__TG_BLOCK__", TG_BLOCK_T.format(tg=tg) if tg else "")
            .replace("__BACKUP_ITEMS__",
                     "\n".join(ITEM_T.format(u=u) for u in d["backups"]))
            .replace("__MIRROR_ITEMS__",
                     "\n".join(ITEM_T.format(u=u) for u in d["nav_mirrors"]))
            .replace("__ADDR_JSON__", json.dumps(d, ensure_ascii=False)))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)

    # ---- 压缩包内启动器：跳发布页镜像，兜底列主站地址 ----
    site_addrs = [d["primary"], *d["backups"]]
    launcher = (LAUNCHER_TEMPLATE
                .replace("__SITE_NAME__", d["site_name"])
                .replace("__MIRROR_ITEMS__",
                         "\n".join(LAUNCHER_ITEM_T.format(u=u) for u in d["nav_mirrors"]))
                .replace("__SITE_ITEMS__",
                         "\n".join(LAUNCHER_ITEM_T.format(u=u) for u in site_addrs))
                .replace("__DATA_JSON__", json.dumps(d, ensure_ascii=False)))
    with open(LAUNCHER_OUT, "w", encoding="utf-8") as f:
        f.write(launcher)

    n = 1 + len(d["backups"]) + len(d["nav_mirrors"])
    print(f"已生成 index.html：站名「{d['site_name']}」，共 {n} 个地址，"
          f"更新时间 {d['updated']}")
    print(f"已生成 启动器.html：跳发布页镜像 {len(d['nav_mirrors'])} 个、兜底主站 {len(site_addrs)} 个")
    print("下一步：git add -A && git commit -m \"更新地址\" && git push")


if __name__ == "__main__":
    main()
