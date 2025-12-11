-- ========================================
-- YOUTUBE SHORTS AUTO BOT - DATABASE SCHEMA
-- SQLite Database
-- ========================================

-- Table: users (Admin users)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Table: channels (YouTube channels)
CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_name VARCHAR(100) NOT NULL,
    youtube_channel_id VARCHAR(100) UNIQUE,
    refresh_token TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: niches (Content categories/niches)
CREATE TABLE IF NOT EXISTS niches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    keywords TEXT, -- JSON array of keywords
    style_settings TEXT, -- JSON object for visual style
    active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: videos (Generated videos)
CREATE TABLE IF NOT EXISTS videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id INTEGER,
    niche_id INTEGER,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    script TEXT NOT NULL,
    tags TEXT, -- JSON array
    file_path VARCHAR(255),
    thumbnail_path VARCHAR(255),
    duration INTEGER, -- in seconds
    status VARCHAR(20) DEFAULT 'pending', -- pending, processing, completed, uploaded, failed
    youtube_id VARCHAR(50),
    youtube_url VARCHAR(255),
    views INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    uploaded_at TIMESTAMP,
    last_stats_update TIMESTAMP,
    error_message TEXT,
    FOREIGN KEY (channel_id) REFERENCES channels(id) ON DELETE SET NULL,
    FOREIGN KEY (niche_id) REFERENCES niches(id) ON DELETE SET NULL
);

-- Table: schedules (Posting schedules)
CREATE TABLE IF NOT EXISTS schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id INTEGER NOT NULL,
    niche_id INTEGER NOT NULL,
    cron_expression VARCHAR(50) NOT NULL, -- e.g., "0 */6 * * *" for every 6 hours
    duration_min INTEGER DEFAULT 15,
    duration_max INTEGER DEFAULT 60,
    voice_style VARCHAR(20) DEFAULT 'female',
    active BOOLEAN DEFAULT 1,
    last_run TIMESTAMP,
    next_run TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (channel_id) REFERENCES channels(id) ON DELETE CASCADE,
    FOREIGN KEY (niche_id) REFERENCES niches(id) ON DELETE CASCADE
);

-- Table: content_ideas (Generated content ideas pool)
CREATE TABLE IF NOT EXISTS content_ideas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    niche_id INTEGER NOT NULL,
    idea TEXT NOT NULL,
    script TEXT,
    keywords TEXT, -- JSON array
    used BOOLEAN DEFAULT 0,
    video_id INTEGER, -- Link to video if used
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    used_at TIMESTAMP,
    FOREIGN KEY (niche_id) REFERENCES niches(id) ON DELETE CASCADE,
    FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE SET NULL
);

-- Table: api_usage (Track YouTube API quota)
CREATE TABLE IF NOT EXISTS api_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL UNIQUE,
    quota_used INTEGER DEFAULT 0,
    quota_limit INTEGER DEFAULT 10000,
    uploads_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: error_logs (Error tracking)
CREATE TABLE IF NOT EXISTS error_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module VARCHAR(50) NOT NULL,
    function_name VARCHAR(100),
    error_type VARCHAR(50),
    error_message TEXT NOT NULL,
    stack_trace TEXT,
    video_id INTEGER,
    severity VARCHAR(20) DEFAULT 'error', -- info, warning, error, critical
    resolved BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE SET NULL
);

-- Table: settings (System settings)
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key VARCHAR(100) UNIQUE NOT NULL,
    value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: trending_topics (Scraped trending topics)
CREATE TABLE IF NOT EXISTS trending_topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword VARCHAR(255) NOT NULL,
    category VARCHAR(50),
    trend_score INTEGER DEFAULT 0,
    source VARCHAR(50), -- google_trends, youtube, etc.
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

-- ========================================
-- INDEXES for performance
-- ========================================

CREATE INDEX IF NOT EXISTS idx_videos_status ON videos(status);
CREATE INDEX IF NOT EXISTS idx_videos_channel ON videos(channel_id);
CREATE INDEX IF NOT EXISTS idx_videos_niche ON videos(niche_id);
CREATE INDEX IF NOT EXISTS idx_videos_created ON videos(created_at);
CREATE INDEX IF NOT EXISTS idx_schedules_active ON schedules(active);
CREATE INDEX IF NOT EXISTS idx_content_ideas_used ON content_ideas(used);
CREATE INDEX IF NOT EXISTS idx_error_logs_created ON error_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_trending_expires ON trending_topics(expires_at);

-- ========================================
-- INITIAL DATA
-- ========================================

-- Default admin user (password: admin123)
-- Password hash for 'admin123' using bcrypt
INSERT OR IGNORE INTO users (username, password_hash, role) 
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU7bPvPZMVv6', 'admin');

-- Default settings
INSERT OR IGNORE INTO settings (key, value, description) VALUES
('site_name', 'YouTube Shorts Auto Bot', 'Application name'),
('max_daily_uploads', '6', 'Maximum uploads per day (YouTube quota)'),
('default_video_privacy', 'public', 'Default video privacy setting'),
('enable_auto_scheduler', 'true', 'Enable automatic scheduling'),
('voice_engine', 'coqui', 'Default TTS engine (coqui or pyttsx3)'),
('ai_provider', 'gemini', 'AI provider for content generation'),
('trending_refresh_hours', '24', 'Hours between trending topics refresh');

-- Sample niche
INSERT OR IGNORE INTO niches (name, description, keywords, active) VALUES
('Motivasi', 'Konten motivasi dan inspirasi', '["motivasi","inspirasi","sukses","mindset","produktif"]', 1),
('Tips Kesehatan', 'Tips kesehatan dan gaya hidup sehat', '["kesehatan","sehat","diet","olahraga","nutrisi"]', 1),
('Fakta Unik', 'Fakta-fakta menarik dan unik', '["fakta","unik","menarik","pengetahuan","edukasi"]', 1);

-- Initialize API usage tracking for today
INSERT OR IGNORE INTO api_usage (date, quota_used, quota_limit, uploads_count)
VALUES (DATE('now'), 0, 10000, 0);
