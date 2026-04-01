# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# 核心工作流 (ALWAYS APPLY)

> [!IMPORTANT]
> **在生成、修改或重构任何代码前，必须：**
>
> 1. **[Always]** 完整阅读 `mbank/design.md`（即 `mbank/prd.md`）
> 2. **[Always]** 完整阅读 `mbank/tech-stack.md`
> 3. **[Always]** 阅读 `mbank/progress.md` 的 `## 当前状态` 区块
> 4. **[Always]** 任务完成后，询问用户是否更新 `mbank/progress.md`

# 项目概述

Python 数据分析脚本，实现「连接 MySQL → 读取英雄战绩数据 → 计算胜率 → 写回 analysis_log 表」的完整闭环。

**数据库**: MySQL @ 192.168.40.83:3306，数据库名 `homework_db`

**核心表**:
- `hero`（只读）— 英雄基础信息（hero_id, hero_name, role, attack_type）
- `battle_record`（只读）— 对局战绩（record_id, hero_id, is_win, battle_date）
- `analysis_log`（可读写）— 分析结果（写入时 if_exists='append'）

## 文件职责

| 文件 | 职责 |
|------|------|
| `config.py` | 数据库连接参数（DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME） |
| `db.py` | `get_engine()` 函数，返回 SQLAlchemy engine |
| `main.py` | 主流程：查询两表 → 合并 → 计算胜率 → 筛选 → 写回 → 打印 |

## 常用命令

```bash
# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行主脚本
python main.py

# 生成/更新 requirements.txt
pip freeze > requirements.txt
```

# 代码规范

- **配置隔离**: `config.py` 仅存连接参数，主代码 `from config import *`，`config.py` 已加入 `.gitignore`
- **函数封装**: 连接逻辑封装在 `db.py` 的 `get_engine()` 中，不在 `main.py` 里重复
- **中文注释**: 所有注释使用中文
- **单文件不超过 200 行**
- **禁止引入未在 `mbank/tech-stack.md` 中授权的第三方包**

# 分析逻辑要点

1. JOIN `hero` 和 `battle_record`（on hero_id）
2. 按 hero_id 分组，计算 `total_games`、`win_games`、`win_rate`（保留一位小数的百分比）
3. 筛选 `total_games >= 30`，按 `win_rate` 降序排列
4. 新增列：`analyst='王梨冰'`、`run_time=datetime.now()`
5. 写入 `analysis_log`（`if_exists='append'`，`index=False`）
6. 查询并打印 `analysis_log` 全部记录
