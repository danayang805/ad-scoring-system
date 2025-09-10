"""
免费开源图生视频模型集成
专注于可直接使用的免费模型
"""
import os
import asyncio
import numpy as np
from PIL import Image
import requests
import json
from typing import List, Optional, Dict, Any
import base64
import io

class FreeVideoModels:
    """免费开源视频生成模型管理器"""
    
    def __init__(self):
        self.models = {
            "stable_video_hf": {
                "name": "Stable Video (HuggingFace)",
                "description": "通过HuggingFace免费API使用",
                "available": True,
                "type": "free_api",
                "quality": "高",
                "setup_required": False
            },
            "zeroscope_local": {
                "name": "ZeroScope V2 本地",
                "description": "本地运行的开源模型",
                "available": self._check_torch_availability(),
                "type": "local_model",
                "quality": "中高",
                "setup_required": True
            },
            "animatediff_simple": {
                "name": "AnimateDiff 简化版",
                "description": "轻量级动画生成",
                "available": self._check_torch_availability(),
                "type": "local_model", 
                "quality": "中",
                "setup_required": True
            },
            "replicate_free": {
                "name": "Replicate 免费额度",
                "description": "使用Replicate平台免费额度",
                "available": self._check_replicate_free(),
                "type": "free_api",
                "quality": "高",
                "setup_required": False
            },
            "gradio_spaces": {
                "name": "Gradio Spaces",
                "description": "通过Gradio Spaces免费使用",
                "available": True,
                "type": "free_api",
                "quality": "中高",
                "setup_required": False
            },
            "local_enhanced": {
                "name": "本地增强效果",
                "description": "基于OpenCV的增强动态效果",
                "available": True,
                "type": "local_fallback",
                "quality": "中",
                "setup_required": False
            }
        }
    
    def _check_torch_availability(self) -> bool:
        """检查PyTorch可用性"""
        try:
            import torch
            return True
        except ImportError:
            return False
    
    def _check_replicate_free(self) -> bool:
        """检查Replicate免费额度"""
        try:
            response = requests.get("https://api.replicate.com/v1/models", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    async def generate_video_from_image(
        self, 
        image_path: str, 
        prompt: str, 
        duration: float = 4.0
    ) -> str:
        """
        使用免费模型生成视频
        """
        
        # 按优先级尝试免费模型
        priority_order = [
            "stable_video_hf",
            "gradio_spaces", 
            "replicate_free",
            "zeroscope_local",
            "animatediff_simple",
            "local_enhanced"
        ]
        
        for model_key in priority_order:
            model = self.models[model_key]
            if model["available"]:
                print(f"尝试使用免费模型: {model['name']}")
                try:
                    if model_key == "stable_video_hf":
                        return await self._generate_with_hf_spaces(image_path, prompt, duration)
                    elif model_key == "gradio_spaces":
                        return await self._generate_with_gradio_spaces(image_path, prompt, duration)
                    elif model_key == "replicate_free":
                        return await self._generate_with_replicate_free(image_path, prompt, duration)
                    elif model_key == "zeroscope_local":
                        return await self._generate_with_zeroscope_simple(image_path, prompt, duration)
                    elif model_key == "animatediff_simple":
                        return await self._generate_with_animatediff_simple(image_path, prompt, duration)
                    else:
                        return await self._generate_with_local_enhanced(image_path, prompt, duration)
                except Exception as e:
                    print(f"模型 {model['name']} 生成失败: {e}")
                    continue
        
        # 最后的备选方案
        return await self._generate_with_local_enhanced(image_path, prompt, duration)
    
    async def _generate_with_hf_spaces(self, image_path: str, prompt: str, duration: float) -> str:
        """使用HuggingFace Spaces免费API"""
        try:
            # 使用HuggingFace Spaces的免费Stable Video Diffusion
            api_url = "https://api-inference.huggingface.co/models/stabilityai/stable-video-diffusion-img2vid-xt-1-1"
            
            # 准备图片
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            # 发送请求
            response = requests.post(
                api_url,
                files={"inputs": image_data},
                timeout=120
            )
            
            if response.status_code == 200:
                # 保存生成的视频
                output_path = image_path.replace('.', '_hf_generated.')
                output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                
                return output_path
            else:
                raise Exception(f"HF API请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"HuggingFace Spaces生成失败: {e}")
            raise e
    
    async def _generate_with_gradio_spaces(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Gradio Spaces免费服务"""
        try:
            # 使用公开的Gradio Space
            space_url = "https://stabilityai-stable-video-diffusion.hf.space/api/predict"
            
            # 准备图片数据
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
            
            payload = {
                "data": [
                    f"data:image/jpeg;base64,{image_data}",
                    25,  # motion_bucket_id
                    1.0,  # fps_id
                    0.1,  # noise_aug_strength
                    1,    # decoding_t
                    25    # seed
                ]
            }
            
            response = requests.post(
                space_url,
                json=payload,
                timeout=180
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("data") and len(result["data"]) > 0:
                    video_url = result["data"][0]
                    
                    # 下载视频
                    video_response = requests.get(video_url)
                    output_path = image_path.replace('.', '_gradio_generated.')
                    output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                    
                    with open(output_path, 'wb') as f:
                        f.write(video_response.content)
                    
                    return output_path
            
            raise Exception(f"Gradio Spaces请求失败: {response.status_code}")
            
        except Exception as e:
            print(f"Gradio Spaces生成失败: {e}")
            raise e
    
    async def _generate_with_replicate_free(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Replicate免费额度"""
        try:
            # 使用Replicate的免费额度
            api_url = "https://api.replicate.com/v1/predictions"
            
            # 准备图片数据
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
            
            payload = {
                "version": "3f0457e4619daac51203dedb1a4f3482d9b4c90e3e5e226b4b2d49d5bf7d33c4",
                "input": {
                    "input_image": f"data:image/jpeg;base64,{image_data}",
                    "video_length": "14_frames_with_svd",
                    "sizing_strategy": "maintain_aspect_ratio",
                    "motion_bucket_id": 127,
                    "cond_aug": 0.02,
                    "decoding_t": 7,
                    "frames_per_second": 6
                }
            }
            
            response = requests.post(
                api_url,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 201:
                prediction = response.json()
                prediction_id = prediction["id"]
                
                # 轮询结果
                for _ in range(60):  # 最多等待5分钟
                    status_response = requests.get(
                        f"https://api.replicate.com/v1/predictions/{prediction_id}",
                        timeout=10
                    )
                    
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        if status_data["status"] == "succeeded":
                            video_url = status_data["output"]
                            
                            # 下载视频
                            video_response = requests.get(video_url)
                            output_path = image_path.replace('.', '_replicate_generated.')
                            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                            
                            with open(output_path, 'wb') as f:
                                f.write(video_response.content)
                            
                            return output_path
                        elif status_data["status"] == "failed":
                            raise Exception("Replicate生成失败")
                    
                    await asyncio.sleep(5)
                
                raise Exception("Replicate生成超时")
            
            raise Exception(f"Replicate请求失败: {response.status_code}")
            
        except Exception as e:
            print(f"Replicate免费额度生成失败: {e}")
            raise e
    
    async def _generate_with_zeroscope_simple(self, image_path: str, prompt: str, duration: float) -> str:
        """使用简化版ZeroScope"""
        try:
            import torch
            from diffusers import DiffusionPipeline
            import moviepy.editor as mp
            
            # 加载轻量级模型
            pipe = DiffusionPipeline.from_pretrained(
                "cerspense/zeroscope_v2_576w",
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
            )
            
            if torch.cuda.is_available():
                pipe = pipe.to("cuda")
            else:
                pipe.enable_model_cpu_offload()
            
            # 生成视频帧
            video_frames = pipe(
                prompt,
                num_frames=min(24, int(duration * 8)),  # 限制帧数
                height=320,
                width=576,
                num_inference_steps=20  # 减少推理步数
            ).frames[0]
            
            # 保存视频
            output_path = image_path.replace('.', '_zeroscope_generated.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            # 转换为numpy数组
            frames_array = [np.array(frame) for frame in video_frames]
            
            # 使用moviepy保存
            clip = mp.ImageSequenceClip(frames_array, fps=8)
            clip.write_videofile(output_path, verbose=False, logger=None)
            clip.close()
            
            return output_path
            
        except Exception as e:
            print(f"ZeroScope简化版生成失败: {e}")
            raise e
    
    async def _generate_with_animatediff_simple(self, image_path: str, prompt: str, duration: float) -> str:
        """使用简化版AnimateDiff"""
        try:
            # 这里实现简化的AnimateDiff逻辑
            # 由于模型较大，这里使用本地增强效果作为替代
            print("AnimateDiff需要大量资源，使用本地增强效果")
            return await self._generate_with_local_enhanced(image_path, prompt, duration)
            
        except Exception as e:
            print(f"AnimateDiff简化版生成失败: {e}")
            raise e
    
    async def _generate_with_local_enhanced(self, image_path: str, prompt: str, duration: float) -> str:
        """使用本地增强效果"""
        try:
            import moviepy.editor as mp
            import cv2
            import math
            from PIL import Image
            
            # 加载图片
            img = Image.open(image_path)
            img = img.convert('RGB')
            img = img.resize((1280, 720), Image.Resampling.LANCZOS)
            img_array = np.array(img)
            
            # 创建基础剪辑
            clip = mp.ImageClip(img_array, duration=duration)
            
            # 分析提示词选择效果
            effects = self._analyze_prompt_for_effects(prompt)
            
            # 应用动态效果
            for effect in effects[:2]:  # 最多2个效果
                clip = self._apply_enhanced_effect(clip, effect, duration)
            
            # 输出路径
            output_path = image_path.replace('.', '_local_enhanced.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            # 导出视频
            clip.write_videofile(
                output_path,
                fps=24,
                codec='libx264',
                verbose=False,
                logger=None
            )
            
            clip.close()
            return output_path
            
        except Exception as e:
            print(f"本地增强效果生成失败: {e}")
            # 最基础的备选方案
            return await self._generate_basic_slideshow(image_path, duration)
    
    def _analyze_prompt_for_effects(self, prompt: str) -> List[str]:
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
    
    def _apply_enhanced_effect(self, clip, effect_name: str, duration: float):
        """应用增强动态效果"""
        import math
        import cv2
        
        if effect_name == "ken_burns":
            def ken_burns(get_frame, t):
                frame = get_frame(t)
                progress = t / duration
                scale = 1.0 + 0.15 * progress
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, 0, scale)
                M[0, 2] += -30 * progress
                M[1, 2] += -20 * progress
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(ken_burns)
        
        elif effect_name == "breathing":
            def breathing(get_frame, t):
                frame = get_frame(t)
                scale = 1.0 + 0.05 * math.sin(2 * math.pi * t / 3.5)
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, 0, scale)
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(breathing)
        
        elif effect_name == "zoom_pulse":
            def zoom_pulse(get_frame, t):
                frame = get_frame(t)
                pulse = 1.0 + 0.1 * math.sin(4 * math.pi * t / duration)
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, 0, pulse)
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(zoom_pulse)
        
        elif effect_name == "drift":
            def drift(get_frame, t):
                frame = get_frame(t)
                drift_x = 20 * math.sin(t * 0.4)
                drift_y = 15 * math.cos(t * 0.5)
                
                h, w = frame.shape[:2]
                M = np.float32([[1, 0, drift_x], [0, 1, drift_y]])
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(drift)
        
        elif effect_name == "gentle_rotation":
            def gentle_rotation(get_frame, t):
                frame = get_frame(t)
                angle = 2.0 * math.sin(t * 0.6)
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(gentle_rotation)
        
        elif effect_name == "parallax":
            def parallax(get_frame, t):
                frame = get_frame(t)
                offset = 12 * math.sin(t * 0.7)
                
                h, w = frame.shape[:2]
                M = np.float32([[1, 0, offset], [0, 1, 0]])
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(parallax)
        
        return clip
    
    async def _generate_basic_slideshow(self, image_path: str, duration: float) -> str:
        """生成基础幻灯片效果"""
        try:
            import moviepy.editor as mp
            from PIL import Image
            
            # 加载图片
            img = Image.open(image_path)
            img = img.convert('RGB')
            img = img.resize((1280, 720), Image.Resampling.LANCZOS)
            img_array = np.array(img)
            
            # 创建简单的淡入淡出效果
            clip = mp.ImageClip(img_array, duration=duration)
            clip = clip.fadein(0.5).fadeout(0.5)
            
            # 输出路径
            output_path = image_path.replace('.', '_basic_slideshow.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            # 导出视频
            clip.write_videofile(
                output_path,
                fps=24,
                codec='libx264',
                verbose=False,
                logger=None
            )
            
            clip.close()
            return output_path
            
        except Exception as e:
            print(f"基础幻灯片生成失败: {e}")
            raise e
    
    def get_available_models(self) -> Dict[str, Any]:
        """获取可用的免费模型列表"""
        return {
            model: {
                "name": info["name"],
                "description": info["description"],
                "available": info["available"],
                "type": info["type"],
                "quality": info["quality"],
                "setup_required": info["setup_required"]
            }
            for model, info in self.models.items()
        }

# 全局免费视频生成器实例
free_video_generator = FreeVideoModels()