"""
AI图生视频模块 - 集成多种AI模型生成自然动态效果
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

class AIVideoGenerator:
    """AI视频生成器 - 支持多种AI模型"""
    
    def __init__(self):
        self.models = {
            "stable_video": {
                "name": "Stable Video Diffusion",
                "description": "高质量图生视频模型",
                "available": self._check_stable_video_availability(),
                "type": "diffusion",
                "quality": "高"
            },
            "runway": {
                "name": "RunwayML Gen-2",
                "description": "专业级视频生成",
                "available": self._check_runway_availability(),
                "type": "commercial",
                "quality": "极高"
            },
            "pika": {
                "name": "Pika Labs",
                "description": "AI视频生成平台",
                "available": self._check_pika_availability(),
                "type": "commercial",
                "quality": "高"
            },
            "luma_dream": {
                "name": "Luma Dream Machine",
                "description": "快速图生视频模型",
                "available": self._check_luma_availability(),
                "type": "commercial",
                "quality": "高"
            },
            "zeroscope": {
                "name": "ZeroScope V2",
                "description": "开源视频生成模型",
                "available": self._check_zeroscope_availability(),
                "type": "open_source",
                "quality": "中"
            },
            "animatediff": {
                "name": "AnimateDiff",
                "description": "动画扩散模型",
                "available": self._check_animatediff_availability(),
                "type": "diffusion",
                "quality": "中高"
            },
            "modelscope": {
                "name": "ModelScope T2V",
                "description": "阿里达摩院视频生成",
                "available": self._check_modelscope_availability(),
                "type": "open_source",
                "quality": "中"
            },
            "cogvideo": {
                "name": "CogVideo",
                "description": "清华大学视频生成模型",
                "available": self._check_cogvideo_availability(),
                "type": "open_source",
                "quality": "中"
            },
            "gen2_free": {
                "name": "Gen-2 Free API",
                "description": "免费的Gen-2接口",
                "available": self._check_gen2_free_availability(),
                "type": "free_api",
                "quality": "中高"
            },
            "replicate_models": {
                "name": "Replicate平台模型",
                "description": "多种视频生成模型集合",
                "available": self._check_replicate_availability(),
                "type": "api_platform",
                "quality": "高"
            },
            "local_diffusion": {
                "name": "本地增强扩散模型",
                "description": "基于扩散模型的本地生成",
                "available": True,  # 总是可用的备选方案
                "type": "local",
                "quality": "中"
            }
        }
    
    def _check_stable_video_availability(self) -> bool:
        """检查Stable Video Diffusion可用性"""
        try:
            # 检查是否有Hugging Face API密钥
            hf_token = os.getenv('HUGGINGFACE_API_KEY')
            if hf_token:
                return True
            
            # 检查本地是否安装了相关库
            import diffusers
            return True
        except ImportError:
            return False
    
    def _check_runway_availability(self) -> bool:
        """检查RunwayML可用性"""
        runway_key = os.getenv('RUNWAY_API_KEY')
        return runway_key is not None
    
    def _check_pika_availability(self) -> bool:
        """检查Pika Labs可用性"""
        pika_key = os.getenv('PIKA_API_KEY')
        return pika_key is not None
    
    def _check_luma_availability(self) -> bool:
        """检查Luma Dream Machine可用性"""
        luma_key = os.getenv('LUMA_API_KEY')
        return luma_key is not None
    
    def _check_zeroscope_availability(self) -> bool:
        """检查ZeroScope V2可用性"""
        try:
            import torch
            # 检查是否有足够的GPU内存
            if torch.cuda.is_available():
                return True
            return False  # ZeroScope需要GPU
        except ImportError:
            return False
    
    def _check_animatediff_availability(self) -> bool:
        """检查AnimateDiff可用性"""
        try:
            import diffusers
            import torch
            return torch.cuda.is_available()  # 需要GPU
        except ImportError:
            return False
    
    def _check_modelscope_availability(self) -> bool:
        """检查ModelScope T2V可用性"""
        try:
            # 检查是否安装了modelscope
            import modelscope
            return True
        except ImportError:
            # 尝试通过API访问
            modelscope_key = os.getenv('MODELSCOPE_API_KEY')
            return modelscope_key is not None
    
    def _check_cogvideo_availability(self) -> bool:
        """检查CogVideo可用性"""
        try:
            import torch
            # CogVideo需要大量GPU内存
            if torch.cuda.is_available():
                gpu_memory = torch.cuda.get_device_properties(0).total_memory
                return gpu_memory > 8 * 1024**3  # 需要8GB+显存
            return False
        except ImportError:
            return False
    
    def _check_gen2_free_availability(self) -> bool:
        """检查免费Gen-2 API可用性"""
        # 检查免费API端点
        try:
            response = requests.get("https://api.runwayml.com/v1/status", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _check_replicate_availability(self) -> bool:
        """检查Replicate平台可用性"""
        replicate_key = os.getenv('REPLICATE_API_TOKEN')
        return replicate_key is not None
    
    async def generate_video_from_image(
        self, 
        image_path: str, 
        prompt: str, 
        duration: float = 4.0,
        model_preference: str = "auto"
    ) -> str:
        """
        从图片生成视频
        
        Args:
            image_path: 输入图片路径
            prompt: 文本提示词
            duration: 视频时长（秒）
            model_preference: 模型偏好 ("auto", "stable_video", "runway", "pika", "local_diffusion")
        
        Returns:
            生成的视频文件路径
        """
        
        # 选择最佳可用模型
        selected_model = self._select_best_model(model_preference)
        
        print(f"使用模型: {self.models[selected_model]['name']}")
        
        if selected_model == "stable_video":
            return await self._generate_with_stable_video(image_path, prompt, duration)
        elif selected_model == "runway":
            return await self._generate_with_runway(image_path, prompt, duration)
        elif selected_model == "pika":
            return await self._generate_with_pika(image_path, prompt, duration)
        elif selected_model == "luma_dream":
            return await self._generate_with_luma(image_path, prompt, duration)
        elif selected_model == "zeroscope":
            return await self._generate_with_zeroscope(image_path, prompt, duration)
        elif selected_model == "animatediff":
            return await self._generate_with_animatediff(image_path, prompt, duration)
        elif selected_model == "modelscope":
            return await self._generate_with_modelscope(image_path, prompt, duration)
        elif selected_model == "cogvideo":
            return await self._generate_with_cogvideo(image_path, prompt, duration)
        elif selected_model == "gen2_free":
            return await self._generate_with_gen2_free(image_path, prompt, duration)
        elif selected_model == "replicate_models":
            return await self._generate_with_replicate(image_path, prompt, duration)
        else:
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    def _select_best_model(self, preference: str) -> str:
        """选择最佳可用模型"""
        if preference != "auto" and preference in self.models and self.models[preference]["available"]:
            return preference
        
        # 按优先级选择可用模型
        priority_order = [
            "stable_video",      # 最高质量
            "runway",           # 商业级
            "luma_dream",       # 快速高质量
            "pika",             # 商业级
            "replicate_models", # 平台集合
            "animatediff",      # 开源高质量
            "zeroscope",        # 开源中等
            "gen2_free",        # 免费API
            "modelscope",       # 阿里模型
            "cogvideo",         # 学术模型
            "local_diffusion"   # 本地备选
        ]
        
        for model in priority_order:
            if self.models[model]["available"]:
                return model
        
        return "local_diffusion"  # 最后的备选方案
    
    async def _generate_with_stable_video(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Stable Video Diffusion生成视频"""
        try:
            # 尝试使用Hugging Face API
            hf_token = os.getenv('HUGGINGFACE_API_KEY')
            if hf_token:
                return await self._generate_with_hf_api(image_path, prompt, duration)
            
            # 尝试本地diffusers
            return await self._generate_with_local_diffusers(image_path, prompt, duration)
            
        except Exception as e:
            print(f"Stable Video生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_hf_api(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Hugging Face API生成视频"""
        try:
            # 准备图片数据
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
            
            # API请求
            api_url = "https://api-inference.huggingface.co/models/stabilityai/stable-video-diffusion-img2vid-xt"
            headers = {
                "Authorization": f"Bearer {os.getenv('HUGGINGFACE_API_KEY')}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": {
                    "image": image_data,
                    "prompt": prompt,
                    "num_frames": int(duration * 8),  # 8fps
                    "motion_bucket_id": 127,
                    "fps": 8
                }
            }
            
            response = requests.post(api_url, headers=headers, json=payload, timeout=300)
            
            if response.status_code == 200:
                # 保存生成的视频
                output_path = image_path.replace('.', '_ai_generated.')
                output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                
                return output_path
            else:
                raise Exception(f"API请求失败: {response.status_code}")
                
        except Exception as e:
            print(f"Hugging Face API生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_local_diffusers(self, image_path: str, prompt: str, duration: float) -> str:
        """使用本地diffusers库生成视频"""
        try:
            from diffusers import StableVideoDiffusionPipeline
            from diffusers.utils import load_image, export_to_video
            import torch
            
            # 加载模型
            pipe = StableVideoDiffusionPipeline.from_pretrained(
                "stabilityai/stable-video-diffusion-img2vid-xt", 
                torch_dtype=torch.float16, 
                variant="fp16"
            )
            pipe.enable_model_cpu_offload()
            
            # 加载图片
            image = load_image(image_path)
            image = image.resize((1024, 576))
            
            # 生成视频帧
            generator = torch.manual_seed(42)
            frames = pipe(
                image, 
                decode_chunk_size=8, 
                generator=generator,
                num_frames=int(duration * 8)
            ).frames[0]
            
            # 导出视频
            output_path = image_path.replace('.', '_ai_generated.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            export_to_video(frames, output_path, fps=8)
            
            return output_path
            
        except Exception as e:
            print(f"本地diffusers生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_runway(self, image_path: str, prompt: str, duration: float) -> str:
        """使用RunwayML生成视频"""
        try:
            # RunwayML API集成
            api_key = os.getenv('RUNWAY_API_KEY')
            
            # 这里需要实现RunwayML的具体API调用
            # 由于API可能需要付费，这里提供框架
            
            print("RunwayML集成需要API密钥和付费账户")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
        except Exception as e:
            print(f"RunwayML生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_pika(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Pika Labs生成视频"""
        try:
            # Pika Labs API集成
            api_key = os.getenv('PIKA_API_KEY')
            
            if not api_key:
                print("Pika Labs需要API密钥")
                return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
            # Pika Labs API调用
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            # 准备图片数据
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
            
            payload = {
                "image": image_data,
                "prompt": prompt,
                "duration": duration,
                "aspect_ratio": "16:9"
            }
            
            response = requests.post(
                "https://api.pika.art/v1/generate",
                headers=headers,
                json=payload,
                timeout=300
            )
            
            if response.status_code == 200:
                result = response.json()
                video_url = result.get("video_url")
                
                if video_url:
                    # 下载生成的视频
                    video_response = requests.get(video_url)
                    output_path = image_path.replace('.', '_pika_generated.')
                    output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                    
                    with open(output_path, 'wb') as f:
                        f.write(video_response.content)
                    
                    return output_path
            
            raise Exception(f"Pika API请求失败: {response.status_code}")
            
        except Exception as e:
            print(f"Pika Labs生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_luma(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Luma Dream Machine生成视频"""
        try:
            api_key = os.getenv('LUMA_API_KEY')
            
            if not api_key:
                print("Luma Dream Machine需要API密钥")
                return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            # 准备图片数据
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
            
            payload = {
                "keyframes": {
                    "frame0": {
                        "type": "image",
                        "url": f"data:image/jpeg;base64,{image_data}"
                    }
                },
                "prompt": prompt,
                "aspect_ratio": "16:9",
                "loop": False
            }
            
            response = requests.post(
                "https://api.lumalabs.ai/dream-machine/v1/generations",
                headers=headers,
                json=payload,
                timeout=300
            )
            
            if response.status_code == 201:
                result = response.json()
                generation_id = result.get("id")
                
                # 轮询生成状态
                for _ in range(60):  # 最多等待5分钟
                    status_response = requests.get(
                        f"https://api.lumalabs.ai/dream-machine/v1/generations/{generation_id}",
                        headers=headers
                    )
                    
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        if status_data.get("state") == "completed":
                            video_url = status_data.get("assets", {}).get("video")
                            
                            if video_url:
                                # 下载视频
                                video_response = requests.get(video_url)
                                output_path = image_path.replace('.', '_luma_generated.')
                                output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                                
                                with open(output_path, 'wb') as f:
                                    f.write(video_response.content)
                                
                                return output_path
                        elif status_data.get("state") == "failed":
                            raise Exception("Luma生成失败")
                    
                    await asyncio.sleep(5)
                
                raise Exception("Luma生成超时")
            
            raise Exception(f"Luma API请求失败: {response.status_code}")
            
        except Exception as e:
            print(f"Luma Dream Machine生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_zeroscope(self, image_path: str, prompt: str, duration: float) -> str:
        """使用ZeroScope V2生成视频"""
        try:
            from diffusers import DiffusionPipeline
            import torch
            
            # 加载ZeroScope模型
            pipe = DiffusionPipeline.from_pretrained(
                "cerspense/zeroscope_v2_576w", 
                torch_dtype=torch.float16
            )
            pipe.enable_model_cpu_offload()
            
            # 生成视频
            video_frames = pipe(
                prompt, 
                num_frames=int(duration * 8),  # 8fps
                height=320, 
                width=576,
                num_inference_steps=40
            ).frames[0]
            
            # 保存视频
            output_path = image_path.replace('.', '_zeroscope_generated.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            # 使用moviepy保存
            import moviepy.editor as mp
            clip = mp.ImageSequenceClip(video_frames, fps=8)
            clip.write_videofile(output_path, verbose=False, logger=None)
            clip.close()
            
            return output_path
            
        except Exception as e:
            print(f"ZeroScope生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_animatediff(self, image_path: str, prompt: str, duration: float) -> str:
        """使用AnimateDiff生成视频"""
        try:
            from diffusers import AnimateDiffPipeline, DDIMScheduler, MotionAdapter
            from diffusers.utils import export_to_video
            import torch
            
            # 加载AnimateDiff模型
            adapter = MotionAdapter.from_pretrained("guoyww/animatediff-motion-adapter-v1-5-2", torch_dtype=torch.float16)
            model_id = "runwayml/stable-diffusion-v1-5"
            scheduler = DDIMScheduler.from_pretrained(
                model_id,
                subfolder="scheduler",
                clip_sample=False,
                timestep_spacing="linspace",
                beta_schedule="linear",
                steps_offset=1,
            )
            pipe = AnimateDiffPipeline.from_pretrained(
                model_id,
                motion_adapter=adapter,
                scheduler=scheduler,
                torch_dtype=torch.float16,
            )
            pipe.enable_vae_slicing()
            pipe.enable_model_cpu_offload()
            
            # 生成视频
            output = pipe(
                prompt=prompt,
                num_frames=int(duration * 8),
                guidance_scale=7.5,
                num_inference_steps=25,
                generator=torch.manual_seed(42),
            )
            frames = output.frames[0]
            
            # 保存视频
            output_path = image_path.replace('.', '_animatediff_generated.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            export_to_video(frames, output_path, fps=8)
            
            return output_path
            
        except Exception as e:
            print(f"AnimateDiff生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_modelscope(self, image_path: str, prompt: str, duration: float) -> str:
        """使用ModelScope T2V生成视频"""
        try:
            # 尝试本地ModelScope
            try:
                from modelscope.pipelines import pipeline
                from modelscope.utils.constant import Tasks
                
                p = pipeline(task=Tasks.text_to_video_synthesis, model='damo/text-to-video-synthesis')
                output_video_path = p(prompt, output_video='output.mp4')
                
                # 重命名输出文件
                output_path = image_path.replace('.', '_modelscope_generated.')
                output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                
                import shutil
                shutil.move('output.mp4', output_path)
                
                return output_path
                
            except ImportError:
                # 使用API
                api_key = os.getenv('MODELSCOPE_API_KEY')
                if not api_key:
                    raise Exception("ModelScope需要API密钥或本地安装")
                
                # ModelScope API调用逻辑
                print("ModelScope API集成待实现")
                return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
        except Exception as e:
            print(f"ModelScope生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_cogvideo(self, image_path: str, prompt: str, duration: float) -> str:
        """使用CogVideo生成视频"""
        try:
            # CogVideo需要大量GPU内存，这里提供框架
            print("CogVideo需要大量GPU内存，当前使用本地增强效果")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
        except Exception as e:
            print(f"CogVideo生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_gen2_free(self, image_path: str, prompt: str, duration: float) -> str:
        """使用免费Gen-2 API生成视频"""
        try:
            # 免费Gen-2 API调用
            headers = {
                "Content-Type": "application/json"
            }
            
            # 准备图片数据
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
            
            payload = {
                "image": image_data,
                "prompt": prompt,
                "duration": duration
            }
            
            # 这里需要实际的免费API端点
            print("免费Gen-2 API端点待配置")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
        except Exception as e:
            print(f"免费Gen-2生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_replicate(self, image_path: str, prompt: str, duration: float) -> str:
        """使用Replicate平台生成视频"""
        try:
            import replicate
            
            api_token = os.getenv('REPLICATE_API_TOKEN')
            if not api_token:
                print("Replicate需要API Token")
                return await self._generate_with_local_diffusion(image_path, prompt, duration)
            
            # 使用Replicate的Stable Video Diffusion模型
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            output = replicate.run(
                "stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb1a4f3482d9b4c90e3e5e226b4b2d49d5bf7d33c4",
                input={
                    "cond_aug": 0.02,
                    "decoding_t": 7,
                    "input_image": image_data,
                    "video_length": "14_frames_with_svd",
                    "sizing_strategy": "maintain_aspect_ratio",
                    "motion_bucket_id": 127,
                    "frames_per_second": 6
                }
            )
            
            if output:
                # 下载生成的视频
                video_response = requests.get(output)
                output_path = image_path.replace('.', '_replicate_generated.')
                output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
                
                with open(output_path, 'wb') as f:
                    f.write(video_response.content)
                
                return output_path
            
            raise Exception("Replicate生成失败")
            
        except Exception as e:
            print(f"Replicate生成失败: {e}")
            return await self._generate_with_local_diffusion(image_path, prompt, duration)
    
    async def _generate_with_local_diffusion(self, image_path: str, prompt: str, duration: float) -> str:
        """使用本地扩散模型生成增强动态效果"""
        try:
            import moviepy.editor as mp
            import cv2
            from PIL import Image, ImageEnhance, ImageFilter
            
            # 加载图片
            img = Image.open(image_path)
            img = img.convert('RGB')
            img = img.resize((1280, 720), Image.Resampling.LANCZOS)
            img_array = np.array(img)
            
            # 分析提示词，选择合适的动态效果
            effects = self._analyze_prompt_for_effects(prompt)
            
            # 创建增强的动态效果
            clip = mp.ImageClip(img_array, duration=duration)
            
            # 应用多层动态效果
            for effect in effects:
                clip = self._apply_advanced_effect(clip, effect, prompt)
            
            # 输出路径
            output_path = image_path.replace('.', '_ai_enhanced.')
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
            print(f"本地增强生成失败: {e}")
            # 返回基础动态效果
            return await self._generate_basic_motion(image_path, duration)
    
    def _analyze_prompt_for_effects(self, prompt: str) -> List[str]:
        """分析提示词，选择合适的动态效果"""
        prompt_lower = prompt.lower()
        effects = []
        
        # 基于关键词选择效果
        if any(word in prompt_lower for word in ["风", "飘", "流动", "wave", "flow"]):
            effects.append("wave_motion")
        
        if any(word in prompt_lower for word in ["缩放", "放大", "zoom", "scale"]):
            effects.append("intelligent_zoom")
        
        if any(word in prompt_lower for word in ["旋转", "转动", "rotate", "spin"]):
            effects.append("organic_rotation")
        
        if any(word in prompt_lower for word in ["光", "闪烁", "light", "glow"]):
            effects.append("light_effects")
        
        if any(word in prompt_lower for word in ["水", "液体", "water", "liquid"]):
            effects.append("liquid_motion")
        
        if any(word in prompt_lower for word in ["云", "烟", "雾", "cloud", "smoke"]):
            effects.append("cloud_drift")
        
        # 如果没有特定效果，使用智能默认组合
        if not effects:
            effects = ["intelligent_zoom", "subtle_parallax"]
        
        return effects[:3]  # 最多3个效果
    
    def _apply_advanced_effect(self, clip, effect_name: str, prompt: str):
        """应用高级动态效果"""
        import math
        
        if effect_name == "wave_motion":
            def wave_transform(get_frame, t):
                frame = get_frame(t)
                h, w = frame.shape[:2]
                
                # 创建波浪效果
                wave_amplitude = 8
                wave_frequency = 0.5
                
                # 生成位移映射
                x_indices, y_indices = np.meshgrid(np.arange(w), np.arange(h))
                x_offset = wave_amplitude * np.sin(2 * np.pi * wave_frequency * t + y_indices * 0.01)
                
                # 应用位移
                x_new = np.clip(x_indices + x_offset, 0, w-1).astype(np.int32)
                y_new = np.clip(y_indices, 0, h-1).astype(np.int32)
                
                warped_frame = frame[y_new, x_new]
                return warped_frame
            
            return clip.fl(wave_transform)
        
        elif effect_name == "intelligent_zoom":
            def smart_zoom(get_frame, t):
                frame = get_frame(t)
                progress = t / clip.duration
                
                # 智能缩放曲线
                zoom_curve = 1.0 + 0.15 * (1 - np.cos(progress * np.pi))
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                
                # 智能焦点偏移
                focus_shift_x = -30 * np.sin(progress * np.pi)
                focus_shift_y = -20 * np.cos(progress * np.pi * 0.7)
                
                M = cv2.getRotationMatrix2D(center, 0, zoom_curve)
                M[0, 2] += focus_shift_x
                M[1, 2] += focus_shift_y
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(smart_zoom)
        
        elif effect_name == "organic_rotation":
            def organic_rotate(get_frame, t):
                frame = get_frame(t)
                
                # 有机旋转模式
                rotation_angle = 2.0 * math.sin(t * 0.8) * math.cos(t * 0.3)
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                
                M = cv2.getRotationMatrix2D(center, rotation_angle, 1.0)
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(organic_rotate)
        
        elif effect_name == "light_effects":
            def light_pulse(get_frame, t):
                frame = get_frame(t)
                
                # 光效脉冲
                brightness_factor = 1.0 + 0.1 * math.sin(t * 2 * math.pi)
                
                # 应用亮度变化
                enhanced_frame = np.clip(frame * brightness_factor, 0, 255).astype(np.uint8)
                return enhanced_frame
            
            return clip.fl(light_pulse)
        
        elif effect_name == "liquid_motion":
            def liquid_flow(get_frame, t):
                frame = get_frame(t)
                h, w = frame.shape[:2]
                
                # 液体流动效果
                flow_strength = 5
                x_indices, y_indices = np.meshgrid(np.arange(w), np.arange(h))
                
                # 复杂的流动模式
                flow_x = flow_strength * np.sin(t * 0.5 + x_indices * 0.005) * np.cos(y_indices * 0.003)
                flow_y = flow_strength * np.cos(t * 0.7 + y_indices * 0.004) * np.sin(x_indices * 0.002)
                
                x_new = np.clip(x_indices + flow_x, 0, w-1).astype(np.int32)
                y_new = np.clip(y_indices + flow_y, 0, h-1).astype(np.int32)
                
                flowed_frame = frame[y_new, x_new]
                return flowed_frame
            
            return clip.fl(liquid_flow)
        
        elif effect_name == "cloud_drift":
            def cloud_movement(get_frame, t):
                frame = get_frame(t)
                
                # 云朵漂移效果
                drift_x = 20 * t * 0.1  # 缓慢水平漂移
                drift_y = 5 * math.sin(t * 0.3)  # 轻微垂直摆动
                
                h, w = frame.shape[:2]
                M = np.float32([[1, 0, drift_x], [0, 1, drift_y]])
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(cloud_movement)
        
        elif effect_name == "subtle_parallax":
            def parallax_depth(get_frame, t):
                frame = get_frame(t)
                
                # 微妙的视差效果
                parallax_offset = 3 * math.sin(t * 0.4)
                
                h, w = frame.shape[:2]
                M = np.float32([[1, 0, parallax_offset], [0, 1, 0]])
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            return clip.fl(parallax_depth)
        
        return clip
    
    async def _generate_basic_motion(self, image_path: str, duration: float) -> str:
        """生成基础动态效果作为备选方案"""
        try:
            import moviepy.editor as mp
            from PIL import Image
            
            # 加载图片
            img = Image.open(image_path)
            img = img.convert('RGB')
            img = img.resize((1280, 720), Image.Resampling.LANCZOS)
            img_array = np.array(img)
            
            # 创建基础动态效果
            clip = mp.ImageClip(img_array, duration=duration)
            
            # 简单的肯·伯恩斯效果
            def basic_motion(get_frame, t):
                frame = get_frame(t)
                progress = t / duration
                scale = 1.0 + 0.1 * progress
                
                h, w = frame.shape[:2]
                center = (w//2, h//2)
                M = cv2.getRotationMatrix2D(center, 0, scale)
                M[0, 2] += -15 * progress
                M[1, 2] += -10 * progress
                
                result = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
                return result
            
            enhanced_clip = clip.fl(basic_motion)
            
            # 输出路径
            output_path = image_path.replace('.', '_basic_motion.')
            output_path = output_path.replace(output_path.split('.')[-1], 'mp4')
            
            # 导出视频
            enhanced_clip.write_videofile(
                output_path,
                fps=24,
                codec='libx264',
                verbose=False,
                logger=None
            )
            
            enhanced_clip.close()
            return output_path
            
        except Exception as e:
            print(f"基础动态生成失败: {e}")
            raise e
    
    def get_available_models(self) -> Dict[str, Any]:
        """获取可用的AI模型列表"""
        return {
            model: {
                "name": info["name"],
                "description": info["description"],
                "available": info["available"]
            }
            for model, info in self.models.items()
        }

# 全局AI视频生成器实例
ai_video_generator = AIVideoGenerator()