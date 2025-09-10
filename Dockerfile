# 广告素材评分系统 Docker 配置
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用文件
COPY . .

# 创建必要的目录
RUN mkdir -p uploads/criteria uploads/materials data/criteria data/materials data/analysis templates

# 暴露端口
EXPOSE 8888

# 设置环境变量
ENV FLASK_APP=ad_scoring_app.py
ENV FLASK_ENV=production

# 启动命令
CMD ["python", "deploy.py"]