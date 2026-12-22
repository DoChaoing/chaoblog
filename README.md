# Chao Lab

智能体工程、AI 系统架构、检索与知识工程、大模型推理。[首页](https://dochaoing.github.io/) · [交互实验室](https://dochaoing.github.io/lab/) · [订阅](https://dochaoing.github.io/atom.xml)

LAB 001–003 使用 [chao-lab](https://github.com/DoChaoing/chao-lab) 和 [agent-recovery](https://github.com/DoChaoing/agent-recovery) 的快照。LAB 004–007 在浏览器中计算，前两项用 Python 实际运行的记录校验。站点可离线构建，无需模型密钥。

## 开发

```bash
pnpm install
pnpm server
```

本地服务默认运行在 `http://localhost:4000`。

## 常用命令

```bash
pnpm build    # 生成静态站点到 public/
pnpm clean    # 删除本地构建产物
pnpm deploy   # 部署到 _config.yml 中配置的远程仓库
```

## 内容与配置

- `source/start/`：新读者入口与目标分流。
- `source/_data/tracks.yml`：四个专题、阅读顺序和挑战。文章链接使用 Hexo slug。
- `source/series/`：专题路线；`source/lab/`：交互实验室和可下载材料。
- `source/lab/files/bench.js`：浏览器与 Node 测试共用的计算函数。主题 `play.js` 管理参数与本机进度。
- 交互文章在 Front Matter 指定 `track`，在正文插入一次 `<!-- bench -->`，Atom 中保留静态对照表。
- `source/projects/`：项目进度、验证证据与复盘入口。
- `source/_data/retry.json`、`source/lab/files/` 和 `source/_posts/lab-001-agent-retry.md`：实验数据、源码和报告，由实验仓库导出。
- `source/subscribe/`：Atom 订阅说明。
- `source/_posts/`：已经发布的技术文章。
- `source/`：其他独立页面与站点图片。
- `_config.yml`：Hexo 与部署配置。
- `_config.cyberpunk2077.yml`：Cyberpunk 2077 主题的站点覆盖配置。
- `themes/cyberpunk2077/`：当前唯一保留并启用的主题。
- `scaffolds/`：文章、页面与草稿的 Front Matter 模板。

`public/`、`.deploy_git/` 和 `db.json` 均为本地生成文件，不纳入版本控制。

## 网页字体

站点直接加载 `themes/cyberpunk2077/source/fonts/` 下的 WOFF2 文件。导航使用 Orbitron，标题使用得意黑和调整过宽度与倾角的 Oxanium，正文使用 Noto Sans SC 与 Oxanium，代码使用 JetBrains Mono。各字体的 SIL 开源字体许可证随文件分发。

中文字体按站点内容提取字形。添加新字后可在构建前联网运行 `uv run tools/fonts.py`，脚本会校验上游文件并重新生成字库。未收录的字符由系统字体补全；日常构建和阅读无需访问外部字体服务。

## 发布前检查

```bash
pnpm build
node tests/bench.cjs
python3 tests/check_site.py
```

用 [uv](https://docs.astral.sh/uv/) 和 Python 3.12 重新采集记录（首次运行会安装依赖，无需外部模型）：

```bash
uv run --python 3.12 source/lab/files/steps.py > steps-observed.json
uv run --python 3.12 source/lab/files/retries.py > retries-observed.json
uv run --python 3.12 source/lab/files/kv_check.py
```

按解析后的 JSON 比较 `*-observed.json` 与 `source/lab/files/` 下的同名基线。用例中的模型输出、HTTP 响应、语料和数值张量都是受控输入。

本机已安装 Chrome 且 `pnpm server` 启动后，可运行 `uv run --no-project --with playwright python tests/browser.py http://localhost:4000` 检查挑战、进度、分享、归档搜索及窄屏布局。

确认生成成功后，再执行 `pnpm deploy`。
