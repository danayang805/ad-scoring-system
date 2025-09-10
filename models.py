from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class VideoRequest(BaseModel):
    task_id: str
    image_paths: List[str]
    text_description: str
    audio_paths: Optional[List[str]] = []

class VideoResponse(BaseModel):
    task_id: str
    status: TaskStatus
    message: str
    video_url: Optional[str] = None
    progress: int = 0

class AgentStep(BaseModel):
    step_name: str
    description: str
    status: TaskStatus
    progress: int
    result: Optional[dict] = None