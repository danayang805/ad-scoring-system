from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from typing import List, Optional
import os
import uuid
import asyncio
from pathlib import Path
import uvicorn
import math
import cv2
import numpy as np
from ai_video_generator import ai_video_generator

app = FastAPI(title="AI智能视频制作工具", description="使用AI模型生成自然动态视频效果")

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("static", exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# 任务状态存储
task_status = {}

def create_enhanced_motion_clip(image_path, duration, index, prompt=""):
    """创建增强的动态效果"""
    try:
        import moviepy.editor as mp
        from PIL import Image
        
        # 加载图片
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize((1280, 720), Image.Resampling.LANCZOS)
        img_array = np.array(img)
        
        # 创建基础剪辑
        clip = mp.ImageClip(img_array, duration=duration)
        
        # 根据提示词选择效果
        effects = analyze_prompt_for_effects(prompt)
        
        # 应用多层效果
        for effect in effects[:2]:  # 最多2个效果
            clip = apply_motion_effect(clip, effect, duration)
        
        return clip
        
    except Exception as e:
        print(f"增强动态效果创建失败: {e}")
        # 返回基础效果
        return create_basic_motion_clip(image_path, duration, index)

def analyze_prompt_for_effects(prompt):
    """分析提示词选择效果"""
    prompt_lower = prompt.lower()
    effects = []
    
    if any(word in prompt_lower for word in ["优雅", "高端", "奢华", "elegant", "luxury"]):
        effects.extend(["ken_burns", "breathing"])
    elif any(word in prompt_lower for word in ["活力", "动感", "运动", "dynamic", "energy"]):
        effects.extend(["zoom_pulse", "drift"])
    elif any(word in prompt_lower for word in ["温馨", "温暖", "舒适", "warm", "cozy"]):
        effects.extend(["breathing", "gentle_rotation"])
    elif any(word in prompt_lower for word in ["科技", "现代", "未来", "tech", "modern"]):
        effects.extend(["parallax", "drift"])
    else:
        effects = ["ken_burns", "breathing"]
    
    return effects

def apply_motion_effect(clip, effect_name, duration):
    """应用动态效果"""
    if effect_name == "ken_burns":
        def ken_burns(get_frame, t):
            frame = get_frame(t)
            progress = t / duration
            scale = 1.0 + 0.12 * progress
            
            h, w = frame.shape[:2]
            center = (w//2, h//2)
            M = cv2.getRotationMatrix2D(center, 0, scale)
            M[0, 2] += -25 * progress
            M[1, 2] += -18 * progress
            
            result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
            return result
        
        return clip.fl(ken_burns)
    
    elif effect_name == "breathing":
        def breathing(get_frame, t):
            frame = get_frame(t)
            scale = 1.0 + 0.04 * math.sin(2 * math.pi * t / 3.5)
            
            h, w = frame.shape[:2]
            center = (w//2, h//2)
            M = cv2.getRotationMatrix2D(center, 0, scale)
            
            result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
            return result
        
        return clip.fl(breathing)
    
    elif effect_name == "zoom_pulse":
        def zoom_pulse(get_frame, t):
            frame = get_frame(t)
            pulse = 1.0 + 0.08 * math.sin(4 * math.pi * t / duration)
            
            h, w = frame.shape[:2]
            center = (w//2, h//2)
            M = cv2.getRotationMatrix2D(center, 0, pulse)
            
            result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
            return result
        
        return clip.fl(zoom_pulse)
    
    elif effect_name == "drift":
        def drift(get_frame, t):
            frame = get_frame(t)
            drift_x = 15 * math.sin(t * 0.3)
            drift_y = 10 * math.cos(t * 0.4)
            
            h, w = frame.shape[:2]
            M = np.float32([[1, 0, drift_x], [0, 1, drift_y]])
            
            result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
            return result
        
        return clip.fl(drift)
    
    elif effect_name == "gentle_rotation":
        def gentle_rotation(get_frame, t):
            frame = get_frame(t)
            angle = 1.5 * math.sin(t * 0.5)
            
            h, w = frame.shape[:2]
            center = (w//2, h//2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            
            result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
            return result
        
        return clip.fl(gentle_rotation)
    
    elif effect_name == "parallax":
        def parallax(get_frame, t):
            frame = get_frame(t)
            offset = 8 * math.sin(t * 0.6)
            
            h, w = frame.shape[:2]
            M = np.float32([[1, 0, offset], [0, 1, 0]])
            
            result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
            return result
        
        return clip.fl(parallax)
    
    return clip

def create_basic_motion_clip(image_path, duration, index):
    """创建基础动态效果作为备选"""
    try:
        import moviepy.editor as mp
        from PIL import Image
        
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize((1280, 720), Image.Resampling.LANCZOS)
        img_array = np.array(img)
        
        clip = mp.ImageClip(img_array, duration=duration)
        
        # 交替使用不同效果
        if index % 2 == 0:
            # 肯·伯恩斯效果
            def ken_burns(get_frame, t):
                frame = get_frame(t)
                progress = t / duration
                scale = 1.0 + 0.1 * progress
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, 0, scale)
                M[0, 2] += -20 * progress
                M[1, 2] += -15 * progress
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            clip = clip.fl(ken_burns)
        else:
            # 呼吸效果
            def breathing(get_frame, t):
                frame = get_frame(t)
                scale = 1.0 + 0.03 * math.sin(2 * math.pi * t / 3.0)
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, 0, scale)
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            clip = clip.fl(breathing)
        
        return clip
        
    except Exception as e:
        print(f"基础动态效果创建失败: {e}")
        import moviepy.editor as mp
        from PIL import Image
        
        img = Image.open(image_path)
        img_array = np.array(img.resize((1280, 720)))
        return mp.ImageClip(img_array, duration=duration)

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页面"""
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🤖 AI智能视频制作工具</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 900px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #ff6b6b, #feca57);
                color: white;
                padding: 30px;
                text-align: center;
            }
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            .header p {
                font-size: 1.2em;
                opacity: 0.9;
            }
            .ai-features {
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                color: white;
                padding: 20px;
                margin: 20px;
                border-radius: 15px;
                text-align: center;
            }
            .ai-features h3 {
                margin-bottom: 15px;
                font-size: 1.5em;
            }
            .features-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-top: 15px;
            }
            .feature-item {
                background: rgba(255,255,255,0.1);
                padding: 15px;
                border-radius: 10px;
                backdrop-filter: blur(10px);
            }
            .form-container {
                padding: 30px;
            }
            .form-group {
                margin-bottom: 25px;
            }
            .form-group label {
                display: block;
                margin-bottom: 8px;
                font-weight: 600;
                color: #333;
                font-size: 1.1em;
            }
            .form-control {
                width: 100%;
                padding: 12px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                font-size: 16px;
                transition: all 0.3s ease;
            }
            .form-control:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }
            textarea.form-control {
                resize: vertical;
                min-height: 100px;
            }
            .file-upload {
                border: 2px dashed #ccc;
                border-radius: 10px;
                padding: 20px;
                text-align: center;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            .file-upload:hover {
                border-color: #667eea;
                background-color: #f8f9ff;
            }
            .file-upload.dragover {
                border-color: #667eea;
                background-color: #f0f4ff;
            }
            .btn {
                background: linear-gradient(135deg, #667eea, #764ba2);
                color: white;
                border: none;
                padding: 15px 30px;
                border-radius: 25px;
                font-size: 18px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                width: 100%;
                margin-top: 20px;
            }
            .btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            .btn:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            .progress-container {
                margin-top: 20px;
                display: none;
            }
            .progress-bar {
                width: 100%;
                height: 20px;
                background-color: #f0f0f0;
                border-radius: 10px;
                overflow: hidden;
            }
            .progress-fill {
                height: 100%;
                background: linear-gradient(90deg, #667eea, #764ba2);
                width: 0%;
                transition: width 0.3s ease;
            }
            .status-text {
                margin-top: 10px;
                text-align: center;
                font-weight: 600;
                color: #333;
            }
            .image-preview {
                display: flex;
                flex-wrap: wrap;
                gap: 10px;
                margin-top: 15px;
            }
            .image-preview img {
                width: 100px;
                height: 100px;
                object-fit: cover;
                border-radius: 8px;
                border: 2px solid #e0e0e0;
                transition: all 0.3s ease;
            }
            .image-preview img:hover {
                border-color: #667eea;
                transform: scale(1.05);
            }
            .video-preview {
                margin-top: 30px;
                text-align: center;
                display: none;
            }
            .video-preview video {
                max-width: 100%;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            .video-actions {
                margin-top: 20px;
                display: flex;
                gap: 15px;
                justify-content: center;
            }
            .btn-secondary {
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                padding: 12px 25px;
                border-radius: 20px;
                text-decoration: none;
                color: white;
                font-weight: 600;
                transition: all 0.3s ease;
            }
            .btn-secondary:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 16px rgba(116, 185, 255, 0.3);
            }
            .char-count {
                text-align: right;
                font-size: 0.9em;
                color: #666;
                margin-top: 5px;
            }
            .ai-badge {
                display: inline-block;
                background: linear-gradient(135deg, #ff6b6b, #feca57);
                color: white;
                padding: 5px 12px;
                border-radius: 15px;
                font-size: 0.9em;
                font-weight: 600;
                margin-left: 10px;
            }
            .model-info {
                background: #f8f9fa;
                border-radius: 10px;
                padding: 15px;
                margin-top: 15px;
                border-left: 4px solid #667eea;
            }
            .model-info h4 {
                color: #667eea;
                margin-bottom: 10px;
            }
            .model-list {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 10px;
            }
            .model-item {
                background: white;
                padding: 10px;
                border-radius: 8px;
                border: 1px solid #e0e0e0;
            }
            .model-available {
                color: #28a745;
                font-weight: 600;
            }
            .model-unavailable {
                color: #dc3545;
                font-weight: 600;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🤖 AI智能视频制作工具</h1>
                <p>使用先进AI模型，将静态图片转换为生动的微动视频</p>
            </div>
            
            <div class="ai-features">
                <h3>🚀 AI驱动的动态效果</h3>
                <div class="features-grid">
                    <div class="feature-item">
                        <strong>🎬 Stable Video Diffusion</strong><br>
                        高质量图生视频模型
                    </div>
                    <div class="feature-item">
                        <strong>🌊 智能动态分析</strong><br>
                        根据描述自动选择效果
                    </div>
                    <div class="feature-item">
                        <strong>✨ 自然微动效果</strong><br>
                        真实的动态视觉体验
                    </div>
                    <div class="feature-item">
                        <strong>🎯 11种AI模型</strong><br>
                        Stable Video, RunwayML, Pika, Luma等
                    </div>
                </div>
            </div>
            
            <div class="form-container">
                <form id="videoForm" enctype="multipart/form-data">
                    <div class="form-group">
                        <label for="images">📸 上传图片 (1-10张) <span class="ai-badge">AI增强</span></label>
                        <div class="file-upload" onclick="document.getElementById('images').click()">
                            <input type="file" id="images" name="images" multiple accept="image/*" style="display: none;">
                            <p>点击选择图片或拖拽到此处</p>
                            <small>支持 JPG, PNG, GIF 格式</small>
                        </div>
                        <div id="imagePreview" class="image-preview"></div>
                    </div>
                    
                    <div class="form-group">
                        <label for="text">📝 视频描述 <span class="ai-badge">智能分析</span></label>
                        <textarea id="text" name="text" class="form-control" 
                                placeholder="描述您想要的视频风格和内容，AI将根据描述选择最适合的动态效果...&#10;&#10;例如：&#10;• 优雅高端的产品展示&#10;• 活力动感的运动场景&#10;• 温馨舒适的生活画面&#10;• 科技感十足的未来风格" 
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
                        <h4>🤖 支持的AI模型 (11种)</h4>
                        <div id="modelList" class="model-list">
                            <!-- 模型信息将通过JavaScript动态加载 -->
                            <div class="model-item">
                                <strong>🔄 正在检测可用模型...</strong><br>
                                <span class="model-available">请稍候</span>
                            </div>
                        </div>
                        <div style="margin-top: 15px; padding: 10px; background: #e3f2fd; border-radius: 8px; font-size: 0.9em;">
                            <strong>💡 提示：</strong> 系统会自动选择最佳可用模型。如需使用商业模型，请配置相应的API密钥。
                        </div>
                    </div>
                    
                    <button type="submit" class="btn" id="submitBtn">
                        🚀 开始AI视频制作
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
                    charCount.style.color = '#dc3545';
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
                document.getElementById('submitBtn').textContent = '🤖 AI正在处理中...';
                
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
                document.getElementById('submitBtn').textContent = '🚀 开始AI视频制作';
            }
            
            // 加载可用模型信息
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
                        
                        // 根据模型类型添加图标
                        let typeIcon = '🤖';
                        if (model.type === 'commercial') typeIcon = '💎';
                        else if (model.type === 'open_source') typeIcon = '🔓';
                        else if (model.type === 'free_api') typeIcon = '🆓';
                        else if (model.type === 'local') typeIcon = '💻';
                        else if (model.type === 'diffusion') typeIcon = '🌊';
                        else if (model.type === 'api_platform') typeIcon = '🌐';
                        
                        // 质量标识
                        let qualityBadge = '';
                        if (model.quality === '极高') qualityBadge = '<span style="background:#ff6b6b;color:white;padding:2px 6px;border-radius:10px;font-size:0.8em;">极高</span>';
                        else if (model.quality === '高') qualityBadge = '<span style="background:#feca57;color:white;padding:2px 6px;border-radius:10px;font-size:0.8em;">高</span>';
                        else if (model.quality === '中高') qualityBadge = '<span style="background:#48dbfb;color:white;padding:2px 6px;border-radius:10px;font-size:0.8em;">中高</span>';
                        else if (model.quality === '中') qualityBadge = '<span style="background:#0abde3;color:white;padding:2px 6px;border-radius:10px;font-size:0.8em;">中</span>';
                        
                        modelItem.innerHTML = `
                            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 5px;">
                                <strong>${typeIcon} ${model.name}</strong>
                                ${qualityBadge}
                            </div>
                            <small style="color: #666;">${model.description}</small><br>
                            <div style="margin-top: 8px;">
                                <span class="${statusClass}">${statusIcon} ${statusText}</span>
                            </div>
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
    """获取可用的AI模型列表"""
    return ai_video_generator.get_available_models()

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
    asyncio.create_task(process_ai_video_async(task_id, images, text, audio))
    
    return {"task_id": task_id, "message": "视频制作任务已开始"}

async def process_ai_video_async(task_id: str, images: List[UploadFile], text_description: str, audio_files: List[UploadFile]):
    """异步处理AI视频生成"""
    try:
        import moviepy.editor as mp
        from PIL import Image
        
        # 创建上传目录
        upload_dir = f"uploads/{task_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        task_status[task_id]["status"] = "初始化AI模型"
        task_status[task_id]["progress"] = 5
        
        # 使用AI模型处理图片，创建视频片段
        clips = []
        for i, image_file in enumerate(images):
            try:
                # 保存上传的图片
                image_path = os.path.join(upload_dir, f"image_{i}_{image_file.filename}")
                with open(image_path, "wb") as f:
                    f.write(await image_file.read())
                
                task_status[task_id]["status"] = f"AI处理图片 {i+1}/{len(images)} - 生成自然动态效果"
                task_status[task_id]["progress"] = 10 + (i * 60 // len(images))
                
                # 使用AI模型生成动态视频片段
                try:
                    ai_video_path = await ai_video_generator.generate_video_from_image(
                        image_path=image_path,
                        prompt=text_description,
                        duration=4.0,
                        model_preference="auto"
                    )
                    
                    # 加载AI生成的视频片段
                    if os.path.exists(ai_video_path) and os.path.getsize(ai_video_path) > 0:
                        clip = mp.VideoFileClip(ai_video_path)
                        clips.append(clip)
                        print(f"AI生成视频片段成功: {ai_video_path}")
                    else:
                        raise Exception("AI生成的视频文件无效")
                        
                except Exception as ai_error:
                    print(f"AI生成失败，使用增强动态效果: {ai_error}")
                    # 如果AI生成失败，使用增强的传统动态效果
                    clip = create_enhanced_motion_clip(image_path, 4.0, i, text_description)
                    clips.append(clip)
                
            except Exception as e:
                print(f"处理图片 {i} 时出错: {e}")
                # 备选方案：使用基础动态效果
                try:
                    clip = create_basic_motion_clip(image_path, 4.0, i)
                    clips.append(clip)
                except:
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
        output_path = f"outputs/video_{task_id}.mp4"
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
        task_status[task_id]["video_url"] = f"/outputs/video_{task_id}.mp4"
        
    except Exception as e:
        print(f"视频处理失败: {e}")
        task_status[task_id]["status"] = "failed"
        task_status[task_id]["error"] = str(e)

@app.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """获取任务状态"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return task_status[task_id]

if __name__ == "__main__":
    print("启动多模型AI智能视频制作工具...")
    print("支持11种AI模型：Stable Video, RunwayML, Pika, Luma, ZeroScope, AnimateDiff等")
    uvicorn.run(app, host="0.0.0.0", port=8007)