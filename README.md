# 🎬 YouTube Shorts Auto Bot

**AI-Powered Automation System untuk Generate & Upload YouTube Shorts Secara Otomatis**

Bot ini dapat menghasilkan ide konten, script, voice-over, video vertical, dan menguploadnya ke YouTube Shorts secara otomatis - **100% GRATIS!**

---

## ⭐ Fitur Utama

### 🤖 AI Content Generation
- ✅ Generate ide konten viral menggunakan Google Gemini AI
- ✅ Buat script narasi 7-20 baris (10-60 detik)
- ✅ Template-based fallback jika AI tidak tersedia
- ✅ Anti-duplicate content checker

### 🎤 Voice-Over Generation
- ✅ Coqui TTS (high quality, open-source)
- ✅ pyttsx3 offline fallback
- ✅ Support bahasa Indonesia
- ✅ Adjustable speed

### 🎥 Video Generation
- ✅ Format vertical (1080x1920) untuk YouTube Shorts
- ✅ Stock video/image dari Pexels & Unsplash
- ✅ Animated subtitles dengan timing otomatis
- ✅ Thumbnail generator otomatis
- ✅ Fallback solid color backgrounds

### 📤 YouTube Integration
- ✅ Upload otomatis ke YouTube Shorts
- ✅ OAuth2 authentication
- ✅ SEO-optimized metadata (title, description, tags)
- ✅ Quota management (max 6 uploads/hari)
- ✅ Statistics tracking (views, likes, comments)

### ⏰ Automation
- ✅ Cron-based scheduling (APScheduler)
- ✅ Multi-niche support
- ✅ Multi-channel support
- ✅ Error recovery otomatis

### 🎨 Admin Dashboard
- ✅ Modern UI dengan TailwindCSS
- ✅ Login authentication (bcrypt)
- ✅ Video management
- ✅ Niche management
- ✅ Schedule management
- ✅ Real-time statistics
- ✅ Error log viewer

---

## 🚀 Quick Start

### 1. Clone Repository
```bash
cd c:\xampp\htdocs
git clone <repository-url> youtube-shorts-bot
cd youtube-shorts-bot
```

### 2. Install Dependencies
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 3. Setup Environment
```bash
# Copy .env.example to .env
copy .env.example .env

# Edit .env dengan API keys Anda
notepad .env
```

