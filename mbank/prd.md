总目标:
链接指定数据库，完成一次完整的「读取 → 分析 → 写回数据库」的闭环

1. 链接数据库
 我需要用 Python 连接一个数据库，请帮我写连接脚本。

数据库信息如下：
- 数据库类型：[MySQL]
- 服务器地址：[192.168.40.83]
- 端口：[3306]
- 用户名：[student]
- 密码：[mlbb2026]（代码里请用变量代替，不要硬编码）
- 数据库名 / catalog：[homework_db] 

需求：
  1. 新建一个虚拟环境
  2. 使用 pandas 执行 SQL 查询，结果返回 DataFrame
  3. 把连接逻辑封装成一个函数，便于复用
  4. 账号信息放在顶部配置区，不要硬编码在连接字符串里（把账号信息单独存进 config.py，放在本地、不分享、不上传。主代码只 import 进来使用。
  例如：# config.py（只存在你本地，不分享、不上传）
  DB_HOST     = 'presto.infra.bi.moontontech.net'
  DB_PORT     = 80
  DB_USERNAME = '你的域账号'）
  1. 告诉我需要提前 pip install 哪些库，安装这些库在虚拟环境中，生成requirements.txt

1. 数据库信息
表一：hero（只读）— 英雄基础信息
字段名	类型	说明
hero_id	INT	英雄 ID（主键）
hero_name	VARCHAR	英雄名称
role	VARCHAR	职业（坦克 / 战士 / 刺客 / 法师 / 射手 / 辅助）
attack_type	VARCHAR	普攻类型（近战 / 远程）

表二：battle_record（只读）— 对局战绩
字段名	类型	说明
record_id	INT	记录 ID（主键，自增）
hero_id	INT	英雄 ID，与 hero.hero_id 对应
is_win	TINYINT	是否胜利：1 = 胜，0 = 负
battle_date	DATE	对局日期，格式 YYYY-MM-DD

表三：analysis_log（可读写）— 分析结果日志
字段名	类型	说明
log_id	INT	记录 ID（主键，自增，写入时不需要填）
hero_id	INT	英雄 ID
hero_name	VARCHAR	英雄名称
total_games	INT	总场次
win_games	INT	胜场数
win_rate	FLOAT	胜率（小数，如 0.52 表示 52%）
analyst	VARCHAR	分析人姓名（填你自己的名字）
run_time	DATETIME	运行时间


2. 数据处理
   查询并合并两张表的数据（hero 表 + battle_record 表），计算每个英雄的：总场次、胜场数、胜率（百分比，保留一位小数）
   筛选出总场次 >= 30 的英雄，按胜率从高到低排序，得到每个英雄的胜率汇总 DataFrame
   1. 在 DataFrame 中新增两列： 
  - analyst：填写你自己的名字（王梨冰）
  - run_time：填写当前运行时间（用 datetime.now()）
  - 将结果写入数据库的 analysis_log 表（使用 if_exists='append'）
  - 写入后，查询 analysis_log 表中所有人的记录，打印出来

3. 其他需求
   1. 代码需要做好中文注释