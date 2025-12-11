"""
Configuration loader for YouTube Shorts Bot
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # ============ APP SETTINGS ============
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # ============ DATABASE ============
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'database/bot.db')
    
    # ============ ADMIN ============
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # ============ GOOGLE GEMINI API ============
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-pro')
    
    # ============ YOUTUBE API ============
    YOUTUBE_CLIENT_ID = os.getenv('YOUTUBE_CLIENT_ID', '')
    YOUTUBE_CLIENT_SECRET = os.getenv('YOUTUBE_CLIENT_SECRET', '')
    YOUTUBE_REDIRECT_URI = os.getenv('YOUTUBE_REDIRECT_URI', 'http://localhost:5000/oauth2callback')
    YOUTUBE_REFRESH_TOKEN = os.getenv('YOUTUBE_REFRESH_TOKEN', '')
    
    # ============ STOCK MEDIA APIs ============
    PEXELS_API_KEY = os.getenv('PEXELS_API_KEY', '')
    UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY', '')
    
    # ============ VIDEO SETTINGS ============
    DEFAULT_VIDEO_WIDTH = int(os.getenv('DEFAULT_VIDEO_WIDTH', 1080))
    DEFAULT_VIDEO_HEIGHT = int(os.getenv('DEFAULT_VIDEO_HEIGHT', 1920))
    DEFAULT_VIDEO_FPS = int(os.getenv('DEFAULT_VIDEO_FPS', 30))
    DEFAULT_VIDEO_DURATION_MIN = int(os.getenv('DEFAULT_VIDEO_DURATION_MIN', 15))
    DEFAULT_VIDEO_DURATION_MAX = int(os.getenv('DEFAULT_VIDEO_DURATION_MAX', 60))
    
    # Video codec settings
    VIDEO_CODEC = 'libx264'
    AUDIO_CODEC = 'aac'
    VIDEO_BITRATE = '2000k'
    AUDIO_BITRATE = '128k'
    
    # ============ VOICE SETTINGS ============
    DEFAULT_VOICE_LANGUAGE = os.getenv('DEFAULT_VOICE_LANGUAGE', 'id')
    DEFAULT_VOICE_SPEED = float(os.getenv('DEFAULT_VOICE_SPEED', 1.0))
    VOICE_ENGINE = os.getenv('VOICE_ENGINE', 'coqui')  # coqui or pyttsx3
    
    # ============ UPLOAD SETTINGS ============
    UPLOAD_PRIVACY = os.getenv('UPLOAD_PRIVACY', 'public')  # public, private, unlisted
    UPLOAD_CATEGORY = os.getenv('UPLOAD_CATEGORY', '22')  # 22 = People & Blogs
    MAX_DAILY_UPLOADS = int(os.getenv('MAX_DAILY_UPLOADS', 6))
    
    # ============ SCHEDULER SETTINGS ============
    ENABLE_AUTO_SCHEDULER = os.getenv('ENABLE_AUTO_SCHEDULER', 'true').lower() == 'true'
    SCHEDULER_TIMEZONE = os.getenv('SCHEDULER_TIMEZONE', 'Asia/Jakarta')
    
    # ============ PATHS ============
    BASE_DIR = Path(__file__).parent.parent
    MEDIA_OUTPUT_PATH = os.getenv('MEDIA_OUTPUT_PATH', 'media/output')
    THUMBNAIL_PATH = os.getenv('THUMBNAIL_PATH', 'media/thumbnails')
    AUDIO_PATH = os.getenv('AUDIO_PATH', 'media/audio')
    TEMP_PATH = os.getenv('TEMP_PATH', 'media/temp')
    LOGS_PATH = os.getenv('LOGS_PATH', 'logs')
    
    # ============ AI SETTINGS ============
    AI_PROVIDER = 'gemini'  # gemini, huggingface, openai
    AI_TEMPERATURE = 0.7
    AI_MAX_TOKENS = 500
    
    # ============ CONTENT SETTINGS ============
    SCRIPT_MIN_LINES = 7
    SCRIPT_MAX_LINES = 20
    WORDS_PER_SECOND = 2.5  # For calculating duration from script
    
    # ============ SUBTITLE SETTINGS ============
    SUBTITLE_FONT = 'Arial-Bold'
    SUBTITLE_FONT_SIZE = 60
    SUBTITLE_COLOR = 'white'
    SUBTITLE_STROKE_COLOR = 'black'
    SUBTITLE_STROKE_WIDTH = 3
    SUBTITLE_POSITION = ('center', 'bottom')  # Position on video
    SUBTITLE_ANIMATION = 'word'  # 'word', 'line', 'all'
    
    # ============ TRENDING SETTINGS ============
    TRENDING_REFRESH_HOURS = 24
    TRENDING_TOPICS_LIMIT = 20
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        directories = [
            cls.MEDIA_OUTPUT_PATH,
            cls.THUMBNAIL_PATH,
            cls.AUDIO_PATH,
            cls.TEMP_PATH,
            cls.LOGS_PATH,
            'database',
            'templates'
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            # Create .gitkeep to preserve empty directories
            gitkeep_path = os.path.join(directory, '.gitkeep')
            if not os.path.exists(gitkeep_path):
                Path(gitkeep_path).touch()
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration"""
        required_keys = []
        
        # Check if critical API keys are set
        if not cls.GEMINI_API_KEY:
            print("⚠️  Warning: GEMINI_API_KEY not set")
        
        if not cls.YOUTUBE_CLIENT_ID or not cls.YOUTUBE_CLIENT_SECRET:
            print("⚠️  Warning: YouTube API credentials not set")
        
        if not cls.PEXELS_API_KEY:
            print("⚠️  Warning: PEXELS_API_KEY not set (will use fallback)")
        
        return True
    
    @classmethod
    def get_absolute_path(cls, relative_path: str) -> str:
        """Convert relative path to absolute path"""
        return os.path.join(cls.BASE_DIR, relative_path)


# Initialize configuration
Config.ensure_directories()
Config.validate_config()