**Required API Keys:**
- Google Gemini API Key (https://makersuite.google.com/app/apikey)
- YouTube Data API credentials (https://console.cloud.google.com/)
- Pexels API Key (https://www.pexels.com/api/)
- Unsplash Access Key (https://unsplash.com/developers)

### 4. Initialize Database
```bash
python -c "from database.db import get_db; get_db()"
```

### 5. Run Dashboard
```bash
python dashboard/app.py
```

Dashboard akan berjalan di: http://localhost:5000

**Default Login:**
- Username: `admin`
- Password: `admin123`

---

## 📋 API Keys Setup Guide

### 1. Google Gemini API

1. Kunjungi: https://makersuite.google.com/app/apikey
2. Login dengan Google Account
3. Create API Key
4. Copy API key ke `.env`:
   ```
   GEMINI_API_KEY=your-api-key-here
   ```

### 2. YouTube Data API

1. Kunjungi: https://console.cloud.google.com/
2. Create New Project
3. Enable "YouTube Data API v3"
4. Create OAuth 2.0 Client ID:
   - Application type: Web application
   - Authorized redirect URIs: `http://localhost:5000/oauth2callback`
5. Download credentials JSON
6. Copy ke `.env`:
   ```
   YOUTUBE_CLIENT_ID=your-client-id
   YOUTUBE_CLIENT_SECRET=your-client-secret
   ```

### 3. Pexels API

1. Kunjungi: https://www.pexels.com/api/
2. Sign up & Create API Key
3. Copy ke `.env`:
   ```
   PEXELS_API_KEY=your-api-key
   ```

### 4. Unsplash API

1. Kunjungi: https://unsplash.com/developers
2. Register Application
3. Get Access Key
4. Copy ke `.env`:
   ```
   UNSPLASH_ACCESS_KEY=your-access-key
   ```

---

## 🎯 Usage

### Manual Video Generation

```bash
python bot/pipeline.py <niche_id> [duration] [channel_id]

# Example:
python bot/pipeline.py 1 30 1
```

### Start Auto Scheduler

```bash
python bot/scheduler.py
```

### Via Dashboard

1. Login ke dashboard
2. Klik "Generate Video" di dashboard
3. Pilih niche dan durasi
4. Klik "Generate"

---

## 📂 Project Structure

```
youtube-shorts-bot/
├── bot/                          # Core bot logic
│   ├── content_generator.py    # AI content generation
│   ├── tts_engine.py           # Text-to-speech
│   ├── media_fetcher.py        # Stock media APIs
│   ├── video_generator.py     # Video creation
│   ├── youtube_uploader.py    # YouTube upload
│   ├── pipeline.py            # Main orchestrator
│   └── scheduler.py           # Auto scheduling
│
├── dashboard/                   # Flask web dashboard
│   ├── app.py                 # Main Flask app
│   ├── templates/             # HTML templates
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── niches.html
│   │   ├── videos.html
│   │   ├── schedules.html
│   │   ├── settings.html
│   │   └── logs.html
│   └── static/                # CSS/JS assets
│
├── database/                    # Database layer
│   ├── schema.sql            # Database schema
│   └── db.py                 # Database helpers
│
├── config/                      # Configuration
│   └── config.py
│
├── media/                       # Generated media
│   ├── output/               # Final videos
│   ├── thumbnails/          # Thumbnails
│   ├── audio/               # Voice-overs
│   └── temp/                # Temporary files
│
├── logs/                        # Application logs
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
├── .gitignore
└── README.md
```

---

## 🏗️ Deployment

### Option 1: Railway (Recommended)

1. Install Railway CLI:
```bash
npm install -g @railway/cli
```

2. Login & Deploy:
```bash
railway login
railway init
railway up
```

3. Set environment variables di Railway dashboard

### Option 2: Render

1. Create `render.yaml` (already included)
2. Connect GitHub repo to Render
3. Deploy automatically

### Option 3: Replit

1. Import project to Replit
2. Install packages: `pip install -r requirements.txt`
3. Set secrets in Replit
4. Run: `python dashboard/app.py`

---

## 🔧 Configuration

Edit `.env` untuk konfigurasi:

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | - |
| `YOUTUBE_CLIENT_ID` | YouTube OAuth client ID | - |
| `YOUTUBE_CLIENT_SECRET` | YouTube OAuth secret | - |
| `PEXELS_API_KEY` | Pexels API key | - |
| `UNSPLASH_ACCESS_KEY` | Unsplash access key | - |
| `DEFAULT_VIDEO_DURATION_MIN` | Min video duration (s) | 15 |
| `DEFAULT_VIDEO_DURATION_MAX` | Max video duration (s) | 60 |
| `VOICE_ENGINE` | TTS engine (coqui/pyttsx3) | coqui |
| `UPLOAD_PRIVACY` | Video privacy | public |
| `MAX_DAILY_UPLOADS` | Max uploads per day | 6 |

---

## 📊 Database Schema

### Main Tables:
- **users** - Admin users
- **channels** - YouTube channels
- **niches** - Content niches/categories
- **videos** - Generated videos
- **schedules** - Posting schedules
- **content_ideas** - Content ideas pool
- **api_usage** - YouTube quota tracking
- **error_logs** - Error tracking
- **settings** - System settings

---

## ❓ Troubleshooting

### Video Generation Fails

**Problem:** Video generation returns None or fails

**Solutions:**
1. Check API keys are correct in `.env`
2. Verify internet connection
3. Check error logs: `/logs` di dashboard
4. Try manual generation: `python bot/pipeline.py 1 30 1`

### YouTube Upload Fails

**Problem:** "YouTube authentication failed"

**Solutions:**
1. Setup OAuth credentials correctly
2. Run first upload manually to authenticate
3. Check quota in dashboard (max 6/day)
4. Verify redirect URI: `http://localhost:5000/oauth2callback`

### TTS Initialization Fails

**Problem:** "No TTS engine available"

**Solutions:**
1. Install dependencies: `pip install TTS pyttsx3`
2. Set `VOICE_ENGINE=pyttsx3` in `.env` for offline mode
3. Windows: Install Visual C++ Redistributables

### FFmpeg Not Found

**Problem:** "FFmpeg not found"

**Solutions:**
1. Download FFmpeg: https://ffmpeg.org/download.html
2. Add to PATH environment variable
3. Restart terminal/IDE

---

## 🎓 How It Works

```mermaid
graph TD
    A[Scheduler Triggered] --> B[Generate Content Idea]
    B --> C[Generate Script]
    C --> D[Generate Voice-Over]
    D --> E[Fetch Stock Media]
    E --> F[Create Video + Subtitles]
    F --> G[Generate Thumbnail]
    G --> H[Upload to YouTube]
    H --> I[Update Stats]
```

**Pipeline Steps:**
1. **Content Idea** - AI generates viral content idea based on niche
2. **Script Generation** - Creates 7-20 line script (10-60s)
3. **Voice-Over** - TTS converts script to audio
4. **Media Fetch** - Gets stock video/images from Pexels/Unsplash
5. **Video Creation** - MoviePy combines media + audio + subtitles
6. **Thumbnail** - Extracts frame and adds title overlay
7. **YouTube Upload** - OAuth2 upload as Shorts format
8. **Statistics** - Tracks views, likes, comments

---

## 📈 Performance & Limits

| Metric | Limit | Notes |
|--------|-------|-------|
| YouTube API Quota | 10,000 units/day | 1 upload = 1,600 units |
| Max Uploads/Day | ~6 videos | Based on quota |
| Video Duration | 15-60 seconds | YouTube Shorts limit |
| Video Resolution | 1080x1920 | Vertical format |
| Pexels API | 200 requests/hour | Free tier |
| Unsplash API | 50 requests/hour | Free tier |
| Gemini API | Free tier limits | Check Google AI Studio |

---

## 🛡️ Security

- ✅ Bcrypt password hashing
- ✅ Flask session management
- ✅ Environment variables for secrets
- ✅ `.gitignore` untuk sensitive files
- ✅ OAuth2 for YouTube authentication

**IMPORTANT:** Ganti default password setelah deploy!

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

---

## 📝 License

MIT License - Free to use and modify

---

## 🙏 Credits

**Technologies Used:**
- [Google Gemini AI](https://ai.google.dev/) - Content generation
- [Coqui TTS](https://github.com/coqui-ai/TTS) - Text-to-speech
- [MoviePy](https://zulko.github.io/moviepy/) - Video editing
- [Flask](https://flask.palletsprojects.com/) - Web dashboard
- [TailwindCSS](https://tailwindcss.com/) - UI styling
- [Pexels](https://www.pexels.com/) - Stock videos/images
- [Unsplash](https://unsplash.com/) - Stock images

---

## 📞 Support

Jika ada pertanyaan atau issues:
1. Check Troubleshooting section
2. Review error logs di `/logs`
3. Open GitHub issue

---

**Made with ❤️ by AI-Powered Automation**

*YouTube Shorts Auto Bot - 100% Free & Open Source*
