# 广告素材评分系统 - 部署指南

## 🚀 快速部署

### 方式一：直接运行
```bash
# 安装依赖
pip install -r requirements.txt

# 启动生产服务器
python deploy.py
```

### 方式二：Docker 部署
```bash
# 构建镜像
docker build -t ad-scoring-system .

# 运行容器
docker run -d -p 8888:8888 --name ad-scoring-system ad-scoring-system
```

### 方式三：Docker Compose
```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 🌐 访问地址

- **本地访问**: http://localhost:8888
- **局域网访问**: http://[你的IP]:8888
- **公网访问**: 需要配置防火墙和端口转发

## 📋 系统要求

- Python 3.7+
- 2GB+ 内存
- 1GB+ 磁盘空间

## 🔧 配置说明

### 环境变量
- `PORT`: 服务端口 (默认: 8888)
- `FLASK_ENV`: 运行环境 (production/development)

### 文件目录
- `uploads/`: 上传文件存储
- `data/`: 系统数据存储
- `templates/`: 页面模板

## 🛡️ 安全建议

1. **生产环境**请关闭 DEBUG 模式
2. **配置防火墙**限制访问端口
3. **定期备份**上传文件和数据
4. **使用 HTTPS**保护数据传输

## 📞 技术支持

如有问题，请检查：
1. 端口是否被占用
2. 依赖是否正确安装
3. 文件权限是否正确
4. 防火墙设置是否允许访问

## 🎨 界面特色

- ✨ 简洁现代的黑色主题
- 🎨 蓝绿渐变配色方案
- 📱 响应式设计，支持移动端
- 🚀 流畅的交互体验