"""
Database connection and query helper for YouTube Shorts Bot
"""
import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager
from typing import List, Dict, Any, Optional

class Database:
    def __init__(self, db_path: str = "database/bot.db"):
        self.db_path = db_path
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """Create database and tables if they don't exist"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        if not os.path.exists(self.db_path):
            # Create database and run schema
            conn = sqlite3.connect(self.db_path)
            with open('database/schema.sql', 'r', encoding='utf-8') as f:
                conn.executescript(f.read())
            conn.commit()
            conn.close()
            print(f"✅ Database created: {self.db_path}")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        try:
            yield conn
        finally:
            conn.close()
    
    def execute(self, query: str, params: tuple = ()) -> int:
        """Execute INSERT, UPDATE, DELETE queries"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        """Fetch single row"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Fetch all rows"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def execute_many(self, query: str, params_list: List[tuple]) -> None:
        """Execute multiple queries with different parameters"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, params_list)
            conn.commit()
    
    # ============ USERS ============
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        return self.fetch_one("SELECT * FROM users WHERE username = ?", (username,))
    
    def create_user(self, username: str, password_hash: str, role: str = 'admin') -> int:
        """Create new user"""
        return self.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, password_hash, role)
        )
    
    def update_last_login(self, user_id: int):
        """Update user's last login timestamp"""
        self.execute(
            "UPDATE users SET last_login = ? WHERE id = ?",
            (datetime.now(), user_id)
        )
    
    # ============ CHANNELS ============
    
    def get_all_channels(self) -> List[Dict[str, Any]]:
        """Get all channels"""
        return self.fetch_all("SELECT * FROM channels ORDER BY created_at DESC")
    
    def get_channel(self, channel_id: int) -> Optional[Dict[str, Any]]:
        """Get channel by ID"""
        return self.fetch_one("SELECT * FROM channels WHERE id = ?", (channel_id,))
    
    def create_channel(self, channel_name: str, youtube_channel_id: str = None, 
                       refresh_token: str = None) -> int:
        """Create new channel"""
        return self.execute(
            "INSERT INTO channels (channel_name, youtube_channel_id, refresh_token) VALUES (?, ?, ?)",
            (channel_name, youtube_channel_id, refresh_token)
        )
    
    def update_channel_token(self, channel_id: int, refresh_token: str):
        """Update channel refresh token"""
        self.execute(
            "UPDATE channels SET refresh_token = ?, updated_at = ? WHERE id = ?",
            (refresh_token, datetime.now(), channel_id)
        )
    
    # ============ NICHES ============
    
    def get_all_niches(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Get all niches"""
        query = "SELECT * FROM niches"
        if active_only:
            query += " WHERE active = 1"
        query += " ORDER BY name"
        return self.fetch_all(query)
    
    def get_niche(self, niche_id: int) -> Optional[Dict[str, Any]]:
        """Get niche by ID"""
        return self.fetch_one("SELECT * FROM niches WHERE id = ?", (niche_id,))
    
    def create_niche(self, name: str, description: str, keywords: str, 
                     style_settings: str = None) -> int:
        """Create new niche"""
        return self.execute(
            "INSERT INTO niches (name, description, keywords, style_settings) VALUES (?, ?, ?, ?)",
            (name, description, keywords, style_settings)
        )
    
    def update_niche(self, niche_id: int, **kwargs):
        """Update niche fields"""
        allowed_fields = ['name', 'description', 'keywords', 'style_settings', 'active']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return
        
        set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [niche_id]
        
        self.execute(f"UPDATE niches SET {set_clause} WHERE id = ?", tuple(values))
    
    # ============ VIDEOS ============
    
    def get_all_videos(self, limit: int = 100, status: str = None) -> List[Dict[str, Any]]:
        """Get all videos with optional status filter"""
        query = """
            SELECT v.*, c.channel_name, n.name as niche_name 
            FROM videos v
            LEFT JOIN channels c ON v.channel_id = c.id
            LEFT JOIN niches n ON v.niche_id = n.id
        """
        params = []
        
        if status:
            query += " WHERE v.status = ?"
            params.append(status)
        
        query += " ORDER BY v.created_at DESC LIMIT ?"
        params.append(limit)
        
        return self.fetch_all(query, tuple(params))
    
    def get_video(self, video_id: int) -> Optional[Dict[str, Any]]:
        """Get video by ID"""
        return self.fetch_one("SELECT * FROM videos WHERE id = ?", (video_id,))
    
    def create_video(self, channel_id: int, niche_id: int, title: str, 
                     description: str, script: str, **kwargs) -> int:
        """Create new video record"""
        return self.execute(
            """INSERT INTO videos (channel_id, niche_id, title, description, script, 
               tags, duration, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (channel_id, niche_id, title, description, script,
             kwargs.get('tags'), kwargs.get('duration'), kwargs.get('status', 'pending'))
        )
    
    def update_video_status(self, video_id: int, status: str, error_message: str = None):
        """Update video status"""
        self.execute(
            "UPDATE videos SET status = ?, error_message = ? WHERE id = ?",
            (status, error_message, video_id)
        )
    
    def update_video_paths(self, video_id: int, file_path: str, thumbnail_path: str):
        """Update video file paths"""
        self.execute(
            "UPDATE videos SET file_path = ?, thumbnail_path = ? WHERE id = ?",
            (file_path, thumbnail_path, video_id)
        )
    
    def update_video_youtube_id(self, video_id: int, youtube_id: str, youtube_url: str):
        """Update video with YouTube ID after upload"""
        self.execute(
            """UPDATE videos SET youtube_id = ?, youtube_url = ?, 
               uploaded_at = ?, status = 'uploaded' WHERE id = ?""",
            (youtube_id, youtube_url, datetime.now(), video_id)
        )
    
    def update_video_stats(self, video_id: int, views: int, likes: int, comments: int):
        """Update video statistics"""
        self.execute(
            """UPDATE videos SET views = ?, likes = ?, comments = ?, 
               last_stats_update = ? WHERE id = ?""",
            (views, likes, comments, datetime.now(), video_id)
        )
    
    # ============ SCHEDULES ============
    
    def get_all_schedules(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Get all schedules"""
        query = """
            SELECT s.*, c.channel_name, n.name as niche_name
            FROM schedules s
            LEFT JOIN channels c ON s.channel_id = c.id
            LEFT JOIN niches n ON s.niche_id = n.id
        """
        if active_only:
            query += " WHERE s.active = 1"
        query += " ORDER BY s.created_at DESC"
        return self.fetch_all(query)
    
    def create_schedule(self, channel_id: int, niche_id: int, cron_expression: str, **kwargs) -> int:
        """Create new schedule"""
        return self.execute(
            """INSERT INTO schedules (channel_id, niche_id, cron_expression, 
               duration_min, duration_max, voice_style, active) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (channel_id, niche_id, cron_expression, 
             kwargs.get('duration_min', 15), kwargs.get('duration_max', 60),
             kwargs.get('voice_style', 'female'), kwargs.get('active', 1))
        )
    
    def update_schedule_run_time(self, schedule_id: int, next_run: datetime):
        """Update schedule last run and next run times"""
        self.execute(
            "UPDATE schedules SET last_run = ?, next_run = ? WHERE id = ?",
            (datetime.now(), next_run, schedule_id)
        )
    
    # ============ CONTENT IDEAS ============
    
    def get_unused_ideas(self, niche_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get unused content ideas for a niche"""
        return self.fetch_all(
            "SELECT * FROM content_ideas WHERE niche_id = ? AND used = 0 LIMIT ?",
            (niche_id, limit)
        )
    
    def create_content_idea(self, niche_id: int, idea: str, script: str = None, 
                           keywords: str = None) -> int:
        """Create new content idea"""
        return self.execute(
            "INSERT INTO content_ideas (niche_id, idea, script, keywords) VALUES (?, ?, ?, ?)",
            (niche_id, idea, script, keywords)
        )
    
    def mark_idea_used(self, idea_id: int, video_id: int):
        """Mark content idea as used"""
        self.execute(
            "UPDATE content_ideas SET used = 1, video_id = ?, used_at = ? WHERE id = ?",
            (video_id, datetime.now(), idea_id)
        )
    
    # ============ API USAGE ============
    
    def get_today_quota(self) -> Dict[str, Any]:
        """Get today's API quota usage"""
        today = datetime.now().date()
        result = self.fetch_one("SELECT * FROM api_usage WHERE date = ?", (today,))
        
        if not result:
            # Create today's record
            self.execute(
                "INSERT INTO api_usage (date, quota_used, quota_limit) VALUES (?, 0, 10000)",
                (today,)
            )
            result = {'date': today, 'quota_used': 0, 'quota_limit': 10000, 'uploads_count': 0}
        
        return result
    
    def increment_quota_usage(self, cost: int = 1600):
        """Increment today's quota usage (1600 for upload)"""
        today = datetime.now().date()
        self.execute(
            """UPDATE api_usage SET quota_used = quota_used + ?, 
               uploads_count = uploads_count + 1, updated_at = ? WHERE date = ?""",
            (cost, datetime.now(), today)
        )
    
    # ============ ERROR LOGS ============
    
    def log_error(self, module: str, error_message: str, **kwargs):
        """Log error to database"""
        return self.execute(
            """INSERT INTO error_logs (module, function_name, error_type, error_message, 
               stack_trace, video_id, severity) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (module, kwargs.get('function_name'), kwargs.get('error_type'), error_message,
             kwargs.get('stack_trace'), kwargs.get('video_id'), kwargs.get('severity', 'error'))
        )
    
    def get_recent_errors(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent error logs"""
        return self.fetch_all(
            "SELECT * FROM error_logs ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
    
    # ============ SETTINGS ============
    
    def get_setting(self, key: str) -> Optional[str]:
        """Get setting value by key"""
        result = self.fetch_one("SELECT value FROM settings WHERE key = ?", (key,))
        return result['value'] if result else None
    
    def set_setting(self, key: str, value: str, description: str = None):
        """Set or update setting"""
        self.execute(
            """INSERT INTO settings (key, value, description) VALUES (?, ?, ?)
               ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = ?""",
            (key, value, description, value, datetime.now())
        )
    
    def get_all_settings(self) -> Dict[str, str]:
        """Get all settings as dictionary"""
        results = self.fetch_all("SELECT key, value FROM settings")
        return {row['key']: row['value'] for row in results}


# Singleton instance
_db_instance = None

def get_db(db_path: str = None) -> Database:
    """Get database singleton instance"""
    global _db_instance
    if _db_instance is None:
        from dotenv import load_dotenv
        load_dotenv()
        
        if db_path is None:
            db_path = os.getenv('DATABASE_PATH', 'database/bot.db')
        
        _db_instance = Database(db_path)
    return _db_instance
