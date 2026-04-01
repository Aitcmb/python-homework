# 使用官方 Python 3.10 精简版作为基础镜像（slim 体积更小）
FROM python:3.10-slim

# 设置容器内的工作目录，后续命令均在此目录下执行
WORKDIR /app

# 将本地的依赖清单复制到容器内（单独一层，依赖未变时可复用缓存）
COPY requirements.txt .

# 安装依赖包，--no-cache-dir 不保留安装缓存以减小镜像体积
RUN pip install --no-cache-dir -r requirements.txt

# 将项目源码复制到容器内（.dockerignore 已排除 config.py / .env / venv 等敏感文件）
COPY . .

# 容器启动时执行的默认命令
CMD ["python", "main.py"]
