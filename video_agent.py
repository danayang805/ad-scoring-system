import asyncio
import os
import json
from typing import List, Dict, Any
from pathlib import Path
import uuid
from datetime import datetime

from models import VideoRequest, VideoResponse, TaskStatus, AgentStep
from video_processors import (
    ImageProcessor,
    TextProcessor, 
    AudioProcessor,
    VideoComposer,
    EffectsProcessor
)

class VideoCreationAgent:
    """视频创建Agent - 协调整个视频制作工作流"""
    
    def __init__(self):
        self.tasks: Dict[str, Dict] = {}
        self.image_processor = ImageProcessor()
        self.text_processor = TextProcessor()
        self.audio_processor = AudioProcessor()
        self.video_composer = VideoComposer()
        self.effects_processor = EffectsProcessor()
        
    async def create_video(self, request: VideoRequest) -> VideoResponse:
        """创建视频的主要方法"""
        
        # 初始化任务状态
        self.tasks[request.task_id] = {
            "status": TaskStatus.PROCESSING,
            "progress": 0,
            "steps": [],
            "start_time": datetime.now(),
            "request": request
        }
        
        # 异步执行视频创建流程
        asyncio.create_task(self._execute_video_creation(request))
        
        return VideoResponse(
            task_id=request.task_id,
            status=TaskStatus.PROCESSING,
            message="视频创建任务已开始",
            progress=0
        )
    
    async def _execute_video_creation(self, request: VideoRequest):
        """执行视频创建的完整工作流"""
        
        try:
            # 步骤1: 图片预处理
            await self._update_progress(request.task_id, 10, "开始处理图片...")
            processed_images = await self.image_processor.process_images(
                request.image_paths, request.task_id
            )
            await self._add_step(request.task_id, "图片处理", "完成图片预处理和优化", TaskStatus.COMPLETED, 20)
            
            # 步骤2: 文本分析和场景规划
            await self._update_progress(request.task_id, 30, "分析文本内容...")
            scene_plan = await self.text_processor.analyze_and_plan(
                request.text_description, len(processed_images)
            )
            await self._add_step(request.task_id, "文本分析", "完成文本分析和场景规划", TaskStatus.COMPLETED, 40)
            
            # 步骤3: 音频处理（如果有）
            processed_audio = None
            if request.audio_paths:
                await self._update_progress(request.task_id, 50, "处理音频文件...")
                processed_audio = await self.audio_processor.process_audio(
                    request.audio_paths, request.task_id
                )
                await self._add_step(request.task_id, "音频处理", "完成音频处理和同步", TaskStatus.COMPLETED, 60)
            
            # 步骤4: 视频合成
            await self._update_progress(request.task_id, 70, "合成视频...")
            base_video = await self.video_composer.compose_video(
                processed_images, scene_plan, processed_audio, request.task_id
            )
            await self._add_step(request.task_id, "视频合成", "完成基础视频合成", TaskStatus.COMPLETED, 80)
            
            # 步骤5: 添加特效和后期处理
            await self._update_progress(request.task_id, 90, "添加特效...")
            final_video = await self.effects_processor.add_effects(
                base_video, scene_plan, request.task_id
            )
            await self._add_step(request.task_id, "特效处理", "完成特效添加和后期处理", TaskStatus.COMPLETED, 100)
            
            # 完成任务
            self.tasks[request.task_id]["status"] = TaskStatus.COMPLETED
            self.tasks[request.task_id]["progress"] = 100
            self.tasks[request.task_id]["video_path"] = final_video
            
        except Exception as e:
            # 处理错误
            self.tasks[request.task_id]["status"] = TaskStatus.FAILED
            self.tasks[request.task_id]["error"] = str(e)
            await self._add_step(request.task_id, "错误", f"任务失败: {str(e)}", TaskStatus.FAILED, 0)
    
    async def _update_progress(self, task_id: str, progress: int, message: str):
        """更新任务进度"""
        if task_id in self.tasks:
            self.tasks[task_id]["progress"] = progress
            self.tasks[task_id]["current_message"] = message
    
    async def _add_step(self, task_id: str, step_name: str, description: str, status: TaskStatus, progress: int):
        """添加执行步骤记录"""
        if task_id in self.tasks:
            step = AgentStep(
                step_name=step_name,
                description=description,
                status=status,
                progress=progress
            )
            self.tasks[task_id]["steps"].append(step.dict())
    
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        if task_id not in self.tasks:
            return {"error": "任务不存在"}
        
        task = self.tasks[task_id]
        
        response = {
            "task_id": task_id,
            "status": task["status"],
            "progress": task["progress"],
            "steps": task["steps"]
        }
        
        if "current_message" in task:
            response["message"] = task["current_message"]
        
        if task["status"] == TaskStatus.COMPLETED and "video_path" in task:
            response["video_url"] = f"/outputs/{task_id}_final_video.mp4"
        
        if task["status"] == TaskStatus.FAILED and "error" in task:
            response["error"] = task["error"]
        
        return response