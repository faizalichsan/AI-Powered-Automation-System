"""
Main Pipeline - Orchestrates the entire video generation and upload process
"""
import os
import json
from datetime import datetime
from typing import Dict, Optional
from config.config import Config
from database.db import get_db
from bot.content_generator import get_content_generator
from bot.tts_engine import get_tts_engine
from bot.media_fetcher import get_media_fetcher
from bot.video_generator import get_video_generator
from bot.youtube_uploader import get_youtube_uploader

class Pipeline:
    def __init__(self):
        """Initialize pipeline with all components"""
        self.db = get_db()
        self.content_gen = get_content_generator()
        self.tts = get_tts_engine()
        self.media_fetcher = get_media_fetcher()
        self.video_gen = get_video_generator()
        self.youtube = get_youtube_uploader()
        
        print("🚀 Pipeline initialized")
    
    def run_full_pipeline(self, niche_id: int, channel_id: int = 1, 
                         duration: int = 30, auto_upload: bool = True) -> Optional[Dict]:
        """
        Run complete pipeline: generate idea → script → voice → video → upload
        
        Args:
            niche_id: Niche ID for content
            channel_id: Channel ID for upload
            duration: Target video duration in seconds
            auto_upload: Whether to automatically upload to YouTube
            
        Returns:
            dict: Pipeline result with video_id and paths
        """
        video_id = None
        
        try:
            print("\n" + "="*60)
            print("🎬 STARTING VIDEO GENERATION PIPELINE")
            print("="*60)
            
            # Step 1: Generate content idea
            print("\n📝 Step 1: Generating content idea...")
            idea_data = self.content_gen.generate_content_idea(niche_id)
            idea = idea_data['idea']
            keywords_str = idea_data.get('keywords', '[]')
            keywords = json.loads(keywords_str) if isinstance(keywords_str, str) else keywords_str
            
            print(f"  ✅ Idea: {idea}")
            print(f"  Keywords: {', '.join(keywords[:3])}")
            
            # Step 2: Generate script
            print("\n✍️  Step 2: Generating script...")
            script_data = self.content_gen.generate_script(idea, niche_id, duration)
            script = script_data['script']
            estimated_duration = script_data['estimated_duration']
            
            print(f"  ✅ Script generated ({script_data['word_count']} words, "
                  f"{script_data['line_count']} lines)")
            print(f"  Estimated duration: {estimated_duration}s")
            
            # Check for duplicates
            if self.content_gen.check_duplicate_script(script):
                print("  ⚠️  Similar script detected, regenerating...")
                script_data = self.content_gen.generate_script(idea, niche_id, duration)
                script = script_data['script']
            
            # Step 3: Generate metadata
            print("\n📋 Step 3: Generating video metadata...")
            metadata = self.content_gen.generate_video_metadata(idea, script, keywords)
            title = metadata['title']
            description = metadata['description']
            tags = metadata['tags']
            
            print(f"  ✅ Title: {title}")
            print(f"  Tags: {', '.join(tags[:5])}...")
            
            # Create video record in database
            video_id = self.db.create_video(
                channel_id=channel_id,
                niche_id=niche_id,
                title=title,
                description=description,
                script=script,
                tags=json.dumps(tags),
                duration=int(estimated_duration),
                status='processing'
            )
            
            print(f"  📊 Video record created (ID: {video_id})")
            
            # Step 4: Generate voice-over
            print("\n🎤 Step 4: Generating voice-over...")
            audio_filename = f"audio_{video_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            audio_path = os.path.join(Config.AUDIO_PATH, audio_filename)
            
            self.tts.generate_speech(script, audio_path)
            actual_duration = self.tts.get_audio_info(audio_path)['duration']
            
            print(f"  ✅ Audio generated: {actual_duration:.2f}s")
            
            # Step 5: Generate video
            print("\n🎬 Step 5: Generating video...")
            video_filename = f"short_{video_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
            video_path = os.path.join(Config.MEDIA_OUTPUT_PATH, video_filename)
            
            generated_video = self.video_gen.create_video(
                audio_path=audio_path,
                script=script,
                keywords=keywords,
                output_path=video_path,
                use_video=True  # Try to use video backgrounds
            )
            
            if not generated_video:
                raise Exception("Video generation failed")
            
            print(f"  ✅ Video created: {video_path}")
            
            # Step 6: Generate thumbnail
            print("\n📸 Step 6: Generating thumbnail...")
            thumbnail_filename = f"thumb_{video_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            thumbnail_path = os.path.join(Config.THUMBNAIL_PATH, thumbnail_filename)
            
            self.video_gen.create_thumbnail(video_path, thumbnail_path, title)
            
            # Update video paths in database
            self.db.update_video_paths(video_id, video_path, thumbnail_path)
            self.db.update_video_status(video_id, 'completed')
            
            print(f"  ✅ Thumbnail created: {thumbnail_path}")
            
            # Step 7: Upload to YouTube (if enabled)
            youtube_result = None
            if auto_upload:
                print("\n📤 Step 7: Uploading to YouTube...")
                
                youtube_result = self.youtube.upload_video(
                    video_path=video_path,
                    title=title,
                    description=description,
                    tags=tags
                )
                
                if youtube_result:
                    self.db.update_video_youtube_id(
                        video_id,
                        youtube_result['video_id'],
                        youtube_result['url']
                    )
                    print(f"  ✅ Uploaded to YouTube: {youtube_result['url']}")
                else:
                    print("  ⚠️  YouTube upload failed")
                    self.db.update_video_status(video_id, 'upload_failed', 
                                               'YouTube upload failed')
            else:
                print("\n⏭️  Step 7: Skipping YouTube upload (auto_upload=False)")
            
            # Pipeline complete
            print("\n" + "="*60)
            print("✅ PIPELINE COMPLETED SUCCESSFULLY!")
            print("="*60)
            
            result = {
                'video_id': video_id,
                'title': title,
                'video_path': video_path,
                'thumbnail_path': thumbnail_path,
                'audio_path': audio_path,
                'duration': actual_duration,
                'youtube_result': youtube_result
            }
            
            return result
            
        except Exception as e:
            error_msg = f"Pipeline failed: {str(e)}"
            print(f"\n❌ {error_msg}")
            
            import traceback
            stack_trace = traceback.format_exc()
            print(stack_trace)
            
            # Log error to database
            if video_id:
                self.db.update_video_status(video_id, 'failed', error_msg)
            
            self.db.log_error(
                module='pipeline',
                function_name='run_full_pipeline',
                error_message=error_msg,
                stack_trace=stack_trace,
                video_id=video_id,
                severity='error'
            )
            
            return None
    
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        import glob
        
        temp_files = glob.glob(os.path.join(Config.TEMP_PATH, '*'))
        for file in temp_files:
            try:
                os.remove(file)
            except:
                pass
        
        print(f"🧹 Cleaned up {len(temp_files)} temporary files")


# Singleton instance
_pipeline = None

def get_pipeline() -> Pipeline:
    """Get Pipeline singleton"""
    global _pipeline
    if _pipeline is None:
        _pipeline = Pipeline()
    return _pipeline


# CLI interface for testing
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pipeline.py <niche_id> [duration] [channel_id]")
        print("Example: python pipeline.py 1 30 1")
        sys.exit(1)
    
    niche_id = int(sys.argv[1])
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    channel_id = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    
    pipeline = get_pipeline()
    result = pipeline.run_full_pipeline(niche_id, channel_id, duration, auto_upload=False)
    
    if result:
        print(f"\n✅ Success! Video ID: {result['video_id']}")
        print(f"Video: {result['video_path']}")
    else:
        print("\n❌ Pipeline failed")
        sys.exit(1)
