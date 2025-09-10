# ☁️ 云平台部署实例教程

## 🔥 阿里云ECS部署实例

### 1. 购买和配置ECS实例
```bash
# 登录阿里云控制台 https://ecs.console.aliyun.com
# 选择配置：
# - 实例规格: ecs.t5-lc1m1.small (1核1G)
# - 镜像: CentOS 7.6 64位
# - 网络: 专有网络VPC
# - 安全组: 开放22(SSH)和8888端口
# - 带宽: 1Mbps按使用流量
```

### 2. 连接服务器并部署
```bash
# SSH连接服务器
ssh root@你的ECS公网IP

# 下载一键部署脚本
curl -O https://raw.githubusercontent.com/your-repo/quick_deploy.sh
chmod +x quick_deploy.sh
./quick_deploy.sh

# 上传项目文件
# 方式1: 使用scp
scp -r 本地项目目录/* root@服务器IP:~/ad-scoring-system/

# 方式2: 使用git
cd ~/ad-scoring-system
git clone https://github.com/your-repo/ad-scoring-system.git .

# 启动服务
./start_background.sh
```

### 3. 配置域名 (可选)
```bash
# 在阿里云域名控制台添加解析记录
# 记录类型: A
# 主机记录: @ 或 www
# 记录值: ECS公网IP
# TTL: 600
```

---

## 🐧 腾讯云CVM部署实例

### 1. 购买CVM实例
```bash
# 登录腾讯云控制台 https://console.cloud.tencent.com/cvm
# 选择配置：
# - 机型: 标准型S5.SMALL1 (1核1G)
# - 镜像: Ubuntu Server 20.04 LTS 64位
# - 系统盘: 高性能云硬盘 50GB
# - 网络: 按流量计费 1Mbps
# - 安全组: 放通22和8888端口
```

### 2. 快速部署
```bash
# 连接服务器
ssh ubuntu@你的CVM公网IP

# 切换到root用户
sudo su -

# 执行一键部署
wget https://raw.githubusercontent.com/your-repo/quick_deploy.sh
bash quick_deploy.sh

# 上传并启动项目
cd ~/ad-scoring-system
# 上传项目文件...
./start_background.sh
```

---

## 🌊 Railway 免费部署实例

### 1. 准备GitHub仓库
```bash
# 1. 在GitHub创建新仓库
# 2. 上传项目文件
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/ad-scoring-system.git
git push -u origin main
```

### 2. Railway部署
```bash
# 1. 访问 https://railway.app
# 2. 使用GitHub登录
# 3. 点击 "New Project"
# 4. 选择 "Deploy from GitHub repo"
# 5. 选择你的仓库
# 6. Railway自动检测Python项目并部署
# 7. 获得类似 https://your-app.railway.app 的地址
```

### 3. 环境变量配置
```bash
# 在Railway项目设置中添加环境变量：
PORT=8888
FLASK_ENV=production
```

---

## 🎯 Vercel 部署实例 (适合静态化版本)

### 1. 安装Vercel CLI
```bash
npm i -g vercel
```

### 2. 部署配置
```json
// vercel.json
{
  "version": 2,
  "builds": [
    {
      "src": "ad_scoring_app.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "ad_scoring_app.py"
    }
  ]
}
```

### 3. 部署命令
```bash
vercel --prod
```

---

## 🐳 Docker 云部署实例

### 1. 构建镜像
```bash
# 本地构建
docker build -t ad-scoring-system .

# 推送到Docker Hub
docker tag ad-scoring-system your-username/ad-scoring-system
docker push your-username/ad-scoring-system
```

### 2. 云服务器拉取运行
```bash
# 在云服务器上
docker pull your-username/ad-scoring-system
docker run -d -p 8888:8888 --name ad-scoring your-username/ad-scoring-system
```

---

## 💰 成本对比

| 方案 | 月费用 | 性能 | 稳定性 | 适用场景 |
|------|--------|------|--------|----------|
| 阿里云ECS 1核1G | ~50元 | 中等 | 高 | 正式项目 |
| 腾讯云CVM 1核1G | ~45元 | 中等 | 高 | 正式项目 |
| Railway | 免费 | 低 | 中等 | 测试/演示 |
| Heroku | 免费/7美元 | 低-中 | 中等 | 个人项目 |
| Vercel | 免费 | 高 | 高 | 静态项目 |

---

## 🔧 性能优化建议

### 1. 服务器优化
```bash
# 安装性能监控
yum install -y htop iotop
# 或 apt install -y htop iotop

# 优化Python性能
pip3 install gunicorn
gunicorn -w 2 -b 0.0.0.0:8888 ad_scoring_app:app
```

### 2. 数据库优化 (如需要)
```bash
# 安装Redis缓存
yum install -y redis
systemctl start redis
systemctl enable redis
```

### 3. CDN加速
```bash
# 使用阿里云CDN或腾讯云CDN
# 加速静态资源访问
```

---

## 📊 监控和维护

### 1. 系统监控
```bash
# 创建监控脚本
cat > monitor.sh << 'EOF'
#!/bin/bash
while true; do
    echo "=== $(date) ==="
    echo "CPU使用率: $(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')"
    echo "内存使用: $(free -m | awk 'NR==2{printf "%.1f%%", $3*100/$2}')"
    echo "磁盘使用: $(df -h | awk '$NF=="/"{printf "%s", $5}')"
    echo "网络连接: $(netstat -an | grep :8888 | wc -l)"
    echo "===================="
    sleep 60
done
EOF

chmod +x monitor.sh
nohup ./monitor.sh > monitor.log 2>&1 &
```

### 2. 自动备份
```bash
# 创建备份脚本
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
tar -czf backup_$DATE.tar.gz uploads/ data/
# 可以上传到云存储
EOF

# 添加到定时任务
crontab -e
# 添加: 0 2 * * * /path/to/backup.sh
```

---

## 🚀 一键部署命令

```bash
# 阿里云/腾讯云一键部署
curl -sSL https://raw.githubusercontent.com/your-repo/quick_deploy.sh | bash

# Railway一键部署
# 1. Fork GitHub仓库
# 2. 连接Railway
# 3. 自动部署完成

# Docker一键部署
docker run -d -p 8888:8888 --name ad-scoring your-username/ad-scoring-system
```

选择最适合您需求的部署方案，立即让您的广告素材评分系统上线！ 🌟