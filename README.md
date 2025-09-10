# 🎯 广告素材评分系统

一个基于AI的智能广告素材评分工具，提供专业的素材分析和评分服务。

## ✨ 功能特色

- 🎨 **蓝绿渐变配色** - 简洁现代的黑色主题
- 📤 **多素材上传** - 支持批量上传图片、视频、文档
- 🎯 **智能评分** - 基于自定义标准的3分制评分
- 🖼️ **缩略图展示** - 直观的素材预览和评分显示
- 💡 **详细分析** - 点击评分查看详细依据和优化建议
- 📱 **响应式设计** - 完美支持移动端访问

## 🚀 在线体验

**立即访问**: [https://your-app.railway.app](https://your-app.railway.app)

## 📋 使用流程

1. **上传标准文档** - 设定评分标准和要求
2. **批量上传素材** - 支持多选图片/视频/文档
3. **一键开始分析** - AI自动分析所有素材
4. **查看评分结果** - 缩略图网格展示评分
5. **点击查看详情** - 浮层显示评分依据和建议

## 🛠️ 技术栈

- **后端**: Python Flask
- **前端**: HTML5 + CSS3 + JavaScript
- **UI框架**: 原生响应式设计
- **图标**: Font Awesome
- **部署**: Railway / Docker

## 📦 本地部署

### 快速启动
```bash
# 克隆项目
git clone https://github.com/your-username/ad-scoring-system.git
cd ad-scoring-system

# 安装依赖
pip install -r requirements.txt

# 启动服务
python ad_scoring_app.py
```

### Docker部署
```bash
# 构建镜像
docker build -t ad-scoring-system .

# 运行容器
docker run -d -p 8888:8888 ad-scoring-system
```

## 🌐 云端部署

### Railway (推荐)
1. Fork 本仓库
2. 连接 [Railway](https://railway.app)
3. 自动部署获得公网地址

### 其他平台
- **Render**: 支持自动部署
- **Heroku**: 添加 Procfile 即可
- **Vercel**: 适合静态化版本

## 📸 功能截图

### 主界面
- 简洁的4步骤卡片布局
- 蓝绿渐变的现代设计

### 多素材上传
- 支持拖拽批量上传
- 实时缩略图预览

### 评分结果
- 网格化素材展示
- 点击评分查看详情

### 详细分析
- 浮层显示评分依据
- 智能优化建议

## 🔧 配置说明

### 环境变量
```bash
PORT=8888                 # 服务端口
FLASK_ENV=production      # 运行环境
MAX_CONTENT_LENGTH=100MB  # 文件上传限制
```

### 支持格式
- **图片**: PNG, JPG, JPEG, GIF
- **视频**: MP4, AVI, MOV
- **文档**: TXT, PDF, DOC, DOCX

## 📊 评分维度

系统会自动从标准文档中识别评分维度，包括但不限于：
- 创意性和创新性
- 品牌一致性
- 目标受众匹配
- 传播效果预期
- 技术质量标准
- 内容质量评估

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建功能分支
3. 提交更改
4. 发起 Pull Request

## 📄 开源协议

本项目采用 MIT 协议开源。

## 📞 技术支持

如有问题，请通过以下方式联系：
- 提交 GitHub Issue
- 发送邮件至 support@example.com

---

**让AI为您的广告素材评分，提升营销效果！** 🚀