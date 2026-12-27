# Stock AI — 二次部署说明

- **GitHub 仓库**：`Chandler1990/stock_ai`（Public（历史已有））
- **当前版本**：`v1.0.0`
- **部署结论**：**A · 补 Token 即可**
- **环境要求**：Python 3.10+
- **安装/启动**：pip install -r requirements.txt

## 需要后续提供的保密配置

设置环境变量 `TUSHARE_TOKEN`；`src/config/settings.py` 已改为读取环境变量。

> 保密信息不要提交到 Git；请放在本地未跟踪文件（如 `config.json`、` .env`）或环境变量中。

## 新设备需调整的本机依赖与路径

训练好的 `best_model.pkl` 与 `data/` 未入库，新设备需重新训练生成模型。

## 核查记录（2026-12-27）

- 已核查全仓库源码：无硬编码 API Key / NAS 密码 / 明文 token。
- 已排除：`config.json`、`.env`、`*.pem`、`*.exe`、`*.dll`、日志、缓存、运行数据、模型权重与备份目录。
- 若部署后报缺模块或路径错误，请对照上方「本机依赖与路径」与 `VERSION.md`「纳入范围与脱敏说明」。
