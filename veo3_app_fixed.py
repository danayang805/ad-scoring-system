from fastapi import FastAPI, File, UploadFile, Form, HTTPException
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
        /* 样式保持不变 */
    </style>
</head>
<body>
    <!-- HTML内容保持不变 -->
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
    image_paths = []
    audio_paths = []
    
    try:
        # 更新状态
        task_status[task_id].update({
            "progress": 10,
            "message": "📁 保存上传的文件..."
        })
        
        # 保存上传的图片
        for i, image in enumerate(images):
            filename = f"{task_id}_image_{i}.{image.filename.split('.')[-1]}"
            file_path = os.path.join("uploads", filename)
            
            # 确保文件内容被完整读取后再关闭
            content = await image.read()
            with open(file_path, "wb") as f:
                f.write(content)
            
            image_paths.append(file_path)
        
        # 保存音频文件（如果有）
        if audio:  # 确保audio不是None
            for i, audio_file in enumerate(audio):
                filename = f"{task_id}_audio_{i}.{audio_file.filename.split('.')[-1]}"
                file_path = os.path.join("uploads", filename)
                
                # 确保文件内容被完整读取后再关闭
                content = await audio_file.read()
                with open(file_path, "wb") as f:
                    f.write(content)
                
                audio_paths.append(file_path)
        
        # 使用VEO 3生成视频
        output_path = os.path.join("outputs", f"{task_id}_veo3_video.mp4")
        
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
        for path in image_paths:
            if os.path.exists(path):
                os.remove(path)
        for path in audio_paths:
            if os.path.exists(path):
                os.remove(path)

if __name__ == "__main__":
    print("🚀 启动VEO 3 AI视频制作工具...")
    print("🌐 访问地址: http://localhost:8009")
    print("🤖 集成Google VEO 3最先进的视频生成技术")
    
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8011)