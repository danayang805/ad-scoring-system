#!/bin/bash

# 广告素材评分系统 - 一键部署脚本
# 适用于 CentOS/RHEL 和 Ubuntu/Debian 系统

echo "🚀 广告素材评分系统 - 一键部署脚本"
echo "=================================================="

# 检测操作系统
if [ -f /etc/redhat-release ]; then
    OS="centos"
    echo "📋 检测到 CentOS/RHEL 系统"
elif [ -f /etc/debian_version ]; then
    OS="ubuntu"
    echo "📋 检测到 Ubuntu/Debian 系统"
else
    echo "❌ 不支持的操作系统"
    exit 1
fi

# 更新系统
echo "🔄 更新系统包..."
if [ "$OS" = "centos" ]; then
    sudo yum update -y
    sudo yum install -y python3 python3-pip git firewalld
else
    sudo apt update -y
    sudo apt install -y python3 python3-pip git ufw
fi

# 安装Python依赖
echo "📦 安装Python依赖..."
pip3 install --user flask werkzeug pillow

# 创建项目目录
echo "📁 创建项目目录..."
mkdir -p ~/ad-scoring-system
cd ~/ad-scoring-system

# 创建必要的目录结构
mkdir -p uploads/criteria uploads/materials data/criteria data/materials data/analysis templates

# 配置防火墙
echo "🔥 配置防火墙..."
if [ "$OS" = "centos" ]; then
    sudo systemctl start firewalld
    sudo systemctl enable firewalld
    sudo firewall-cmd --permanent --add-port=8888/tcp
    sudo firewall-cmd --reload
else
    sudo ufw allow 8888/tcp
    sudo ufw --force enable
fi

# 创建启动脚本
echo "📝 创建启动脚本..."
cat > start.sh << 'EOF'
#!/bin/bash
echo "🚀 启动广告素材评分系统..."
echo "🌐 访问地址: http://$(curl -s ifconfig.me):8888"
echo "🌐 本地地址: http://localhost:8888"
echo "按 Ctrl+C 停止服务"
echo "=================================="
python3 ad_scoring_app.py
EOF

chmod +x start.sh

# 创建后台启动脚本
cat > start_background.sh << 'EOF'
#!/bin/bash
echo "🚀 后台启动广告素材评分系统..."
nohup python3 ad_scoring_app.py > app.log 2>&1 &
echo "✅ 服务已在后台启动"
echo "🌐 访问地址: http://$(curl -s ifconfig.me):8888"
echo "📋 查看日志: tail -f app.log"
echo "🛑 停止服务: pkill -f ad_scoring_app.py"
EOF

chmod +x start_background.sh

# 创建停止脚本
cat > stop.sh << 'EOF'
#!/bin/bash
echo "🛑 停止广告素材评分系统..."
pkill -f ad_scoring_app.py
echo "✅ 服务已停止"
EOF

chmod +x stop.sh

echo ""
echo "🎉 部署完成！"
echo "=================================================="
echo "📁 项目目录: ~/ad-scoring-system"
echo "🚀 启动服务: ./start.sh"
echo "🔄 后台运行: ./start_background.sh"
echo "🛑 停止服务: ./stop.sh"
echo ""
echo "📋 下一步操作："
echo "1. cd ~/ad-scoring-system"
echo "2. 上传你的项目文件到此目录"
echo "3. 运行 ./start.sh 启动服务"
echo ""
echo "🌐 服务启动后访问: http://$(curl -s ifconfig.me 2>/dev/null || echo '你的服务器IP'):8888"
echo "=================================================="