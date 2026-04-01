# 技术栈

> **复杂度模式**: 轻量模式
> **生成时间**: 2026-03-18

## 核心依赖

| 组件 | 选型 | 版本要求 |
|------|------|----------|
| 语言 | Python | 3.10+ |
| 数据库驱动 | PyMySQL | >=1.1.0 |
| 数据分析 | pandas | >=2.0.0 |
| 数据库 ORM 适配层 | SQLAlchemy | >=2.0.0 |
| 数据库 | MySQL | 8.0（外部，192.168.40.83:3306） |

## 文件结构

```
lesson5/
├── config.py          # 数据库连接配置（本地保留，不上传）
├── db.py              # 数据库连接函数封装
├── main.py            # 主逻辑：查询 → 分析 → 写回 → 打印
├── requirements.txt   # 依赖清单
├── .gitignore         # 排除 config.py 和 venv/
└── mbank/
    ├── prd.md
    ├── tech-stack.md  # 本文件
    └── progress.md
```

## 依赖安装

```bash
# 创建虚拟环境
python -m venv venv

# 激活（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

## requirements.txt 内容

```
pandas>=2.0.0
SQLAlchemy>=2.0.0
PyMySQL>=1.1.0
```

## 关键约束

- `config.py` 必须加入 `.gitignore`，绝不上传
- 数据库连接字符串通过 SQLAlchemy 构建，格式：`mysql+pymysql://user:pass@host:port/db`
- `pandas.read_sql()` 用于查询，`DataFrame.to_sql()` 用于写回
- 所有注释使用中文
