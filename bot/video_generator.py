"""
Video Generator for YouTube Shorts
Creates vertical videos (1080x1920) from images/videos + audio + subtitles
"""
import os
import json
from typing import List, Dict, Optional
from moviepy.editor import (
    VideoFileClip, ImageClip, AudioFileClip, CompositeVideoClip,
    TextClip, concatenate_videoclips, ColorClip
)
from moviepy.video.fx import resize, fadein, fadeout
from config.config import Config
from bot.media_fetcher import get_media_fetcher
import random

class VideoGenerator:
    def __init__(self):
        """Initialize video generator"""
        self.width = Config.DEFAULT_VIDEO_WIDTH
        self.height = Config.DEFAULT_VIDEO_HEIGHT
        self.fps = Config.DEFAULT_VIDEO_FPS
        self.media_fetcher = get_media_fetcher()
        
        print(f"🎬 Video Generator initialized: {self.width}x{self.height} @ {self.fps}fps")
    
    def create_video(self, audio_path: str, script: str, keywords: List[str],
                     output_path: str, use_video: bool = True) -> Optional[str]:
        """
        Create complete YouTube Shorts video
        
        Args:
            audio_path: Path to voice-over audio
            script: Script text for subtitles
            keywords: Keywords for fetching background media
            output_path: Path to save final video
            use_video: If True, try to use video background; else use images
            
        Returns:
            str: Path to generated video or None
        """
        try:
            print("🎬 Starting video generation...")
            
            # Load audio to get duration
            audio = AudioFileClip(audio_path)
            duration = audio.duration
            print(f"  Audio duration: {duration:.2f}s")
            
            # Create background visual
            if use_video:
                background = self._create_video_background(keywords, duration)
            else:
                background = self._create_image_background(keywords, duration)
            
            if background is None:
                # Fallback to solid color background
                print("  Using fallback color background")
                background = self._create_color_background(duration)
            
            # Ensure background matches audio duration
            if background.duration < duration:
                # Loop background if too short
                repeats = int(duration / background.duration) + 1
                background = concatenate_videoclips([background] * repeats)
            
            background = background.subclip(0, duration)
            
            # Ensure correct size
            background = background.resize((self.width, self.height))
            
            # Add subtle fade in/out
            background = background.fx(fadein, 0.5).fx(fadeout, 0.5)
            
            # Create subtitles
            subtitle_clips = self._create_subtitles(script, duration)
            
            # Composite all elements
            print("  Compositing video...")
            final_clips = [background] + subtitle_clips
            final_video = CompositeVideoClip(final_clips, size=(self.width, self.height))
            
            # Add audio
            final_video = final_video.set_audio(audio)
            
            # Write video file
            print(f"  Writing video to: {output_path}")
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            final_video.write_videofile(
                output_path,
                fps=self.fps,
                codec=Config.VIDEO_CODEC,
                audio_codec=Config.AUDIO_CODEC,
                bitrate=Config.VIDEO_BITRATE,
                audio_bitrate=Config.AUDIO_BITRATE,
                threads=4,
                logger=None,
                preset='medium'
            )
            
            # Clean up
            audio.close()
            background.close()
            final_video.close()
            for clip in subtitle_clips:
                clip.close()
            
            print(f"✅ Video generated: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Video generation failed: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _create_video_background(self, keywords: List[str], duration: float) -> Optional[VideoFileClip]:
        """Create background from stock video"""
        print("  Fetching stock video...")
        
        video_url = self.media_fetcher.fetch_video(
            keywords=keywords,
            duration=int(duration),
            orientation='portrait'
        )
        
        if not video_url:
            return None
        
        # Download video
        temp_path = os.path.join(Config.TEMP_PATH, 'bg_video.mp4')
        downloaded = self.media_fetcher.download_media(video_url, temp_path)
        
        if not downloaded:
            return None
        
        try:
            video = VideoFileClip(downloaded)
            
            # If video is shorter than needed, loop it
            if video.duration < duration:
                repeats = int(duration / video.duration) + 1
                video = concatenate_videoclips([video] * repeats)
            
            # Trim to exact duration
            video = video.subclip(0, min(duration, video.duration))
            
            return video
        except Exception as e:
            print(f"  ⚠️  Video background creation failed: {e}")
            return None
    
    def _create_image_background(self, keywords: List[str], duration: float) -> Optional[ImageClip]:
        """Create background from stock images with transitions"""
        print("  Fetching stock images...")
        
        # Fetch multiple images for variety
        num_images = min(3, int(duration / 5) + 1)  # ~5 seconds per image
        image_urls = []
        
        for _ in range(num_images):
            img_url = self.media_fetcher.fetch_image(
                keywords=keywords,
                orientation='portrait'
            )
            if img_url:
                image_urls.append(img_url)
        
        if not image_urls:
            return None
        
        # Download images
        image_clips = []
        for i, img_url in enumerate(image_urls):
            temp_path = os.path.join(Config.TEMP_PATH, f'bg_image_{i}.jpg')
            downloaded = self.media_fetcher.download_media(img_url, temp_path)
            
            if downloaded:
                try:
                    # Create image clip
                    clip_duration = duration / len(image_urls)
                    img_clip = ImageClip(downloaded, duration=clip_duration)
                    
                    # Add subtle zoom effect
                    img_clip = img_clip.resize(lambda t: 1 + 0.1 * (t / clip_duration))
                    
                    # Add fade transitions
                    img_clip = img_clip.fx(fadein, 0.5).fx(fadeout, 0.5)
                    
                    image_clips.append(img_clip)
                except Exception as e:
                    print(f"  ⚠️  Failed to load image: {e}")
        
        if not image_clips:
            return None
        
        # Concatenate images
        try:
            final_clip = concatenate_videoclips(image_clips, method="compose")
            return final_clip
        except Exception as e:
            print(f"  ⚠️  Image concatenation failed: {e}")
            return None
    
    def _create_color_background(self, duration: float) -> ColorClip:
        """Create solid color gradient background as fallback"""
        color = self.media_fetcher.get_fallback_color()
        
        # Create gradient effect using two color clips
        clip = ColorClip(
            size=(self.width, self.height),
            color=color,
            duration=duration
        )
        
        return clip
    
    def _create_subtitles(self, script: str, duration: float) -> List[TextClip]:
        """
        Create animated subtitle clips
        
        Args:
            script: Script text
            duration: Total video duration
            
        Returns:
            List of TextClip objects
        """
        print("  Creating subtitles...")
        
        lines = [line.strip() for line in script.split('\n') if line.strip()]
        
        if not lines:
            return []
        
        # Calculate time per line
        time_per_line = duration / len(lines)
        
        subtitle_clips = []
        
        for i, line in enumerate(lines):
            start_time = i * time_per_line
            end_time = start_time + time_per_line
            
            # Create text clip with styling
            try:
                txt_clip = TextClip(
                    line,
                    fontsize=Config.SUBTITLE_FONT_SIZE,
                    color=Config.SUBTITLE_COLOR,
                    font=Config.SUBTITLE_FONT,
                    stroke_color=Config.SUBTITLE_STROKE_COLOR,
                    stroke_width=Config.SUBTITLE_STROKE_WIDTH,
                    method='caption',
                    size=(self.width - 100, None),  # Add padding
                    align='center'
                )
                
                # Position subtitle
                txt_clip = txt_clip.set_position(('center', 'bottom'))
                txt_clip = txt_clip.set_start(start_time)
                txt_clip = txt_clip.set_duration(time_per_line)
                
                # Add fade in/out animation
                txt_clip = txt_clip.fx(fadein, 0.2).fx(fadeout, 0.2)
                
                # Move subtitle up from bottom
                y_offset = self.height - 200  # 200px from bottom
                txt_clip = txt_clip.set_position(('center', y_offset))
                
                subtitle_clips.append(txt_clip)
                
            except Exception as e:
                print(f"  ⚠️  Failed to create subtitle for line {i}: {e}")
                continue
        
        print(f"  Created {len(subtitle_clips)} subtitle clips")
        return subtitle_clips
    
    def create_thumbnail(self, video_path: str, output_path: str, 
                        title: str = None) -> Optional[str]:
        """
        Create thumbnail from video
        
        Args:
            video_path: Path to video file
            output_path: Path to save thumbnail
            title: Optional title text to overlay
            
        Returns:
            str: Path to thumbnail or None
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            print("📸 Creating thumbnail...")
            
            # Extract frame from video (middle frame)
            video = VideoFileClip(video_path)
            frame_time = video.duration / 2
            frame = video.get_frame(frame_time)
            video.close()
            
            # Convert to PIL Image
            img = Image.fromarray(frame)
            
            # Resize to vertical format if needed
            img = img.resize((self.width, self.height), Image.Resampling.LANCZOS)
            
            # Add title overlay if provided
            if title:
                draw = ImageDraw.Draw(img)
                
                # Use default font (for better compatibility)
                try:
                    font = ImageFont.truetype("arial.ttf", 80)
                except:
                    font = ImageFont.load_default()
                
                # Add text with background
                text_bbox = draw.textbbox((0, 0), title, font=font)
                text_width = text_bbox[2] - text_bbox[0]
                text_height = text_bbox[3] - text_bbox[1]
                
                # Position text
                text_x = (self.width - text_width) // 2
                text_y = self.height - 300
                
                # Draw semi-transparent background
                padding = 20
                draw.rectangle(
                    [text_x - padding, text_y - padding, 
                     text_x + text_width + padding, text_y + text_height + padding],
                    fill=(0, 0, 0, 180)
                )
                
                # Draw text with outline
                outline_range = 3
                for adj_x in range(-outline_range, outline_range + 1):
                    for adj_y in range(-outline_range, outline_range + 1):
                        draw.text((text_x + adj_x, text_y + adj_y), title, 
                                font=font, fill='black')
                
                draw.text((text_x, text_y), title, font=font, fill='white')
            
            # Save thumbnail
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            img.save(output_path, 'JPEG', quality=95)
            
            print(f"✅ Thumbnail created: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Thumbnail creation failed: {e}")
            return None


# Singleton instance
_video_generator = None

def get_video_generator() -> VideoGenerator:
    """Get VideoGenerator singleton"""
    global _video_generator
    if _video_generator is None:
        _video_generator = VideoGenerator()
    return _video_generator
