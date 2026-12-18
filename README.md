# Chao Lab

用可复现的实验研究 Agent 和分布式系统的故障恢复。[首页](https://dochaoing.github.io/) · [订阅](https://dochaoing.github.io/atom.xml)

首页的四种建单策略展示 Python 实验生成的结果快照。运行实验和导出快照的步骤见同级 `chao-lab` 仓库的 README。博客仓库自带完整快照，可独立构建，不需要连接外部模型。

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
- `source/series/`：AI 工程入门、RAG、Agent 和推理部署专题。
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

## 发布前检查

```bash
pnpm build
```

确认生成成功后，再执行 `pnpm deploy`。
