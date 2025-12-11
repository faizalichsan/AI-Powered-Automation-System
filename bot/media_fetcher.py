"""
Media Fetcher for stock videos and images
Integrates with Pexels and Unsplash APIs
"""
import os
import requests
import random
from typing import List, Dict, Optional
from config.config import Config
import time

class MediaFetcher:
    def __init__(self):
        """Initialize media fetcher with API keys"""
        self.pexels_key = Config.PEXELS_API_KEY
        self.unsplash_key = Config.UNSPLASH_ACCESS_KEY
        
        self.pexels_enabled = bool(self.pexels_key)
        self.unsplash_enabled = bool(self.unsplash_key)
        
        # Cache to reduce API calls
        self.cache = {}
        
        print(f"📷 Media Fetcher: Pexels={'✅' if self.pexels_enabled else '❌'}, "
              f"Unsplash={'✅' if self.unsplash_enabled else '❌'}")
    
    def fetch_video(self, keywords: List[str], duration: int = 15, 
                    orientation: str = 'portrait') -> Optional[str]:
        """
        Fetch stock video from Pexels
        
        Args:
            keywords: List of search keywords
            duration: Minimum video duration in seconds
            orientation: 'portrait', 'landscape', 'square'
            
        Returns:
            str: Video download URL or None
        """
        if not self.pexels_enabled:
            print("⚠️  Pexels API not configured")
            return None
        
        query = ' '.join(keywords)
        cache_key = f"video_{query}_{orientation}"
        
        # Check cache
        if cache_key in self.cache:
            return random.choice(self.cache[cache_key])
        
        try:
            url = "https://api.pexels.com/videos/search"
            headers = {"Authorization": self.pexels_key}
            params = {
                "query": query,
                "orientation": orientation,
                "size": "medium",
                "per_page": 10
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            videos = data.get('videos', [])
            
            if not videos:
                print(f"⚠️  No videos found for: {query}")
                return None
            
            # Filter by duration and get HD video file
            suitable_videos = []
            for video in videos:
                video_files = video.get('video_files', [])
                for vf in video_files:
                    if vf.get('quality') == 'hd' and orientation in vf.get('link', ''):
                        suitable_videos.append(vf['link'])
                        break
            
            if suitable_videos:
                # Cache results
                self.cache[cache_key] = suitable_videos
                return random.choice(suitable_videos)
            else:
                # Fallback: get any HD video
                for video in videos:
                    for vf in video.get('video_files', []):
                        if vf.get('quality') == 'hd':
                            return vf['link']
            
            return None
            
        except Exception as e:
            print(f"❌ Pexels video fetch error: {e}")
            return None
    
    def fetch_image(self, keywords: List[str], orientation: str = 'portrait') -> Optional[str]:
        """
        Fetch stock image from Unsplash or Pexels
        
        Args:
            keywords: List of search keywords
            orientation: 'portrait', 'landscape', 'square'
            
        Returns:
            str: Image download URL or None
        """
        # Try Unsplash first
        if self.unsplash_enabled:
            result = self._fetch_unsplash_image(keywords, orientation)
            if result:
                return result
        
        # Fallback to Pexels
        if self.pexels_enabled:
            return self._fetch_pexels_image(keywords, orientation)
        
        return None
    
    def _fetch_unsplash_image(self, keywords: List[str], orientation: str) -> Optional[str]:
        """Fetch image from Unsplash"""
        query = ' '.join(keywords)
        cache_key = f"unsplash_{query}_{orientation}"
        
        if cache_key in self.cache:
            return random.choice(self.cache[cache_key])
        
        try:
            url = "https://api.unsplash.com/search/photos"
            headers = {"Authorization": f"Client-ID {self.unsplash_key}"}
            params = {
                "query": query,
                "orientation": orientation,
                "per_page": 10
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            if not results:
                return None
            
            image_urls = [img['urls']['regular'] for img in results]
            self.cache[cache_key] = image_urls
            
            return random.choice(image_urls)
            
        except Exception as e:
            print(f"❌ Unsplash fetch error: {e}")
            return None
    
    def _fetch_pexels_image(self, keywords: List[str], orientation: str) -> Optional[str]:
        """Fetch image from Pexels"""
        query = ' '.join(keywords)
        cache_key = f"pexels_{query}_{orientation}"
        
        if cache_key in self.cache:
            return random.choice(self.cache[cache_key])
        
        try:
            url = "https://api.pexels.com/v1/search"
            headers = {"Authorization": self.pexels_key}
            params = {
                "query": query,
                "orientation": orientation,
                "per_page": 10
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            photos = data.get('photos', [])
            
            if not photos:
                return None
            
            image_urls = [photo['src']['large'] for photo in photos]
            self.cache[cache_key] = image_urls
            
            return random.choice(image_urls)
            
        except Exception as e:
            print(f"❌ Pexels image fetch error: {e}")
            return None
    
    def download_media(self, url: str, save_path: str) -> Optional[str]:
        """
        Download media file from URL
        
        Args:
            url: Media URL
            save_path: Path to save file
            
        Returns:
            str: Path to downloaded file or None
        """
        try:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"✅ Media downloaded: {save_path}")
            return save_path
            
        except Exception as e:
            print(f"❌ Download failed: {e}")
            return None
    
    def get_fallback_color(self) -> tuple:
        """
        Get random fallback background color
        
        Returns:
            tuple: RGB color (r, g, b)
        """
        # Aesthetic gradient colors
        colors = [
            (67, 97, 238),    # Blue
            (147, 51, 234),   # Purple
            (236, 72, 153),   # Pink
            (251, 146, 60),   # Orange
            (16, 185, 129),   # Green
            (14, 165, 233),   # Sky blue
        ]
        return random.choice(colors)


# Singleton instance
_media_fetcher = None

def get_media_fetcher() -> MediaFetcher:
    """Get MediaFetcher singleton"""
    global _media_fetcher
    if _media_fetcher is None:
        _media_fetcher = MediaFetcher()
    return _media_fetcher
