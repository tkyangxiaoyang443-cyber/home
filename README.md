# 地址发布页

资源站的官方地址发布页：一个干净的静态单页，只放「当前地址 + 备用地址 + TG 入口」，
不含任何资源内容。它是整个防失联体系的锚点——主站域名可以当耗材轮换，
本页的域名和镜像不能死。

## 文件

| 文件 | 作用 |
|------|------|
| `addresses.json` | **唯一数据源**（站名/主站/备用/镜像/TG）。启动器、主站页脚共用此 schema |
| `更新发布页.py` | 读 json 生成 `index.html`（地址内联进 HTML，避免 CDN 缓存 json 的坑） |
| `index.html` | 生成产物，就是整个网站（CSS/JS 全内联，零外部请求，JS 关闭也完整可用） |
| `favicon.ico` | 站标，同时是探活接口：页面 JS 和压缩包内启动器都用图片探针探它 |

## 日常更新地址（应急流程，务必先演练一次）

1. 编辑 `addresses.json`（换 primary / 增删 backups）
2. `python 更新发布页.py`
3. `git add -A && git commit -m "更新地址" && git push`
4. 所有镜像平台监听同一仓库，push 后几分钟内全部自动更新

注：`tg` 字段留空 = 页面隐藏 TG 整块（当前策略：不引流 TG）；填回链接即恢复。

## 部署（一仓库多镜像）

先推到 GitHub（**公开仓库**，GitHub Pages 免费版要求；仓库名取中性的，如 `nav-page`）：

```
git remote add origin https://github.com/<你>/<中性仓库名>.git
git push -u origin master
```

- **Cloudflare Pages**（主镜像，绑发布页专用域名）：Pages → 创建项目 → 连接此仓库 →
  构建命令留空、输出目录 `/`。⚠️ 建议与主站用**不同的 CF 账号**，避免账号级连坐。
- **GitHub Pages**（墙外兜底）：仓库 Settings → Pages → Deploy from branch → master `/`。
- **Netlify / Vercel**（可选第三镜像）：同样连仓库，无构建命令。

部署完把各镜像地址填回 `addresses.json` 的 `nav_mirrors`，重新生成推送一次。

## 铁律（雷点清单）

1. **页面永远不出现资源关键词/链接/截图**——洁净度是本页的生命线；
2. **发布页域名独立**：不用主站的子域名，最好连注册商都分开；**开自动续费**；
3. 托管账号与主站分散，至少一个镜像在 CF 体系之外；
4. 零外部依赖：不引任何 CDN 的 JS/CSS/字体；
5. 地址必须内联在 HTML（本仓库的生成器已保证），不要改成运行时 fetch；
6. 主站每个页面页脚放本页链接；主站根目录也要放 `favicon.ico`（探活接口）；
7. 站名定稿后取一个搜索结果独一无二的词，允许收录——「搜站名」是最后的找回渠道。

## 待办

- [x] 买域名并填入 json（发布页 534752.xyz / 主站 4273589.xyz / 备用 3298475、2975892.xyz）
- [x] 主站页脚加本页链接、根目录放 favicon.ico
- [ ] 定站名（改 `addresses.json` 的 `site_name`）
- [ ] 推 GitHub、接 CF Pages / GitHub Pages 镜像
- [ ] 演练一次完整换地址流程
- 暂缓：TG 不引流（元素保留，`tg` 字段填回即恢复）
