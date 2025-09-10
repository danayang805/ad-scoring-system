from fastapi import FastAPI, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
import os
import asyncio
import uuid
import json
from typing import List, Optional
from veo3_generator import VEO3Generator

app = FastAPI(title="VEO 3 AI视频制作工具")

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

# 任务状态存储
task_status = {}

# 初始化VEO 3生成器
veo3_generator = VEO3Generator()

@app.get("/", response_class=HTMLResponse)
async def index():
    return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚀 VEO 3 AI视频制作工具</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            backdrop-filter: blur(10px);
        }
        
        h1 {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 2.5em;
            font-weight: 700;
        }
        
        .subtitle {
            text-align: center;
            color: #7f8c8d;
            margin-bottom: 40px;
            font-size: 1.2em;
        }
        
        .veo3-badge {
            display: inline-block;
            background: linear-gradient(45deg, #4285f4, #34a853);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 600;
            margin-bottom: 20px;
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #2c3e50;
        }
        
        input[type="file"], textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        input[type="file"]:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        textarea {
            resize: vertical;
            min-height: 100px;
        }
        
        .char-count {
            text-align: right;
            font-size: 0.9em;
            color: #7f8c8d;
            margin-top: 5px;
        }
        
        .image-preview {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 10px;
        }
        
        .image-preview img {
            width: 100px;
            height: 100px;
            object-fit: cover;
            border-radius: 8px;
            border: 2px solid #e0e0e0;
        }
        
        .submit-btn {
            width: 100%;
            padding: 15px;
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }
        
        .submit-btn:disabled {
            background: #bdc3c7;
            cursor: not-allowed;
            transform: none;
        }
        
        .status {
            margin-top: 20px;
            padding: 15px;
            border-radius: 10px;
            display: none;
        }
        
        .status.processing {
            background: #e3f2fd;
            border: 1px solid #2196f3;
            color: #1976d2;
            display: block;
        }
        
        .status.success {
            background: #e8f5e8;
            border: 1px solid #4caf50;
            color: #2e7d32;
            display: block;
        }
        
        .status.error {
            background: #ffebee;
            border: 1px solid #f44336;
            color: #c62828;
            display: block;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(45deg, #667eea, #764ba2);
            width: 0%;
            transition: width 0.3s ease;
        }
        
        .video-preview {
            margin-top: 20px;
            text-align: center;
            display: none;
        }
        
        .video-preview video {
            max-width: 100%;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .download-btn {
            margin-top: 15px;
            padding: 12px 24px;
            background: #27ae60;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            display: inline-block;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        
        .download-btn:hover {
            background: #219a52;
            transform: translateY(-2px);
        }
        
        .veo3-features {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        
        .veo3-features h3 {
            color: #2c3e50;
            margin-bottom: 15px;
        }
        
        .feature-list {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }
        
        .feature-item {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .feature-icon {
            font-size: 1.2em;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 VEO 3 AI视频制作工具</h1>
        <div class="subtitle">
            <span class="veo3-badge">🔥 Google VEO 3 驱动</span><br>
            最先进的AI图生视频技术，创造惊艳的动态视频
        </div>
        
        <div class="veo3-features">
            <h3>🌟 VEO 3 核心特性</h3>
            <div class="feature-list">
                <div class="feature-item">
                    <span class="feature-icon">🎬</span>
                    <span>超高质量视频生成</span>
                </div>
                <div class="feature-item">
                    <span class="feature-icon">⚡</span>
                    <span>快速处理速度</span>
                </div>
                <div class="feature-item">
                    <span class="feature-icon">🎨</span>
                    <span>智能理解图像内容</span>
                </div>
                <div class="feature-item">
                    <span class="feature-icon">🌊</span>
                    <span>自然流畅的动态效果</span>
                </div>
                <div class="feature-item">
                    <span class="feature-icon">🎯</span>
                    <span>精准的文本理解</span>
                </div>
                <div class="feature-item">
                    <span class="feature-icon">🔄</span>
                    <span>多种动画风格</span>
                </div>
            </div>
        </div>
        
        <form id="videoForm" enctype="multipart/form-data">
            <div class="form-group">
                <label for="images">📸 上传图片 (1-10张)</label>
                <input type="file" id="images" name="images" multiple accept="image/*" required>
                <div id="imagePreview" class="image-preview"></div>
            </div>
            
            <div class="form-group">
                <label for="description">📝 视频描述</label>
                <textarea id="description" name="description" placeholder="描述您想要的视频效果，例如：优雅的产品展示、动感的运动场景、温馨的生活片段..."></textarea>
                <div id="charCount" class="char-count">0 字</div>
            </div>
            
            <div class="form-group">
                <label for="audio">🎵 背景音频 (可选)</label>
                <input type="file" id="audio" name="audio" multiple accept="audio/*">
            </div>
            
            <button type="submit" class="submit-btn" id="submitBtn">
                🚀 使用VEO 3生成视频
            </button>
        </form>
        
        <div id="status" class="status">
            <div id="statusText">准备开始...</div>
            <div class="progress-bar">
                <div id="progressFill" class="progress-fill"></div>
            </div>
        </div>
        
        <div id="videoPreview" class="video-preview">
            <h3>🎬 视频预览</h3>
            <video id="previewVideo" controls></video>
            <br>
            <a id="downloadLink" class="download-btn" download>📥 下载视频</a>
        </div>
    </div>
    
    <script>
        // 图片预览
        document.getElementById('images').addEventListener('change', function(e) {
            const preview = document.getElementById('imagePreview');
            preview.innerHTML = '';
            
            Array.from(e.target.files).forEach(file => {
                if (file.type.startsWith('image/')) {
                    const img = document.createElement('img');
                    img.src = URL.createObjectURL(file);
                    img.onload = () => URL.revokeObjectURL(img.src);
                    preview.appendChild(img);
                }
            });
        });
        
        // 文本计数
        document.getElementById('description').addEventListener('input', function(e) {
            const count = e.target.value.length;
            document.getElementById('charCount').textContent = count + ' 字';
        });
        
        // 表单提交
        document.getElementById('videoForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData();
            const images = document.getElementById('images').files;
            const description = document.getElementById('description').value;
            const audio = document.getElementById('audio').files;
            
            // 验证输入
            if (images.length === 0) {
                alert('请至少上传一张图片');
                return;
            }
            
            if (images.length > 10) {
                alert('最多只能上传10张图片');
                return;
            }
            
            // 添加文件到FormData
            Array.from(images).forEach(file => {
                formData.append('images', file);
            });
            
            formData.append('description', description);
            
            Array.from(audio).forEach(file => {
                formData.append('audio', file);
            });
            
            // 显示处理状态
            const status = document.getElementById('status');
            const statusText = document.getElementById('statusText');
            const submitBtn = document.getElementById('submitBtn');
            const videoPreview = document.getElementById('videoPreview');
            
            status.className = 'status processing';
            statusText.textContent = '🚀 VEO 3正在处理您的图片...';
            submitBtn.disabled = true;
            submitBtn.textContent = '处理中...';
            videoPreview.style.display = 'none';
            
            try {
                const response = await fetch('/generate-video', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const result = await response.json();
                    const taskId = result.task_id;
                    
                    // 轮询任务状态
                    pollTaskStatus(taskId);
                } else {
                    const error = await response.json();
                    throw new Error(error.detail || '处理失败');
                }
            } catch (error) {
                status.className = 'status error';
                statusText.textContent = '❌ 处理失败: ' + error.message;
                submitBtn.disabled = false;
                submitBtn.textContent = '🚀 使用VEO 3生成视频';
            }
        });
        
        // 轮询任务状态
        async function pollTaskStatus(taskId) {
            const status = document.getElementById('status');
            const statusText = document.getElementById('statusText');
            const progressFill = document.getElementById('progressFill');
            const submitBtn = document.getElementById('submitBtn');
            const videoPreview = document.getElementById('videoPreview');
            
            const poll = async () => {
                try {
                    const response = await fetch(`/task-status/${taskId}`);
                    const result = await response.json();
                    
                    statusText.textContent = result.message;
                    progressFill.style.width = result.progress + '%';
                    
                    if (result.status === 'completed') {
                        status.className = 'status success';
                        statusText.textContent = '✅ VEO 3视频生成完成！';
                        
                        // 显示视频预览
                        const video = document.getElementById('previewVideo');
                        const downloadLink = document.getElementById('downloadLink');
                        
                        video.src = result.video_url;
                        downloadLink.href = result.video_url;
                        videoPreview.style.display = 'block';
                        
                        // 滚动到预览区域
                        videoPreview.scrollIntoView({ behavior: 'smooth' });
                        
                        submitBtn.disabled = false;
                        submitBtn.textContent = '🚀 使用VEO 3生成视频';
                    } else if (result.status === 'failed') {
                        status.className = 'status error';
                        statusText.textContent = '❌ 处理失败: ' + result.message;
                        submitBtn.disabled = false;
                        submitBtn.textContent = '🚀 使用VEO 3生成视频';
                    } else {
                        // 继续轮询
                        setTimeout(poll, 2000);
                    }
                } catch (error) {
                    status.className = 'status error';
                    statusText.textContent = '❌ 状态查询失败: ' + error.message;
                    submitBtn.disabled = false;
                    submitBtn.textContent = '🚀 使用VEO 3生成视频';
                }
            };
            
            poll();
        }
    </script>
</body>
</html>
    """

@app.post("/generate-video")
async def generate_video(
    images: List[UploadFile] = File(...),
    description: str = Form(""),
    audio: List[UploadFile] = File(default=[])
):
    # 生成任务ID
    task_id = str(uuid.uuid4())
    
    # 验证输入
    if len(images) < 1 or len(images) > 10:
        raise HTTPException(status_code=400, detail="请上传1-10张图片")
    
    # 初始化任务状态
    task_status[task_id] = {
        "status": "processing",
        "progress": 0,
        "message": "🚀 VEO 3开始处理...",
        "video_url": None
    }
    
    # 异步处理视频
    asyncio.create_task(process_veo3_video(task_id, images, description, audio))
    
    return {"task_id": task_id, "message": "VEO 3处理已开始"}

@app.get("/task-status/{task_id}")
async def get_task_status(task_id: str):
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return task_status[task_id]

@app.get("/download/{filename}")
async def download_video(filename: str):
    file_path = os.path.join("outputs", filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="video/mp4", filename=filename)
    else:
        raise HTTPException(status_code=404, detail="文件不存在")

async def process_veo3_video(task_id: str, images, description: str, audio):
    try:
        # 更新状态
        task_status[task_id].update({
            "progress": 10,
            "message": "📁 保存上传的文件..."
        })
        
        # 保存上传的图片
        image_paths = []
        for i, image in enumerate(images):
            filename = f"{task_id}_image_{i}.{image.filename.split('.')[-1]}"
            file_path = os.path.join("uploads", filename)
            
            with open(file_path, "wb") as f:
                content = await image.read()
                f.write(content)
            
            image_paths.append(file_path)
        
        # 保存音频文件（如果有）
        audio_paths = []
        for i, audio_file in enumerate(audio):
            filename = f"{task_id}_audio_{i}.{audio_file.filename.split('.')[-1]}"
            file_path = os.path.join("uploads", filename)
            
            with open(file_path, "wb") as f:
                content = await audio_file.read()
                f.write(content)
            
            audio_paths.append(file_path)
        
        # 更新状态
        task_status[task_id].update({
            "progress": 30,
            "message": "🤖 VEO 3正在分析图片内容..."
        })
        
        # 使用VEO 3生成视频
        output_path = os.path.join("outputs", f"{task_id}_veo3_video.mp4")
        
        # 更新状态
        task_status[task_id].update({
            "progress": 50,
            "message": "🎬 VEO 3正在生成动态视频..."
        })
        
        # 调用VEO 3生成器
        success = await veo3_generator.generate_video(
            image_paths=image_paths,
            description=description,
            output_path=output_path,
            audio_paths=audio_paths,
            progress_callback=lambda p, msg: task_status[task_id].update({
                "progress": 50 + int(p * 0.4),
                "message": f"🚀 VEO 3: {msg}"
            })
        )
        
        if success and os.path.exists(output_path):
            # 成功完成
            task_status[task_id].update({
                "status": "completed",
                "progress": 100,
                "message": "✅ VEO 3视频生成完成！",
                "video_url": f"/download/{os.path.basename(output_path)}"
            })
        else:
            raise Exception("VEO 3视频生成失败")
            
    except Exception as e:
        # 处理失败
        task_status[task_id].update({
            "status": "failed",
            "progress": 0,
            "message": f"VEO 3处理失败: {str(e)}"
        })
        
        # 清理文件
        for path in image_paths + audio_paths:
            if os.path.exists(path):
                os.remove(path)

if __name__ == "__main__":
    print("🚀 启动VEO 3 AI视频制作工具...")
    print("🌐 访问地址: http://localhost:8009")
    print("🤖 集成Google VEO 3最先进的视频生成技术")
    
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8009)