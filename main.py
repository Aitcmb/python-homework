"""main.py — 主流程：读取英雄战绩 → 计算胜率 → 写回数据库 → 打印结果"""

# ══════════════════════════════════════════════
#  配置区
#  敏感信息优先从环境变量读取，本地开发可在 .env 里覆盖
#  非敏感配置（时间、路径）直接写死即可
# ══════════════════════════════════════════════
import os

# ── 敏感配置（从环境变量读取，括号内为本地默认值）──
DB_HOST     = os.environ.get('DB_HOST',     '192.168.40.83')  # 数据库地址
DB_PORT     = int(os.environ.get('DB_PORT', 3306))             # 数据库端口
DB_USER     = os.environ.get('DB_USER',     'student')         # 数据库用户名
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'mlbb2026')        # 数据库密码
DB_NAME     = os.environ.get('DB_NAME',     'homework_db')     # 数据库名称
ANALYST     = os.environ.get('ANALYST',     '王梨冰')           # 分析人姓名

# ── 非敏感配置（直接写死）──────────────────────
MIN_GAMES   = 30                # 最低上榜场次门槛
LOG_FILE    = 'task.log'        # 日志文件路径

SCHEDULE_HOUR   = 9             # 每天定时执行的小时（24 小时制）
SCHEDULE_MINUTE = 0             # 每天定时执行的分钟
# ══════════════════════════════════════════════

import logging
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger


# ── 日志初始化 ────────────────────────────────
def setup_logging():
    """配置日志：同时输出到屏幕（INFO）和 LOG_FILE 文件（DEBUG）。"""
    fmt = '%(asctime)s  %(levelname)-8s  %(message)s'
    logging.basicConfig(
        level=logging.DEBUG,
        format=fmt,
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
            logging.StreamHandler(),
        ]
    )


# ── 数据库连接 ────────────────────────────────
def get_engine():
    """根据配置区参数创建并返回 SQLAlchemy engine（PyMySQL 驱动）。"""
    url = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        f"?charset=utf8mb4"
    )
    return create_engine(url)


# ── 数据读取 ──────────────────────────────────
def load_data(engine):
    """从数据库读取 hero 和 battle_record 两张表，返回两个 DataFrame。"""
    logging.info("正在读取 hero 表…")
    df_hero = pd.read_sql(
        "SELECT hero_id, hero_name, role, attack_type FROM hero", engine
    )

    logging.info("正在读取 battle_record 表…")
    df_battle = pd.read_sql(
        "SELECT hero_id, is_win FROM battle_record", engine
    )

    logging.debug(f"hero 表行数: {len(df_hero)}，battle_record 表行数: {len(df_battle)}")
    return df_hero, df_battle


# ── 胜率计算 ──────────────────────────────────
def calc_win_rate(df_hero, df_battle):
    """合并两表，按英雄分组计算总场次、胜场数和胜率，返回统计 DataFrame。"""
    logging.info("正在合并表并计算胜率…")

    # 按 hero_id 关联两表
    df = pd.merge(df_battle, df_hero, on='hero_id')

    # 分组统计总场次和胜场数
    df_stats = df.groupby(['hero_id', 'hero_name']).agg(
        total_games=('is_win', 'count'),
        win_games=('is_win', 'sum')
    ).reset_index()

    # 计算胜率（保留三位小数，如 0.523）
    df_stats['win_rate'] = (
        df_stats['win_games'] / df_stats['total_games']
    ).round(3)

    logging.debug(f"计算完成，共 {len(df_stats)} 位英雄有战绩记录")
    return df_stats


# ── 结果筛选 & 排序 ───────────────────────────
def filter_and_sort(df_stats):
    """筛选总场次 >= MIN_GAMES 的英雄，并按胜率从高到低排序，返回结果 DataFrame。"""
    logging.info(f"筛选总场次 >= {MIN_GAMES} 的英雄并排序…")

    df_result = (
        df_stats[df_stats['total_games'] >= MIN_GAMES]
        .sort_values('win_rate', ascending=False)
        .reset_index(drop=True)
    )

    logging.debug(f"筛选后剩余 {len(df_result)} 位英雄")
    return df_result


# ── 写回数据库 ────────────────────────────────
def write_to_db(df_result, engine):
    """为结果添加分析人和运行时间列，然后追加写入 analysis_log 表。"""
    logging.info("准备写入 analysis_log 表…")

    df_result = df_result.copy()
    df_result['analyst'] = ANALYST
    df_result['run_time'] = datetime.now()

    # 按 analysis_log 表列顺序整理（log_id 为自增，不填）
    df_to_write = df_result[[
        'hero_id', 'hero_name', 'total_games',
        'win_games', 'win_rate', 'analyst', 'run_time'
    ]]

    df_to_write.to_sql(
        name='analysis_log',
        con=engine,
        if_exists='append',
        index=False
    )

    logging.info(f"已写入 {len(df_to_write)} 条记录到 analysis_log 表")


# ── 查询并打印日志表 ───────────────────────────
def print_analysis_log(engine):
    """查询 analysis_log 全部记录并打印到屏幕和日志文件。"""
    logging.info("查询 analysis_log 全部记录…")
    df_log = pd.read_sql("SELECT * FROM analysis_log ORDER BY log_id", engine)
    logging.info("=== analysis_log 全部记录 ===\n" + df_log.to_string(index=False))


# ── 单次任务 ──────────────────────────────────
def run_job():
    """单次完整执行：建立连接 → 读数据 → 计算胜率 → 筛选排序 → 写库 → 打印结果。"""
    logging.info("【任务触发】开始执行…")
    try:
        engine = get_engine()
        df_hero, df_battle = load_data(engine)
        df_stats = calc_win_rate(df_hero, df_battle)
        df_result = filter_and_sort(df_stats)
        write_to_db(df_result, engine)
        print_analysis_log(engine)
        logging.info("【任务完成】本次执行结束")
    except Exception as e:
        logging.error(f"【任务异常】执行过程中发生错误：{e}", exc_info=True)


# ── 定时调度 ──────────────────────────────────
def start_scheduler():
    """启动 APScheduler：每天 SCHEDULE_HOUR:SCHEDULE_MINUTE 触发 run_job()。"""
    scheduler = BlockingScheduler(timezone='Asia/Shanghai')

    trigger = CronTrigger(
        hour=SCHEDULE_HOUR,
        minute=SCHEDULE_MINUTE,
        timezone='Asia/Shanghai'
    )
    scheduler.add_job(run_job, trigger, id='daily_analysis', name='每日胜率分析')

    logging.info(
        f"【调度器启动】已注册定时任务，"
        f"每天 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} 自动执行"
    )

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logging.info("【调度器停止】收到退出信号，调度器已关闭")


# ── 入口 ──────────────────────────────────────
def main():
    """初始化日志 → 立即执行一次 → 启动定时调度器（阻塞运行）。"""
    setup_logging()

    # 启动时立即执行一次，方便验证效果
    logging.info("【启动】脚本启动，立即执行一次任务…")
    run_job()

    # 进入定时调度循环（阻塞，直到 Ctrl+C 退出）
    start_scheduler()


if __name__ == '__main__':
    main()
