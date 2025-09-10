# 🌐 广告素材评分系统 - 公开网页部署指南

## 🚀 部署方案概览

### 方案一：云服务器部署 (推荐)
**适用场景**: 需要稳定的公网访问
**成本**: 低-中等 (月费约50-200元)

#### 1. 购买云服务器
- **阿里云ECS**: https://ecs.console.aliyun.com
- **腾讯云CVM**: https://console.cloud.tencent.com/cvm
- **华为云ECS**: https://console.huaweicloud.com/ecm
- **配置建议**: 1核2G内存，40G硬盘，带宽1-5Mbps

#### 2. 服务器配置步骤
```bash
# 1. 连接服务器
ssh root@你的服务器IP

# 2. 安装Python和依赖
yum update -y  # CentOS
# 或 apt update -y  # Ubuntu
yum install -y python3 python3-pip git
# 或 apt install -y python3 python3-pip git

# 3. 克隆项目
git clone <你的项目仓库> 
# 或直接上传项目文件

# 4. 安装项目依赖
cd 项目目录
pip3 install -r requirements.txt

# 5. 配置防火墙
firewall-cmd --permanent --add-port=8888/tcp
firewall-cmd --reload
# 或在云控制台安全组中开放8888端口

# 6. 启动服务
python3 deploy.py
```

#### 3. 域名配置 (可选)
```bash
# 购买域名后，在DNS解析中添加A记录
# 主机记录: @ 或 www
# 记录值: 你的服务器IP
```

---

### 方案二：免费平台部署
**适用场景**: 测试或个人使用
**成本**: 免费

#### 2.1 Heroku 部署 (国外)
```bash
# 1. 安装Heroku CLI
# 2. 登录Heroku
heroku login

# 3. 创建应用
heroku create your-app-name

# 4. 添加Procfile文件
echo "web: python deploy.py" > Procfile

# 5. 部署
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

#### 2.2 Railway 部署 (推荐免费方案)
1. 访问 https://railway.app
2. 连接GitHub仓库
3. 自动部署，获得公网地址

#### 2.3 Render 部署
1. 访问 https://render.com
2. 连接GitHub仓库
3. 选择Web Service
4. 设置启动命令: `python deploy.py`

---

### 方案三：内网穿透 (临时方案)
**适用场景**: 快速测试或演示
**成本**: 免费-低成本

#### 3.1 使用 ngrok
```bash
# 1. 下载ngrok: https://ngrok.com
# 2. 注册账号获取token
# 3. 启动本地服务
python3 ad_scoring_app.py

# 4. 新终端运行ngrok
./ngrok http 8888

# 5. 获得公网地址，如: https://abc123.ngrok.io
```

#### 3.2 使用花生壳 (国内)
1. 下载花生壳客户端
2. 注册账号
3. 配置内网穿透
4. 获得公网域名

---

## 🔧 生产环境优化

### 1. 使用 Gunicorn (推荐)
```bash
# 安装Gunicorn
pip3 install gunicorn

# 创建启动脚本
cat > start_server.sh << 'EOF'
#!/bin/bash
gunicorn -w 4 -b 0.0.0.0:8888 ad_scoring_app:app
EOF

chmod +x start_server.sh
./start_server.sh
```

### 2. 使用 Nginx 反向代理
```bash
# 安装Nginx
yum install -y nginx  # CentOS
# 或 apt install -y nginx  # Ubuntu

# 配置Nginx
cat > /etc/nginx/conf.d/ad-scoring.conf << 'EOF'
server {
    listen 80;
    server_name 你的域名或IP;
    
    location / {
        proxy_pass http://127.0.0.1:8888;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

# 启动Nginx
systemctl start nginx
systemctl enable nginx
```

### 3. 配置 HTTPS (可选)
```bash
# 使用Let's Encrypt免费SSL证书
yum install -y certbot python3-certbot-nginx
certbot --nginx -d 你的域名
```

---

## 📋 部署检查清单

### 部署前准备
- [ ] 确认所有依赖已安装
- [ ] 测试本地运行正常
- [ ] 准备服务器或平台账号
- [ ] 备份重要数据

### 部署后验证
- [ ] 网站可正常访问
- [ ] 文件上传功能正常
- [ ] 分析功能正常
- [ ] 移动端显示正常
- [ ] 性能表现良好

### 安全配置
- [ ] 关闭DEBUG模式
- [ ] 配置防火墙规则
- [ ] 设置文件上传限制
- [ ] 定期备份数据
- [ ] 监控系统状态

---

## 🌍 推荐部署流程

### 快速上线 (5分钟)
1. **选择Railway/Render平台**
2. **连接GitHub仓库**
3. **自动部署获得公网地址**
4. **测试功能完整性**

### 专业部署 (30分钟)
1. **购买云服务器**
2. **配置服务器环境**
3. **部署应用程序**
4. **配置域名和SSL**
5. **性能优化和监控**

---

## 💡 常见问题

### Q: 如何选择部署方案？
A: 
- **测试使用**: 选择免费平台或内网穿透
- **正式使用**: 选择云服务器部署
- **高并发**: 使用负载均衡和集群部署

### Q: 部署后访问很慢怎么办？
A:
- 检查服务器带宽配置
- 使用CDN加速静态资源
- 优化代码和数据库查询
- 考虑使用缓存

### Q: 如何保证数据安全？
A:
- 定期备份上传文件和数据
- 使用HTTPS加密传输
- 设置访问权限控制
- 监控异常访问

---

## 📞 技术支持

如需帮助，请提供以下信息：
- 选择的部署方案
- 错误信息截图
- 服务器配置信息
- 网络环境描述

**立即开始部署，让您的广告素材评分系统上线！** 🚀