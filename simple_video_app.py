from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from typing import List, Optional
import os
import uuid
import asyncio
from pathlib import Path
import uvicorn

app = FastAPI(title="AI视频制作工具", description="帮助设计师制作广告视频素材")

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("static", exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# 任务状态存储
task_status = {}

def create_dynamic_motion_clip(clip, index, description):
    """创建AI驱动的动态微动视频片段"""
    import moviepy.editor as mp
    import random
    import math
    import cv2
    
    # 根据描述和索引选择动态效果
    effects = analyze_motion_style(description, index)
    
    # 应用多种动态效果
    dynamic_clip = clip
    
    for effect in effects:
        if effect == "ken_burns":
            dynamic_clip = apply_ken_burns_effect(dynamic_clip)
        elif effect == "parallax":
            dynamic_clip = apply_parallax_effect(dynamic_clip)
        elif effect == "breathing":
            dynamic_clip = apply_breathing_effect(dynamic_clip)
        elif effect == "drift":
            dynamic_clip = apply_drift_effect(dynamic_clip)
        elif effect == "zoom_pulse":
            dynamic_clip = apply_zoom_pulse_effect(dynamic_clip)
        elif effect == "subtle_rotate":
            dynamic_clip = apply_subtle_rotation(dynamic_clip)
    
    return dynamic_clip

def analyze_motion_style(description, index):
    """基于文本描述分析适合的动态效果"""
    effects = []
    desc_lower = description.lower()
    
    # 根据关键词智能选择效果
    if any(word in desc_lower for word in ["优雅", "高端", "奢华", "精致"]):
        effects.extend(["ken_burns", "breathing"])
    elif any(word in desc_lower for word in ["活力", "动感", "青春", "运动"]):
        effects.extend(["zoom_pulse", "drift"])
    elif any(word in desc_lower for word in ["温馨", "温暖", "家庭", "舒适"]):
        effects.extend(["breathing", "subtle_rotate"])
    elif any(word in desc_lower for word in ["科技", "现代", "未来", "创新"]):
        effects.extend(["parallax", "drift"])
    else:
        # 默认效果组合
        all_effects = ["ken_burns", "breathing", "drift", "zoom_pulse"]
        effects = [all_effects[index % len(all_effects)]]
    
    # 确保每个片段至少有一个效果
    if not effects:
        effects = ["ken_burns"]
    
    return effects[:2]  # 最多应用2个效果

def apply_ken_burns_effect(clip):
    """肯·伯恩斯效果 - 缓慢缩放和平移"""
    import moviepy.editor as mp
    
    def ken_burns_transform(get_frame, t):
        # 计算缩放和平移参数
        progress = t / clip.duration
        
        # 缓慢放大 (1.0 到 1.15)
        scale = 1.0 + 0.15 * progress
        
        # 轻微平移
        dx = -30 * progress  # 向左平移
        dy = -20 * progress  # 向上平移
        
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        # 应用变换
        import cv2
        M = cv2.getRotationMatrix2D((w/2, h/2), 0, scale)
        M[0, 2] += dx
        M[1, 2] += dy
        
        transformed = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return transformed
    
    return clip.fl(ken_burns_transform)

def apply_parallax_effect(clip):
    """视差效果 - 创建深度感"""
    import moviepy.editor as mp
    
    def parallax_transform(get_frame, t):
        progress = t / clip.duration
        
        # 创建轻微的视差移动
        offset = int(10 * math.sin(progress * math.pi * 2))
        
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        # 应用水平偏移
        import cv2
        M = np.float32([[1, 0, offset], [0, 1, 0]])
        transformed = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return transformed
    
    return clip.fl(parallax_transform)

def apply_breathing_effect(clip):
    """呼吸效果 - 轻微的缩放脉动"""
    import moviepy.editor as mp
    
    def breathing_transform(get_frame, t):
        # 创建呼吸般的缩放效果
        breath_cycle = 3.0  # 3秒一个周期
        scale_amplitude = 0.05  # 缩放幅度
        
        scale = 1.0 + scale_amplitude * math.sin(2 * math.pi * t / breath_cycle)
        
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        import cv2
        M = cv2.getRotationMatrix2D((w/2, h/2), 0, scale)
        transformed = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return transformed
    
    return clip.fl(breathing_transform)

def apply_drift_effect(clip):
    """漂移效果 - 轻微的随机移动"""
    import moviepy.editor as mp
    
    def drift_transform(get_frame, t):
        # 创建轻微的漂移效果
        drift_speed = 0.5
        dx = 15 * math.sin(drift_speed * t) * math.cos(drift_speed * t * 0.7)
        dy = 10 * math.cos(drift_speed * t) * math.sin(drift_speed * t * 0.3)
        
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        import cv2
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        transformed = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return transformed
    
    return clip.fl(drift_transform)

def apply_zoom_pulse_effect(clip):
    """缩放脉冲效果 - 有节奏的缩放"""
    import moviepy.editor as mp
    
    def zoom_pulse_transform(get_frame, t):
        # 创建有节奏的缩放脉冲
        pulse_frequency = 1.5  # 1.5秒一个脉冲
        scale_range = 0.08
        
        pulse = math.sin(2 * math.pi * t / pulse_frequency)
        scale = 1.0 + scale_range * pulse * pulse  # 平方使效果更明显
        
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        import cv2
        M = cv2.getRotationMatrix2D((w/2, h/2), 0, scale)
        transformed = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return transformed
    
    return clip.fl(zoom_pulse_transform)

def apply_subtle_rotation(clip):
    """轻微旋转效果"""
    import moviepy.editor as mp
    
    def rotation_transform(get_frame, t):
        # 创建轻微的旋转摆动
        max_angle = 1.5  # 最大旋转角度
        rotation_period = 4.0  # 旋转周期
        
        angle = max_angle * math.sin(2 * math.pi * t / rotation_period)
        
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        import cv2
        M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1.0)
        transformed = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return transformed
    
    return clip.fl(rotation_transform)

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页面"""
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI视频制作工具</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 800px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            }
            h1 {
                text-align: center;
                color: #333;
                margin-bottom: 30px;
                font-size: 2.5em;
            }
            .form-group {
                margin-bottom: 25px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                font-weight: 600;
                color: #555;
            }
            input[type="file"], textarea {
                width: 100%;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 10px;
                font-size: 16px;
                transition: border-color 0.3s;
            }
            input[type="file"]:focus, textarea:focus {
                outline: none;
                border-color: #667eea;
            }
            textarea {
                height: 120px;
                resize: vertical;
            }
            .btn {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px 30px;
                border: none;
                border-radius: 10px;
                font-size: 18px;
                cursor: pointer;
                width: 100%;
                transition: transform 0.3s;
            }
            .btn:hover {
                transform: translateY(-2px);
            }
            .status {
                margin-top: 20px;
                padding: 15px;
                border-radius: 10px;
                display: none;
            }
            .status.success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .status.error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .status.info {
                background: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }
            .progress {
                width: 100%;
                height: 20px;
                background: #f0f0f0;
                border-radius: 10px;
                overflow: hidden;
                margin-top: 10px;
            }
            .progress-bar {
                height: 100%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                width: 0%;
                transition: width 0.3s;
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
                border: 2px solid #ddd;
                transition: border-color 0.3s;
            }
            .image-preview img:hover {
                border-color: #667eea;
            }
            .video-preview {
                margin-top: 30px;
                padding: 20px;
                background: #f8f9fa;
                border-radius: 15px;
                text-align: center;
            }
            .video-preview h3 {
                margin-bottom: 15px;
                color: #333;
            }
            .video-actions {
                margin-top: 15px;
            }
            .ai-features {
                margin-top: 15px;
                padding: 15px;
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                border-radius: 10px;
                border-left: 4px solid #667eea;
            }
            .ai-features h4 {
                margin: 0 0 10px 0;
                color: #667eea;
                font-size: 16px;
            }
            .feature-tags {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                margin-bottom: 10px;
            }
            .tag {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 4px 8px;
                border-radius: 15px;
                font-size: 12px;
                font-weight: 500;
            }
            .ai-description {
                font-size: 13px;
                color: #666;
                margin: 0;
                line-height: 1.4;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎬 AI动态视频制作工具</h1>
            <p style="text-align: center; color: #666; margin-bottom: 30px; font-size: 16px;">
                ✨ 智能微动效果 • 让静态图片变成生动视频 • AI驱动的动态生成
            </p>
            <form id="videoForm" enctype="multipart/form-data">
                <div class="form-group">
                    <label for="images">📸 选择图片 (1-10张):</label>
                    <input type="file" id="images" name="images" multiple accept="image/*" required>
                    <div id="imagePreview" class="image-preview"></div>
                </div>
                
                <div class="form-group">
                    <label for="text">📝 文本描述 (最多200字):</label>
                    <textarea id="text" name="text" placeholder="请输入您想要制作的视频描述，包括风格、主题、情感等...&#10;&#10;💡 AI提示：使用关键词如'优雅'、'活力'、'温馨'、'科技'等，AI会自动选择匹配的动态效果！" required></textarea>
                    <small id="textCount">0/200 字</small>
                    <div class="ai-features">
                        <h4>🤖 AI动态效果</h4>
                        <div class="feature-tags">
                            <span class="tag">肯·伯恩斯缩放</span>
                            <span class="tag">视差深度</span>
                            <span class="tag">呼吸脉动</span>
                            <span class="tag">智能漂移</span>
                            <span class="tag">缩放脉冲</span>
                            <span class="tag">轻微旋转</span>
                        </div>
                        <p class="ai-description">AI会根据您的文本描述自动选择最适合的动态效果，让静态图片变成生动的微动视频！</p>
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="audio">🎵 音频文件 (可选，最多10个):</label>
                    <input type="file" id="audio" name="audio" multiple accept="audio/*">
                </div>
                
                <button type="submit" class="btn">🚀 开始制作视频</button>
            </form>
            
            <div id="status" class="status">
                <div id="statusText"></div>
                <div class="progress">
                    <div id="progressBar" class="progress-bar"></div>
                </div>
            </div>
            
            <div id="videoPreview" class="video-preview" style="display: none;">
                <h3>🎬 视频预览</h3>
                <video id="previewVideo" controls width="100%" style="max-width: 600px; border-radius: 10px;">
                    您的浏览器不支持视频播放。
                </video>
                <div class="video-actions">
                    <a id="downloadLink" class="btn" style="display: inline-block; text-decoration: none; margin-top: 10px;">📥 下载视频</a>
                </div>
            </div>
        </div>

        <script>
            const form = document.getElementById('videoForm');
            const status = document.getElementById('status');
            const statusText = document.getElementById('statusText');
            const progressBar = document.getElementById('progressBar');
            const textArea = document.getElementById('text');
            const textCount = document.getElementById('textCount');

            // 文本计数
            textArea.addEventListener('input', function() {
                const count = this.value.length;
                textCount.textContent = count + '/200 字';
                textCount.style.color = count > 200 ? 'red' : 'green';
            });

            // 图片预览
            document.getElementById('images').addEventListener('change', function(e) {
                const preview = document.getElementById('imagePreview');
                preview.innerHTML = '';
                
                for (let i = 0; i < e.target.files.length; i++) {
                    const file = e.target.files[i];
                    if (file.type.startsWith('image/')) {
                        const reader = new FileReader();
                        reader.onload = function(e) {
                            const img = document.createElement('img');
                            img.src = e.target.result;
                            img.title = file.name;
                            preview.appendChild(img);
                        };
                        reader.readAsDataURL(file);
                    }
                }
            });

            form.addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const formData = new FormData();
                const images = document.getElementById('images').files;
                const text = document.getElementById('text').value;
                const audio = document.getElementById('audio').files;

                // 验证输入
                if (images.length < 1 || images.length > 10) {
                    showStatus('error', '请选择1-10张图片');
                    return;
                }

                if (text.length === 0) {
                    showStatus('error', '请输入文本描述');
                    return;
                }

                if (text.length > 200) {
                    showStatus('error', '文本描述不能超过200字');
                    return;
                }

                if (audio.length > 10) {
                    showStatus('error', '音频文件不能超过10个');
                    return;
                }

                // 添加文件到FormData
                for (let i = 0; i < images.length; i++) {
                    formData.append('images', images[i]);
                }
                formData.append('text_description', text);
                for (let i = 0; i < audio.length; i++) {
                    formData.append('audio_files', audio[i]);
                }

                try {
                    showStatus('info', '正在上传文件和处理...');
                    updateProgress(10);

                    const response = await fetch('/create-video', {
                        method: 'POST',
                        body: formData
                    });

                    if (response.ok) {
                        const result = await response.json();
                        showStatus('info', '视频制作已开始，正在处理...');
                        
                        // 开始轮询任务状态
                        pollTaskStatus(result.task_id);
                    } else {
                        let errorMessage = '制作失败';
                        try {
                            const error = await response.json();
                            errorMessage = '制作失败: ' + (error.detail || error.message || '未知错误');
                        } catch (e) {
                            errorMessage = '制作失败: 服务器响应错误';
                        }
                        showStatus('error', errorMessage);
                    }
                } catch (error) {
                    showStatus('error', '网络错误: ' + error.message);
                }
            });

            function showStatus(type, message) {
                status.className = 'status ' + type;
                status.style.display = 'block';
                statusText.innerHTML = message;
            }

            function updateProgress(percent) {
                progressBar.style.width = percent + '%';
            }

            // 轮询任务状态
            async function pollTaskStatus(taskId) {
                const pollInterval = setInterval(async () => {
                    try {
                        const response = await fetch('/video-status/' + taskId);
                        if (response.ok) {
                            const status = await response.json();
                            
                            showStatus('info', status.message);
                            updateProgress(status.progress || 0);
                            
                            if (status.status === 'completed') {
                                clearInterval(pollInterval);
                                showStatus('success', '视频制作完成！');
                                showVideoPreview(taskId);
                            } else if (status.status === 'failed') {
                                clearInterval(pollInterval);
                                showStatus('error', status.message);
                            }
                        }
                    } catch (error) {
                        console.error('轮询状态失败:', error);
                    }
                }, 2000); // 每2秒检查一次状态
            }

            // 显示视频预览
            function showVideoPreview(taskId) {
                const videoPreview = document.getElementById('videoPreview');
                const previewVideo = document.getElementById('previewVideo');
                const downloadLink = document.getElementById('downloadLink');
                
                // 设置视频源
                previewVideo.src = '/outputs/' + taskId + '_final_video.mp4';
                
                // 设置下载链接
                downloadLink.href = '/download-video/' + taskId;
                downloadLink.download = 'video_' + taskId + '.mp4';
                
                // 显示预览区域
                videoPreview.style.display = 'block';
                
                // 滚动到预览区域
                videoPreview.scrollIntoView({ behavior: 'smooth' });
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/create-video")
async def create_video(
    images: List[UploadFile] = File(...),
    text_description: str = Form(...),
    audio_files: Optional[List[UploadFile]] = File(None)
):
    """创建视频的主要接口"""
    
    # 验证输入
    if len(images) < 1 or len(images) > 10:
        raise HTTPException(status_code=400, detail="图片数量必须在1-10张之间")
    
    if not text_description.strip():
        raise HTTPException(status_code=400, detail="请输入文本描述")
    
    if len(text_description) > 200:
        raise HTTPException(status_code=400, detail="文本描述不能超过200字")
    
    if audio_files and len(audio_files) > 10:
        raise HTTPException(status_code=400, detail="音频文件不能超过10个")
    
    try:
        # 生成唯一的任务ID
        task_id = str(uuid.uuid4())
        
        # 保存上传的文件
        image_paths = []
        for i, image in enumerate(images):
            if image.filename:
                image_path = f"uploads/{task_id}_image_{i}.{image.filename.split('.')[-1]}"
                with open(image_path, "wb") as f:
                    content = await image.read()
                    f.write(content)
                image_paths.append(image_path)
        
        audio_paths = []
        if audio_files:
            for i, audio in enumerate(audio_files):
                if audio.filename:
                    audio_path = f"uploads/{task_id}_audio_{i}.{audio.filename.split('.')[-1]}"
                    with open(audio_path, "wb") as f:
                        content = await audio.read()
                        f.write(content)
                    audio_paths.append(audio_path)
        
        # 更新任务状态
        task_status[task_id] = {
            "status": "processing",
            "progress": 0,
            "message": "开始处理..."
        }
        
        # 异步处理视频创建
        asyncio.create_task(process_video_async(task_id, image_paths, text_description, audio_paths))
        
        return {
            "task_id": task_id,
            "status": "processing",
            "message": "视频制作已开始，请稍候..."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"视频创建失败: {str(e)}")

async def process_video_async(task_id: str, image_paths: List[str], text_description: str, audio_paths: List[str]):
    """异步处理视频创建"""
    try:
        import moviepy.editor as mp
        from PIL import Image
        import numpy as np
        import cv2
        import math
        
        task_status[task_id]["message"] = "正在处理图片..."
        task_status[task_id]["progress"] = 20
        await asyncio.sleep(1)
        
        # 处理图片，创建动态微动视频片段
        clips = []
        duration_per_image = 4.0  # 每张图片显示4秒
        
        for i, img_path in enumerate(image_paths):
            try:
                # 加载并调整图片尺寸
                img = Image.open(img_path)
                img = img.convert('RGB')
                
                # 调整到标准尺寸
                img = img.resize((1280, 720), Image.Resampling.LANCZOS)
                
                # 转换为numpy数组
                img_array = np.array(img)
                
                # 创建基础视频片段
                base_clip = mp.ImageClip(img_array, duration=duration_per_image)
                
                # 应用AI动态效果
                dynamic_clip = create_dynamic_motion_clip(base_clip, i, text_description)
                
                # 添加淡入淡出效果
                if i == 0:
                    dynamic_clip = dynamic_clip.fadein(0.5)
                if i == len(image_paths) - 1:
                    dynamic_clip = dynamic_clip.fadeout(0.5)
                
                clips.append(dynamic_clip)
                
                task_status[task_id]["progress"] = 20 + (i + 1) * 40 // len(image_paths)
                await asyncio.sleep(0.8)
                
            except Exception as e:
                print(f"处理图片 {img_path} 失败: {e}")
                continue
        
        if not clips:
            raise Exception("没有成功处理的图片")
        
        task_status[task_id]["message"] = "正在合成视频..."
        task_status[task_id]["progress"] = 70
        await asyncio.sleep(1)
        
        # 合并所有片段
        final_video = mp.concatenate_videoclips(clips, method="compose")
        
        # 如果有音频文件，添加背景音乐
        if audio_paths:
            try:
                audio_clip = mp.AudioFileClip(audio_paths[0])
                # 调整音频长度匹配视频
                if audio_clip.duration > final_video.duration:
                    audio_clip = audio_clip.subclip(0, final_video.duration)
                else:
                    # 如果音频较短，循环播放
                    audio_clip = mp.afx.audio_loop(audio_clip, duration=final_video.duration)
                
                final_video = final_video.set_audio(audio_clip)
                task_status[task_id]["message"] = "正在添加音频..."
                task_status[task_id]["progress"] = 85
                await asyncio.sleep(1)
            except Exception as e:
                print(f"音频处理失败: {e}")
        
        # 输出视频文件
        output_path = f"outputs/{task_id}_final_video.mp4"
        task_status[task_id]["message"] = "正在导出视频..."
        task_status[task_id]["progress"] = 90
        
        # 导出视频
        final_video.write_videofile(
            output_path,
            fps=24,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            verbose=False,
            logger=None
        )
        
        # 清理资源
        final_video.close()
        for clip in clips:
            clip.close()
        
        task_status[task_id]["status"] = "completed"
        task_status[task_id]["progress"] = 100
        task_status[task_id]["message"] = "视频制作完成！"
        task_status[task_id]["output_path"] = output_path
        
    except Exception as e:
        task_status[task_id]["status"] = "failed"
        task_status[task_id]["message"] = f"处理失败: {str(e)}"
        print(f"视频处理错误: {e}")

@app.get("/video-status/{task_id}")
async def get_video_status(task_id: str):
    """获取视频创建状态"""
    if task_id in task_status:
        return task_status[task_id]
    else:
        raise HTTPException(status_code=404, detail="任务不存在")

@app.get("/download-video/{task_id}")
async def download_video(task_id: str):
    """下载生成的视频"""
    video_path = f"outputs/{task_id}_final_video.mp4"
    if os.path.exists(video_path):
        return FileResponse(video_path, media_type="video/mp4", filename=f"video_{task_id}.mp4")
    else:
        raise HTTPException(status_code=404, detail="视频文件不存在")

if __name__ == "__main__":
    print("启动AI动态视频制作工具...")
    uvicorn.run(app, host="0.0.0.0", port=8004)