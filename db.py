"""db.py — 数据库连接封装，提供 get_engine() 供其他模块复用"""

from sqlalchemy import create_engine
import config


def get_engine():
    """
    根据 config.py 中的配置创建并返回 SQLAlchemy engine。
    使用 PyMySQL 作为底层驱动连接 MySQL 数据库。
    """
    url = (
        f"mysql+pymysql://{config.DB_USER}:{config.DB_PASSWORD}"
        f"@{config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}"
        f"?charset=utf8mb4"
    )
    engine = create_engine(url)
    return engine
