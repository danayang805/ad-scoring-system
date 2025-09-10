from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from typing import List, Optional
import os
import uuid
import json
from pathlib import Path
from video_agent import VideoCreationAgent
from models import VideoRequest, VideoResponse

app = FastAPI(title="AI视频制作工具", description="帮助设计师制作广告视频素材")

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("static", exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# 初始化视频创建Agent
video_agent = VideoCreationAgent()

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页面"""
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/create-video", response_model=VideoResponse)
async def create_video(
    images: List[UploadFile] = File(...),
    text_description: str = Form(...),
    audio_files: Optional[List[UploadFile]] = File(None)
):
    """创建视频的主要接口"""
    
    # 验证输入
    if len(images) < 1 or len(images) > 10:
        raise HTTPException(status_code=400, detail="图片数量必须在1-10张之间")
    
    if len(text_description) < 100 or len(text_description) > 200:
        raise HTTPException(status_code=400, detail="文本描述必须在100-200字之间")
    
    if audio_files and len(audio_files) > 10:
        raise HTTPException(status_code=400, detail="音频文件不能超过10个")
    
    try:
        # 生成唯一的任务ID
        task_id = str(uuid.uuid4())
        
        # 保存上传的文件
        image_paths = []
        for i, image in enumerate(images):
            image_path = f"uploads/{task_id}_image_{i}.{image.filename.split('.')[-1]}"
            with open(image_path, "wb") as f:
                content = await image.read()
                f.write(content)
            image_paths.append(image_path)
        
        audio_paths = []
        if audio_files:
            for i, audio in enumerate(audio_files):
                if audio.filename:  # 检查是否有文件
                    audio_path = f"uploads/{task_id}_audio_{i}.{audio.filename.split('.')[-1]}"
                    with open(audio_path, "wb") as f:
                        content = await audio.read()
                        f.write(content)
                    audio_paths.append(audio_path)
        
        # 创建视频请求
        video_request = VideoRequest(
            task_id=task_id,
            image_paths=image_paths,
            text_description=text_description,
            audio_paths=audio_paths
        )
        
        # 使用Agent创建视频
        result = await video_agent.create_video(video_request)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"视频创建失败: {str(e)}")

@app.get("/video-status/{task_id}")
async def get_video_status(task_id: str):
    """获取视频创建状态"""
    return await video_agent.get_task_status(task_id)

@app.get("/download-video/{task_id}")
async def download_video(task_id: str):
    """下载生成的视频"""
    video_path = f"outputs/{task_id}_final_video.mp4"
    if os.path.exists(video_path):
        return FileResponse(video_path, media_type="video/mp4", filename=f"video_{task_id}.mp4")
    else:
        raise HTTPException(status_code=404, detail="视频文件不存在")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)