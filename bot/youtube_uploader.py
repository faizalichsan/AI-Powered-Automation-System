"""
YouTube Uploader
Handles OAuth authentication and video uploads to YouTube
"""
import os
import pickle
from typing import Dict, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from config.config import Config
from database.db import get_db

# YouTube API scopes
SCOPES = ['https://www.googleapis.com/auth/youtube.upload',
          'https://www.googleapis.com/auth/youtube']

class YouTubeUploader:
    def __init__(self):
        """Initialize YouTube uploader"""
        self.db = get_db()
        self.youtube = None
        self.credentials = None
        
        print("📺 YouTube Uploader initialized")
    
    def authenticate(self, channel_id: int = None) -> bool:
        """
        Authenticate with YouTube API
        
        Args:
            channel_id: Database channel ID (optional)
            
        Returns:
            bool: True if authenticated successfully
        """
        try:
            token_file = 'token.pickle'
            creds = None
            
            # Load existing credentials
            if os.path.exists(token_file):
                with open(token_file, 'rb') as token:
                    creds = pickle.load(token)
            
            # Refresh or create new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    # Create credentials file from env variables
                    client_config = {
                        "installed": {
                            "client_id": Config.YOUTUBE_CLIENT_ID,
                            "client_secret": Config.YOUTUBE_CLIENT_SECRET,
                            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                            "token_uri": "https://oauth2.googleapis.com/token",
                            "redirect_uris": [Config.YOUTUBE_REDIRECT_URI]
                        }
                    }
                    
                    flow = InstalledAppFlow.from_client_config(
                        client_config, SCOPES
                    )
                    creds = flow.run_local_server(port=5000)
                
                # Save credentials
                with open(token_file, 'wb') as token:
                    pickle.dump(creds, token)
            
            self.credentials = creds
            self.youtube = build('youtube', 'v3', credentials=creds)
            
            print("✅ YouTube authentication successful")
            return True
            
        except Exception as e:
            print(f"❌ YouTube authentication failed: {e}")
            return False
    
    def upload_video(self, video_path: str, title: str, description: str,
                    tags: list, category_id: str = None, 
                    privacy_status: str = None) -> Optional[Dict]:
        """
        Upload video to YouTube as Short
        
        Args:
            video_path: Path to video file
            title: Video title
            description: Video description
            tags: List of tags
            category_id: YouTube category ID
            privacy_status: 'public', 'private', or 'unlisted'
            
        Returns:
            dict: {video_id, url} or None
        """
        if not self.youtube:
            if not self.authenticate():
                return None
        
        # Check quota
        quota = self.db.get_today_quota()
        if quota['quota_used'] + 1600 > quota['quota_limit']:
            print("❌ YouTube API quota exceeded for today")
            return None
        
        if quota['uploads_count'] >= Config.MAX_DAILY_UPLOADS:
            print(f"❌ Max daily uploads ({Config.MAX_DAILY_UPLOADS}) reached")
            return None
        
        try:
            print(f"📤 Uploading video: {title}")
            
            category_id = category_id or Config.UPLOAD_CATEGORY
            privacy_status = privacy_status or Config.UPLOAD_PRIVACY
            
            # Add #Shorts to title and description for YouTube Shorts
            if '#Shorts' not in title and '#shorts' not in title.lower():
                title = f"{title} #Shorts"
            
            if '#Shorts' not in description:
                description = f"{description}\n\n#Shorts"
            
            # Request body
            body = {
                'snippet': {
                    'title': title[:100],  # YouTube max 100 chars
                    'description': description[:5000],  # YouTube max 5000 chars
                    'tags': tags[:15],  # Max 15 tags
                    'categoryId': category_id
                },
                'status': {
                    'privacyStatus': privacy_status,
                    'selfDeclaredMadeForKids': False,
                }
            }
            
            # Media file
            media = MediaFileUpload(
                video_path,
                mimetype='video/mp4',
                resumable=True,
                chunksize=1024*1024  # 1MB chunks
            )
            
            # Execute upload
            request = self.youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )
            
            response = None
            print("  Uploading...")
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"  Progress: {progress}%")
            
            video_id = response['id']
            video_url = f"https://www.youtube.com/shorts/{video_id}"
            
            # Update quota
            self.db.increment_quota_usage(cost=1600)
            
            print(f"✅ Video uploaded successfully!")
            print(f"   Video ID: {video_id}")
            print(f"   URL: {video_url}")
            
            return {
                'video_id': video_id,
                'url': video_url,
                'title': title,
                'privacy': privacy_status
            }
            
        except Exception as e:
            print(f"❌ Video upload failed: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_video_statistics(self, video_id: str) -> Optional[Dict]:
        """
        Get video statistics from YouTube
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            dict: {views, likes, comments} or None
        """
        if not self.youtube:
            if not self.authenticate():
                return None
        
        try:
            request = self.youtube.videos().list(
                part='statistics',
                id=video_id
            )
            response = request.execute()
            
            if not response.get('items'):
                return None
            
            stats = response['items'][0]['statistics']
            
            return {
                'views': int(stats.get('viewCount', 0)),
                'likes': int(stats.get('likeCount', 0)),
                'comments': int(stats.get('commentCount', 0))
            }
            
        except Exception as e:
            print(f"⚠️  Failed to get video statistics: {e}")
            return None
    
    def update_all_video_stats(self):
        """Update statistics for all uploaded videos"""
        print("📊 Updating video statistics...")
        
        videos = self.db.get_all_videos(status='uploaded')
        updated_count = 0
        
        for video in videos:
            if not video.get('youtube_id'):
                continue
            
            stats = self.get_video_statistics(video['youtube_id'])
            if stats:
                self.db.update_video_stats(
                    video['id'],
                    stats['views'],
                    stats['likes'],
                    stats['comments']
                )
                updated_count += 1
        
        print(f"✅ Updated statistics for {updated_count} videos")


# Singleton instance
_youtube_uploader = None

def get_youtube_uploader() -> YouTubeUploader:
    """Get YouTubeUploader singleton"""
    global _youtube_uploader
    if _youtube_uploader is None:
        _youtube_uploader = YouTubeUploader()
    return _youtube_uploader
