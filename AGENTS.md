# AGENTS.md — Stock AI

当前基线版本：`v1.0.0`（2026-12-27）


---
## GitHub 版本管理与自动上传约定

本项目已纳入 Git 版本管理，对应 GitHub 仓库 `Chandler1990/stock_ai`（Public（历史已有仓库））。

**每次完成任何代码/文档修改后，必须依次执行：**

1. 更新 `VERSION.md`「版本历史」表，按语义化版本递增（修复→修订号、功能→次版本、不兼容变更→主版本），写明日期与变更摘要；
2. 检查待提交文件：`git status`，确认无 `.env`、`config.json`、口令、Token、手机号、内网地址、日志、缓存、二进制产物；
3. 提交：`git add -A && git commit -m "<type>: <简要说明>"`；
4. 打标签：`git tag <新版本号>`（仅当版本号递增时）；
5. 上传 GitHub：`git push origin main`（首次若未配置远端：`git remote add origin https://github.com/Chandler1990/stock_ai.git`），有新标签时同时 `git push origin --tags`。

**安全红线**：禁止把 NAS 密码、API Key、AccessKey、Token 等敏感信息写入任何被 Git 跟踪的文件；需配置时通过环境变量或 `.gitignore` 中的本地文件注入。

---

## 会话落盘记录（每轮任务完成后追加，只增不删）

> 协议见 `C:/Users/Administrator/WorkBuddy/AGENTS.md`；新会话启动先读本文件与本区块，结束前按总纲模板追加一条记录。
> 落盘命令：`python "C:/Users/Administrator/WorkBuddy/.agents-governance/land.py" --task "..." --outcome "..." --files "..." --todo "..."`
