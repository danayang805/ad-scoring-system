# 🚀 快速部署指南

## 方式一：Railway 部署 (推荐，5分钟上线)

### 1. 准备GitHub仓库
```bash
# 初始化Git仓库
git init
git add .
git commit -m "Initial commit: Ad Scoring System"

# 推送到GitHub (需要先在GitHub创建仓库)
git remote add origin https://github.com/YOUR_USERNAME/ad-scoring-system.git
git branch -M main
git push -u origin main
```

### 2. Railway部署
1. 访问 https://railway.app
2. 使用GitHub登录
3. 点击 "New Project"
4. 选择 "Deploy from GitHub repo"
5. 选择你的 ad-scoring-system 仓库
6. Railway自动检测并部署
7. 获得公网地址: `https://your-app.railway.app`

### 3. 环境变量配置 (可选)
在Railway项目设置中添加：
```
PORT=8888
FLASK_ENV=production
```

---

## 方式二：Render 部署

### 1. 连接仓库
1. 访问 https://render.com
2. 注册并连接GitHub
3. 点击 "New Web Service"
4. 选择你的仓库

### 2. 配置设置
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python deploy.py`
- **Environment**: Python 3

---

## 方式三：Heroku 部署

### 1. 安装Heroku CLI
```bash
# macOS
brew tap heroku/brew && brew install heroku

# 其他系统访问: https://devcenter.heroku.com/articles/heroku-cli
```

### 2. 部署命令
```bash
# 登录Heroku
heroku login

# 创建应用
heroku create your-app-name

# 部署
git push heroku main

# 获得地址: https://your-app-name.herokuapp.com
```

---

## 方式四：Vercel 部署

### 1. 安装Vercel CLI
```bash
npm i -g vercel
```

### 2. 部署
```bash
vercel --prod
```

---

## 🎯 部署后验证

访问你的公网地址，确认以下功能：
- [ ] 页面正常加载
- [ ] 文件上传功能
- [ ] 多素材上传
- [ ] 分析评分功能
- [ ] 浮层详情显示
- [ ] 移动端适配

---

## 📱 分享使用

部署成功后，你可以：
1. 将公网地址分享给用户
2. 生成二维码方便移动端访问
3. 添加到收藏夹或桌面快捷方式

---

## 🔧 故障排除

### 常见问题
1. **部署失败**: 检查requirements.txt是否完整
2. **文件上传失败**: 确认文件大小限制
3. **页面无法访问**: 检查端口配置
4. **功能异常**: 查看应用日志

### 获取帮助
- 查看平台部署日志
- 检查GitHub仓库设置
- 确认文件权限配置

---

**选择任一方式，5-10分钟即可获得公网地址！** 🌐