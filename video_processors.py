import os
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import moviepy.editor as mp
from moviepy.video.fx import resize, fadein, fadeout
try:
    import librosa
except ImportError:
    librosa = None
import soundfile as sf
from typing import List, Dict, Any, Optional
import json

class ImageProcessor:
    """图片处理器 - 负责图片预处理和优化"""
    
    def __init__(self):
        self.target_size = (1920, 1080)  # 目标分辨率
        self.target_fps = 30
    
    async def process_images(self, image_paths: List[str], task_id: str) -> List[str]:
        """处理图片列表"""
        processed_paths = []
        
        for i, image_path in enumerate(image_paths):
            # 加载图片
            img = Image.open(image_path)
            
            # 图片优化
            processed_img = self._optimize_image(img)
            
            # 保存处理后的图片
            output_path = f"outputs/{task_id}_processed_image_{i}.jpg"
            processed_img.save(output_path, quality=95)
            processed_paths.append(output_path)
        
        return processed_paths
    
    def _optimize_image(self, img: Image.Image) -> Image.Image:
        """优化单张图片"""
        # 调整尺寸
        img = self._resize_with_aspect_ratio(img, self.target_size)
        
        # 增强图片质量
        img = self._enhance_image(img)
        
        return img
    
    def _resize_with_aspect_ratio(self, img: Image.Image, target_size: tuple) -> Image.Image:
        """保持宽高比调整图片尺寸"""
        target_w, target_h = target_size
        img_w, img_h = img.size
        
        # 计算缩放比例
        scale = min(target_w / img_w, target_h / img_h)
        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        
        # 调整尺寸
        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # 创建目标尺寸的画布并居中放置图片
        canvas = Image.new('RGB', target_size, (0, 0, 0))
        paste_x = (target_w - new_w) // 2
        paste_y = (target_h - new_h) // 2
        canvas.paste(img, (paste_x, paste_y))
        
        return canvas
    
    def _enhance_image(self, img: Image.Image) -> Image.Image:
        """增强图片质量"""
        # 增强对比度
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.1)
        
        # 增强饱和度
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.05)
        
        # 轻微锐化
        img = img.filter(ImageFilter.UnsharpMask(radius=1, percent=120, threshold=3))
        
        return img

class TextProcessor:
    """文本处理器 - 负责文本分析和场景规划"""
    
    def __init__(self):
        pass
    
    async def analyze_and_plan(self, text_description: str, image_count: int) -> Dict[str, Any]:
        """分析文本并制定场景规划"""
        
        # 分析文本内容
        analysis = self._analyze_text(text_description)
        
        # 制定场景规划
        scene_plan = self._create_scene_plan(analysis, image_count)
        
        return scene_plan
    
    def _analyze_text(self, text: str) -> Dict[str, Any]:
        """分析文本内容"""
        # 简单的文本分析（实际项目中可以使用NLP模型）
        words = text.split()
        
        # 检测关键词
        emotion_keywords = {
            "激动": ["激动", "兴奋", "热情", "活力"],
            "温馨": ["温馨", "温暖", "舒适", "家庭"],
            "专业": ["专业", "品质", "技术", "创新"],
            "时尚": ["时尚", "潮流", "现代", "设计"]
        }
        
        detected_emotions = []
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in text for keyword in keywords):
                detected_emotions.append(emotion)
        
        return {
            "word_count": len(words),
            "emotions": detected_emotions,
            "text": text,
            "suggested_duration": min(max(len(words) * 0.5, 10), 30)  # 10-30秒
        }
    
    def _create_scene_plan(self, analysis: Dict[str, Any], image_count: int) -> Dict[str, Any]:
        """创建场景规划"""
        total_duration = analysis["suggested_duration"]
        duration_per_image = total_duration / image_count
        
        scenes = []
        for i in range(image_count):
            scene = {
                "image_index": i,
                "start_time": i * duration_per_image,
                "duration": duration_per_image,
                "transition": "fade" if i > 0 else "none",
                "effects": self._suggest_effects(analysis["emotions"])
            }
            scenes.append(scene)
        
        return {
            "total_duration": total_duration,
            "scenes": scenes,
            "background_music_style": self._suggest_music_style(analysis["emotions"]),
            "text_overlay": analysis["text"]
        }
    
    def _suggest_effects(self, emotions: List[str]) -> List[str]:
        """根据情感建议特效"""
        effects = []
        
        if "激动" in emotions:
            effects.extend(["zoom_in", "shake"])
        if "温馨" in emotions:
            effects.extend(["soft_glow", "warm_filter"])
        if "专业" in emotions:
            effects.extend(["clean_transition", "text_overlay"])
        if "时尚" in emotions:
            effects.extend(["color_grade", "modern_transition"])
        
        return effects if effects else ["fade_transition"]
    
    def _suggest_music_style(self, emotions: List[str]) -> str:
        """建议背景音乐风格"""
        if "激动" in emotions:
            return "upbeat"
        elif "温馨" in emotions:
            return "soft"
        elif "专业" in emotions:
            return "corporate"
        else:
            return "neutral"

