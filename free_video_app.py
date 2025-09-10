from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from typing import List, Optional
import os
import uuid
import asyncio
from pathlib import Path
import uvicorn
from free_video_models import free_video_generator

app = FastAPI(title="免费开源AI视频制作工具", description="使用免费开源模型生成视频")

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("static", exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# 任务状态存储
task_status = {}

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页面"""
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🆓 免费开源AI视频制作工具</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: #ffffff;
                min-height: 100vh;
                padding: 20px;
                color: #1a1a1a;
            }
            .container {
                max-width: 800px;
                margin: 0 auto;
                background: #ffffff;
                border: 1px solid #e5e5e5;
                border-radius: 8px;
                overflow: hidden;
            }
            .header {
                background: #1a1a1a;
                color: #ffffff;
                padding: 40px 30px;
                text-align: center;
                border-bottom: 1px solid #e5e5e5;
            }
            .header h1 {
                font-size: 2.2em;
                margin-bottom: 8px;
                font-weight: 600;
                letter-spacing: -0.02em;
            }
            .header p {
                font-size: 1.1em;
                opacity: 0.8;
                font-weight: 400;
            }
            .free-badge {
                background: #f8f8f8;
                color: #1a1a1a;
                padding: 20px;
                margin: 20px;
                border: 1px solid #e5e5e5;
                border-radius: 6px;
                text-align: center;
            }
            .free-badge h3 {
                margin-bottom: 15px;
                font-size: 1.3em;
                font-weight: 600;
                color: #1a1a1a;
            }
            .features-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                gap: 12px;
                margin-top: 15px;
            }
            .feature-item {
                background: #ffffff;
                padding: 12px;
                border: 1px solid #e5e5e5;
                border-radius: 4px;
                font-size: 0.9em;
            }
            .form-container {
                padding: 30px;
            }
            .form-group {
                margin-bottom: 24px;
            }
            .form-group label {
                display: block;
                margin-bottom: 6px;
                font-weight: 500;
                color: #1a1a1a;
                font-size: 1em;
            }
            .form-control {
                width: 100%;
                padding: 12px;
                border: 1px solid #d1d1d1;
                border-radius: 4px;
                font-size: 15px;
                transition: border-color 0.2s ease;
                background: #ffffff;
            }
            .form-control:focus {
                outline: none;
                border-color: #1a1a1a;
            }
            textarea.form-control {
                resize: vertical;
                min-height: 100px;
                font-family: inherit;
            }
            .file-upload {
                border: 1px dashed #d1d1d1;
                border-radius: 4px;
                padding: 24px;
                text-align: center;
                cursor: pointer;
                transition: border-color 0.2s ease;
                background: #fafafa;
            }
            .file-upload:hover {
                border-color: #1a1a1a;
                background-color: #f5f5f5;
            }
            .file-upload.dragover {
                border-color: #1a1a1a;
                background-color: #f0f0f0;
            }
            .btn {
                background: #1a1a1a;
                color: #ffffff;
                border: none;
                padding: 14px 24px;
                border-radius: 4px;
                font-size: 15px;
                font-weight: 500;
                cursor: pointer;
                transition: background-color 0.2s ease;
                width: 100%;
                margin-top: 20px;
            }
            .btn:hover {
                background: #333333;
            }
            .btn:disabled {
                opacity: 0.5;
                cursor: not-allowed;
                background: #1a1a1a;
            }
            .progress-container {
                margin-top: 20px;
                display: none;
            }
            .progress-bar {
                width: 100%;
                height: 8px;
                background-color: #f0f0f0;
                border-radius: 4px;
                overflow: hidden;
            }
            .progress-fill {
                height: 100%;
                background: #1a1a1a;
                width: 0%;
                transition: width 0.3s ease;
            }
            .status-text {
                margin-top: 12px;
                text-align: center;
                font-weight: 400;
                color: #666666;
                font-size: 0.9em;
            }
            .image-preview {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                margin-top: 12px;
            }
            .image-preview img {
                width: 80px;
                height: 80px;
                object-fit: cover;
                border-radius: 4px;
                border: 1px solid #e5e5e5;
                transition: border-color 0.2s ease;
            }
            .image-preview img:hover {
                border-color: #1a1a1a;
            }
            .video-preview {
                margin-top: 30px;
                text-align: center;
                display: none;
            }
            .video-preview video {
                max-width: 100%;
                border-radius: 4px;
                border: 1px solid #e5e5e5;
            }
            .video-actions {
                margin-top: 20px;
                display: flex;
                gap: 12px;
                justify-content: center;
            }
            .btn-secondary {
                background: #ffffff;
                border: 1px solid #1a1a1a;
                padding: 10px 20px;
                border-radius: 4px;
                text-decoration: none;
                color: #1a1a1a;
                font-weight: 500;
                transition: all 0.2s ease;
                font-size: 14px;
            }
            .btn-secondary:hover {
                background: #1a1a1a;
                color: #ffffff;
            }
            .char-count {
                text-align: right;
                font-size: 0.85em;
                color: #999999;
                margin-top: 4px;
            }
            .free-badge-small {
                display: inline-block;
                background: #1a1a1a;
                color: #ffffff;
                padding: 3px 8px;
                border-radius: 3px;
                font-size: 0.8em;
                font-weight: 500;
                margin-left: 8px;
            }
            .model-info {
                background: #fafafa;
                border: 1px solid #e5e5e5;
                border-radius: 4px;
                padding: 16px;
                margin-top: 16px;
            }
            .model-info h4 {
                color: #1a1a1a;
                margin-bottom: 12px;
                font-weight: 600;
            }
            .model-list {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
                gap: 8px;
            }
            .model-item {
                background: #ffffff;
                padding: 12px;
                border: 1px solid #e5e5e5;
                border-radius: 4px;
                position: relative;
                font-size: 0.9em;
            }
            .model-available {
                color: #1a1a1a;
                font-weight: 500;
            }
            .model-unavailable {
                color: #999999;
                font-weight: 500;
            }
            .model-type-badge {
                position: absolute;
                top: 8px;
                right: 8px;
                padding: 2px 6px;
                border-radius: 3px;
                font-size: 0.75em;
                font-weight: 500;
            }
            .type-free-api {
                background: #1a1a1a;
                color: #ffffff;
            }
            .type-local-model {
                background: #666666;
                color: #ffffff;
            }
            .type-local-fallback {
                background: #999999;
                color: #ffffff;
            }
            .quality-badge {
                display: inline-block;
                padding: 2px 6px;
                border: 1px solid #e5e5e5;
                border-radius: 3px;
                font-size: 0.75em;
                font-weight: 500;
                margin-top: 4px;
                background: #ffffff;
                color: #666666;
            }
            .quality-high {
                border-color: #1a1a1a;
                color: #1a1a1a;
            }
            .quality-medium-high {
                border-color: #666666;
                color: #666666;
            }
            .quality-medium {
                border-color: #999999;
                color: #999999;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🆓 免费开源AI视频制作工具</h1>
                <p>完全免费！使用开源AI模型将图片转换为动态视频</p>
            </div>
            
            <div class="free-badge">
                <h3>🎉 100% 免费开源</h3>
                <div class="features-grid">
                    <div class="feature-item">
                        <strong>🆓 HuggingFace Spaces</strong><br>
                        免费使用Stable Video Diffusion
                    </div>
                    <div class="feature-item">
                        <strong>🔓 开源模型</strong><br>
                        ZeroScope, AnimateDiff等
                    </div>
                    <div class="feature-item">
                        <strong>🌐 Gradio Spaces</strong><br>
                        免费在线AI服务
                    </div>
                    <div class="feature-item">
                        <strong>💻 本地增强</strong><br>
                        无需网络的本地效果
                    </div>
                </div>
            </div>
            
            <div class="form-container">
                <form id="videoForm" enctype="multipart/form-data">
                    <div class="form-group">
                        <label for="images">📸 上传图片 (1-10张) <span class="free-badge-small">免费</span></label>
                        <div class="file-upload" onclick="document.getElementById('images').click()">
                            <input type="file" id="images" name="images" multiple accept="image/*" style="display: none;">
                            <p>点击选择图片或拖拽到此处</p>
                            <small>支持 JPG, PNG, GIF 格式</small>
                        </div>
                        <div id="imagePreview" class="image-preview"></div>
                    </div>
                    
                    <div class="form-group">
                        <label for="text">📝 视频描述 <span class="free-badge-small">AI分析</span></label>
                        <textarea id="text" name="text" class="form-control" 
                                placeholder="描述您想要的视频风格和内容...&#10;&#10;例如：&#10;• 优雅的产品展示&#10;• 活力的运动场景&#10;• 温馨的生活画面&#10;• 科技感的未来风格" 
                                maxlength="200"></textarea>
                        <div class="char-count">
                            <span id="charCount">0</span>/200 字
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label for="audio">🎵 背景音频 (可选)</label>
                        <div class="file-upload" onclick="document.getElementById('audio').click()">
                            <input type="file" id="audio" name="audio" multiple accept="audio/*" style="display: none;">
                            <p>点击选择音频文件</p>
                            <small>支持 MP3, WAV, AAC 格式</small>
                        </div>
                    </div>
                    
                    <div class="model-info">
                        <h4>🆓 免费可用模型</h4>
                        <div id="modelList" class="model-list">
                            <div class="model-item">
                                <strong>🔄 正在检测免费模型...</strong><br>
                                <span class="model-available">请稍候</span>
                            </div>
                        </div>
                        <div style="margin-top: 15px; padding: 10px; background: #d5f4e6; border-radius: 8px; font-size: 0.9em;">
                            <strong>💡 提示：</strong> 所有模型完全免费！系统会自动选择最佳可用的免费模型为您生成视频。
                        </div>
                    </div>
                    
                    <button type="submit" class="btn" id="submitBtn">
                        🚀 开始免费AI视频制作
                    </button>
                </form>
                
                <div id="progressContainer" class="progress-container">
                    <div class="progress-bar">
                        <div id="progressFill" class="progress-fill"></div>
                    </div>
                    <div id="statusText" class="status-text">准备中...</div>
                </div>
                
                <div id="videoPreview" class="video-preview">
                    <h3>🎬 视频预览</h3>
                    <video id="previewVideo" controls></video>
                    <div class="video-actions">
                        <a id="downloadLink" href="#" class="btn-secondary" download>
                            📥 下载视频
                        </a>
                        <button onclick="location.reload()" class="btn-secondary">
                            🔄 制作新视频
                        </button>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // 文本计数
            const textArea = document.getElementById('text');
            const charCount = document.getElementById('charCount');
            
            textArea.addEventListener('input', function() {
                const count = this.value.length;
                charCount.textContent = count;
                
                if (count > 200) {
                    charCount.style.color = '#e74c3c';
                } else {
                    charCount.style.color = '#666';
                }
            });
            
            // 图片预览功能
            const imageInput = document.getElementById('images');
            const imagePreview = document.getElementById('imagePreview');
            
            imageInput.addEventListener('change', function(e) {
                imagePreview.innerHTML = '';
                const files = Array.from(e.target.files);
                
                files.forEach(file => {
                    if (file.type.startsWith('image/')) {
                        const reader = new FileReader();
                        reader.onload = function(e) {
                            const img = document.createElement('img');
                            img.src = e.target.result;
                            img.title = file.name;
                            imagePreview.appendChild(img);
                        };
                        reader.readAsDataURL(file);
                    }
                });
            });
            
            // 拖拽上传
            const fileUpload = document.querySelector('.file-upload');
            
            fileUpload.addEventListener('dragover', function(e) {
                e.preventDefault();
                this.classList.add('dragover');
            });
            
            fileUpload.addEventListener('dragleave', function(e) {
                e.preventDefault();
                this.classList.remove('dragover');
            });
            
            fileUpload.addEventListener('drop', function(e) {
                e.preventDefault();
                this.classList.remove('dragover');
                
                const files = e.dataTransfer.files;
                imageInput.files = files;
                imageInput.dispatchEvent(new Event('change'));
            });
            
            // 表单提交
            document.getElementById('videoForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const formData = new FormData();
                const images = document.getElementById('images').files;
                const text = document.getElementById('text').value;
                const audioFiles = document.getElementById('audio').files;
                
                // 验证输入
                if (images.length === 0) {
                    alert('请至少上传一张图片');
                    return;
                }
                
                if (images.length > 10) {
                    alert('最多只能上传10张图片');
                    return;
                }
                
                if (text.length > 200) {
                    alert('文本描述不能超过200字');
                    return;
                }
                
                // 添加文件到FormData
                for (let i = 0; i < images.length; i++) {
                    formData.append('images', images[i]);
                }
                
                formData.append('text', text);
                
                for (let i = 0; i < audioFiles.length; i++) {
                    formData.append('audio', audioFiles[i]);
                }
                
                // 显示进度条
                document.getElementById('progressContainer').style.display = 'block';
                document.getElementById('submitBtn').disabled = true;
                document.getElementById('submitBtn').textContent = '🆓 免费AI正在处理中...';
                
                try {
                    const response = await fetch('/create_video', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (response.ok) {
                        const result = await response.json();
                        
                        // 开始轮询状态
                        pollStatus(result.task_id);
                    } else {
                        const error = await response.json();
                        throw new Error(error.detail || '请求失败');
                    }
                } catch (error) {
                    console.error('Error:', error);
                    alert('制作失败: ' + error.message);
                    resetForm();
                }
            });
            
            // 轮询状态
            async function pollStatus(taskId) {
                try {
                    const response = await fetch(`/status/${taskId}`);
                    const status = await response.json();
                    
                    updateProgress(status.progress, status.status);
                    
                    if (status.status === 'completed') {
                        showVideoPreview(status.video_url);
                    } else if (status.status === 'failed') {
                        throw new Error(status.error || '处理失败');
                    } else {
                        // 继续轮询
                        setTimeout(() => pollStatus(taskId), 2000);
                    }
                } catch (error) {
                    console.error('Status error:', error);
                    alert('状态检查失败: ' + error.message);
                    resetForm();
                }
            }
            
            function updateProgress(progress, status) {
                document.getElementById('progressFill').style.width = progress + '%';
                document.getElementById('statusText').textContent = status;
            }
            
            function showVideoPreview(videoUrl) {
                const videoPreview = document.getElementById('videoPreview');
                const previewVideo = document.getElementById('previewVideo');
                const downloadLink = document.getElementById('downloadLink');
                
                previewVideo.src = videoUrl;
                downloadLink.href = videoUrl;
                
                videoPreview.style.display = 'block';
                
                // 滚动到预览区域
                videoPreview.scrollIntoView({ behavior: 'smooth' });
                
                resetForm();
            }
            
            function resetForm() {
                document.getElementById('progressContainer').style.display = 'none';
                document.getElementById('submitBtn').disabled = false;
                document.getElementById('submitBtn').textContent = '🚀 开始免费AI视频制作';
            }
            
            // 加载免费模型信息
            async function loadModelInfo() {
                try {
                    const response = await fetch('/models');
                    const models = await response.json();
                    
                    const modelList = document.getElementById('modelList');
                    modelList.innerHTML = '';
                    
                    Object.entries(models).forEach(([key, model]) => {
                        const modelItem = document.createElement('div');
                        modelItem.className = 'model-item';
                        
                        const statusClass = model.available ? 'model-available' : 'model-unavailable';
                        const statusIcon = model.available ? '✅' : '❌';
                        const statusText = model.available ? '可用' : '不可用';
                        
                        // 类型标识
                        let typeBadge = '';
                        let typeBadgeClass = '';
                        if (model.type === 'free_api') {
                            typeBadge = '🆓 免费API';
                            typeBadgeClass = 'type-free-api';
                        } else if (model.type === 'local_model') {
                            typeBadge = '💻 本地模型';
                            typeBadgeClass = 'type-local-model';
                        } else if (model.type === 'local_fallback') {
                            typeBadge = '🔧 本地备选';
                            typeBadgeClass = 'type-local-fallback';
                        }
                        
                        // 质量标识
                        let qualityBadge = '';
                        let qualityClass = '';
                        if (model.quality === '高') {
                            qualityBadge = '高质量';
                            qualityClass = 'quality-high';
                        } else if (model.quality === '中高') {
                            qualityBadge = '中高质量';
                            qualityClass = 'quality-medium-high';
                        } else if (model.quality === '中') {
                            qualityBadge = '中等质量';
                            qualityClass = 'quality-medium';
                        }
                        
                        modelItem.innerHTML = `
                            <div class="model-type-badge ${typeBadgeClass}">${typeBadge}</div>
                            <div style="margin-bottom: 8px;">
                                <strong>${model.name}</strong>
                            </div>
                            <div style="color: #666; font-size: 0.9em; margin-bottom: 8px;">
                                ${model.description}
                            </div>
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span class="${statusClass}">${statusIcon} ${statusText}</span>
                                <span class="quality-badge ${qualityClass}">${qualityBadge}</span>
                            </div>
                            ${model.setup_required ? '<div style="font-size: 0.8em; color: #f39c12; margin-top: 5px;">⚠️ 需要本地安装</div>' : ''}
                        `;
                        
                        modelList.appendChild(modelItem);
                    });
                } catch (error) {
                    console.error('Failed to load model info:', error);
                }
            }
            
            // 页面加载时获取模型信息
            loadModelInfo();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/models")
async def get_available_models():
    """获取可用的免费模型列表"""
    return free_video_generator.get_available_models()

@app.post("/create_video")
async def create_video(
    images: List[UploadFile] = File(...),
    text: str = Form(""),
    audio: List[UploadFile] = File(default=[])
):
    """创建视频"""
    
    # 验证输入
    if len(images) < 1 or len(images) > 10:
        raise HTTPException(status_code=400, detail="请上传1-10张图片")
    
    if len(text) > 200:
        raise HTTPException(status_code=400, detail="文本描述不能超过200字")
    
    # 生成任务ID
    task_id = str(uuid.uuid4())
    
    # 初始化任务状态
    task_status[task_id] = {
        "status": "开始处理",
        "progress": 0,
        "video_url": None,
        "error": None
    }
    
    # 异步处理视频
    asyncio.create_task(process_free_video_async(task_id, images, text, audio))
    
    return {"task_id": task_id, "message": "免费视频制作任务已开始"}

async def process_free_video_async(task_id: str, images: List[UploadFile], text_description: str, audio_files: List[UploadFile]):
    """异步处理免费视频生成"""
    try:
        import moviepy.editor as mp
        from PIL import Image
        
        # 创建上传目录
        upload_dir = f"uploads/{task_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        task_status[task_id]["status"] = "初始化免费AI模型"
        task_status[task_id]["progress"] = 5
        
        # 使用免费模型处理图片，创建视频片段
        clips = []
        for i, image_file in enumerate(images):
            try:
                # 保存上传的图片
                image_path = os.path.join(upload_dir, f"image_{i}_{image_file.filename}")
                with open(image_path, "wb") as f:
                    f.write(await image_file.read())
                
                task_status[task_id]["status"] = f"免费AI处理图片 {i+1}/{len(images)} - 生成动态效果"
                task_status[task_id]["progress"] = 10 + (i * 60 // len(images))
                
                # 使用免费模型生成动态视频片段
                try:
                    ai_video_path = await free_video_generator.generate_video_from_image(
                        image_path=image_path,
                        prompt=text_description,
                        duration=4.0
                    )
                    
                    # 加载生成的视频片段
                    if os.path.exists(ai_video_path) and os.path.getsize(ai_video_path) > 0:
                        clip = mp.VideoFileClip(ai_video_path)
                        clips.append(clip)
                        print(f"免费AI生成视频片段成功: {ai_video_path}")
                    else:
                        raise Exception("生成的视频文件无效")
                        
                except Exception as ai_error:
                    print(f"免费AI生成失败: {ai_error}")
                    # 继续尝试下一个模型或使用本地效果
                    continue
                
            except Exception as e:
                print(f"处理图片 {i} 时出错: {e}")
                continue
        
        if not clips:
            raise Exception("没有成功处理的图片")
        
        task_status[task_id]["status"] = "合成最终视频"
        task_status[task_id]["progress"] = 75
        
        # 合并所有片段
        final_video = mp.concatenate_videoclips(clips, method="compose")
        
        # 处理音频
        if audio_files:
            try:
                audio_clips = []
                for audio_file in audio_files:
                    audio_path = os.path.join(upload_dir, f"audio_{audio_file.filename}")
                    with open(audio_path, "wb") as f:
                        f.write(await audio_file.read())
                    
                    audio_clip = mp.AudioFileClip(audio_path)
                    audio_clips.append(audio_clip)
                
                if audio_clips:
                    # 合并音频
                    combined_audio = mp.concatenate_audioclips(audio_clips)
                    
                    # 调整音频长度匹配视频
                    if combined_audio.duration > final_video.duration:
                        combined_audio = combined_audio.subclip(0, final_video.duration)
                    elif combined_audio.duration < final_video.duration:
                        # 循环音频以匹配视频长度
                        loops_needed = int(final_video.duration / combined_audio.duration) + 1
                        combined_audio = mp.concatenate_audioclips([combined_audio] * loops_needed)
                        combined_audio = combined_audio.subclip(0, final_video.duration)
                    
                    final_video = final_video.set_audio(combined_audio)
                    
            except Exception as e:
                print(f"音频处理失败: {e}")
        
        task_status[task_id]["status"] = "导出视频文件"
        task_status[task_id]["progress"] = 90
        
        # 输出视频
        output_path = f"outputs/free_video_{task_id}.mp4"
        final_video.write_videofile(
            output_path,
            fps=24,
            codec='libx264',
            audio_codec='aac',
            verbose=False,
            logger=None
        )
        
        # 清理资源
        final_video.close()
        for clip in clips:
            clip.close()
        
        task_status[task_id]["status"] = "completed"
        task_status[task_id]["progress"] = 100
        task_status[task_id]["video_url"] = f"/outputs/free_video_{task_id}.mp4"
        
    except Exception as e:
        print(f"免费视频处理失败: {e}")
        task_status[task_id]["status"] = "failed"
        task_status[task_id]["error"] = str(e)

@app.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """获取任务状态"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return task_status[task_id]

if __name__ == "__main__":
    print("启动免费开源AI视频制作工具...")
    print("支持6种免费模型：HuggingFace Spaces, Gradio Spaces, Replicate免费额度等")
    print("完全免费，无需API密钥！")
    uvicorn.run(app, host="0.0.0.0", port=8008)