class AudioProcessor:
    """音频处理器 - 负责音频处理和同步"""
    
    def __init__(self):
        self.target_sample_rate = 44100
    
    async def process_audio(self, audio_paths: List[str], task_id: str) -> str:
        """处理音频文件"""
        if not audio_paths:
            return None
        
        # 如果有多个音频文件，合并它们
        if len(audio_paths) == 1:
            processed_path = await self._process_single_audio(audio_paths[0], task_id)
        else:
            processed_path = await self._merge_audio_files(audio_paths, task_id)
        
        return processed_path
    
    async def _process_single_audio(self, audio_path: str, task_id: str) -> str:
        """处理单个音频文件"""
        # 加载音频
        audio, sr = librosa.load(audio_path, sr=self.target_sample_rate)
        
        # 音频增强
        audio = self._enhance_audio(audio)
        
        # 保存处理后的音频
        output_path = f"outputs/{task_id}_processed_audio.wav"
        sf.write(output_path, audio, self.target_sample_rate)
        
        return output_path
    
    async def _merge_audio_files(self, audio_paths: List[str], task_id: str) -> str:
        """合并多个音频文件"""
        merged_audio = None
        
        for audio_path in audio_paths:
            audio, sr = librosa.load(audio_path, sr=self.target_sample_rate)
            
            if merged_audio is None:
                merged_audio = audio
            else:
                # 简单拼接（实际项目中可能需要更复杂的混音）
                merged_audio = np.concatenate([merged_audio, audio])
        
        # 音频增强
        merged_audio = self._enhance_audio(merged_audio)
        
        # 保存合并后的音频
        output_path = f"outputs/{task_id}_merged_audio.wav"
        sf.write(output_path, merged_audio, self.target_sample_rate)
        
        return output_path
    
    def _enhance_audio(self, audio: np.ndarray) -> np.ndarray:
        """增强音频质量"""
        # 音量标准化
        audio = audio / np.max(np.abs(audio)) * 0.8
        
        # 简单的噪声抑制（实际项目中可以使用更高级的算法）
        audio = np.where(np.abs(audio) < 0.01, 0, audio)
        
        return audio

class VideoComposer:
    """视频合成器 - 负责将图片、音频合成为视频"""
    
    def __init__(self):
        self.fps = 30
    
    async def compose_video(self, image_paths: List[str], scene_plan: Dict[str, Any], 
                          audio_path: Optional[str], task_id: str) -> str:
        """合成视频"""
        
        # 创建视频片段
        clips = []
        
        for scene in scene_plan["scenes"]:
            image_path = image_paths[scene["image_index"]]
            
            # 创建图片片段
            clip = mp.ImageClip(image_path, duration=scene["duration"])
            
            # 添加转场效果
            if scene["transition"] == "fade" and len(clips) > 0:
                clip = clip.fadein(0.5)
            
            clips.append(clip)
        
        # 拼接所有片段
        final_video = mp.concatenate_videoclips(clips, method="compose")
        
        # 添加音频（如果有）
        if audio_path:
            audio_clip = mp.AudioFileClip(audio_path)
            # 调整音频长度匹配视频
            if audio_clip.duration > final_video.duration:
                audio_clip = audio_clip.subclip(0, final_video.duration)
            elif audio_clip.duration < final_video.duration:
                # 循环音频以匹配视频长度
                loops_needed = int(final_video.duration / audio_clip.duration) + 1
                audio_clip = mp.concatenate_audioclips([audio_clip] * loops_needed)
                audio_clip = audio_clip.subclip(0, final_video.duration)
            
            final_video = final_video.set_audio(audio_clip)
        
        # 输出视频
        output_path = f"outputs/{task_id}_base_video.mp4"
        final_video.write_videofile(
            output_path,
            fps=self.fps,
            codec='libx264',
            audio_codec='aac'
        )
        
        # 清理资源
        final_video.close()
        if audio_path:
            audio_clip.close()
        for clip in clips:
            clip.close()
        
        return output_path

class EffectsProcessor:
    """特效处理器 - 负责添加特效和后期处理"""
    
    def __init__(self):
        pass
    
    async def add_effects(self, video_path: str, scene_plan: Dict[str, Any], task_id: str) -> str:
        """添加特效和后期处理"""
        
        # 加载视频
        video = mp.VideoFileClip(video_path)
        
        # 添加文本覆盖
        if "text_overlay" in scene_plan:
            video = self._add_text_overlay(video, scene_plan["text_overlay"])
        
        # 添加颜色分级
        video = self._apply_color_grading(video)
        
        # 输出最终视频
        output_path = f"outputs/{task_id}_final_video.mp4"
        video.write_videofile(
            output_path,
            fps=30,
            codec='libx264',
            audio_codec='aac'
        )
        
        # 清理资源
        video.close()
        
        return output_path
    
    def _add_text_overlay(self, video: mp.VideoClip, text: str) -> mp.VideoClip:
        """添加文本覆盖"""
        # 创建文本片段
        txt_clip = mp.TextClip(
            text,
            fontsize=50,
            color='white',
            font='Arial-Bold'
        ).set_position(('center', 'bottom')).set_duration(video.duration)
        
        # 合成文本和视频
        return mp.CompositeVideoClip([video, txt_clip])
    
    def _apply_color_grading(self, video: mp.VideoClip) -> mp.VideoClip:
        """应用颜色分级"""
        # 简单的颜色调整（实际项目中可以使用更复杂的颜色分级）
        def color_grade(get_frame, t):
            frame = get_frame(t)
            # 轻微增加对比度和饱和度
            frame = np.clip(frame * 1.1, 0, 255).astype(np.uint8)
            return frame
        
        return video.fl(color_grade)