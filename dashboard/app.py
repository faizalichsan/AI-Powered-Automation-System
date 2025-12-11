"""
Flask Dashboard for YouTube Shorts Bot
Main application file
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from functools import wraps
import os
import json
from datetime import datetime
import bcrypt
from config.config import Config
from database.db import get_db
from bot.pipeline import get_pipeline
from bot.scheduler import get_scheduler
from bot.youtube_uploader import get_youtube_uploader

# Initialize Flask app
app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# Initialize components
db = get_db()
pipeline = get_pipeline()
scheduler = get_scheduler()
youtube = get_youtube_uploader()

# Start scheduler in background
if Config.ENABLE_AUTO_SCHEDULER:
    scheduler.start()

# ========== AUTH DECORATORS ==========

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ========== AUTH ROUTES ==========

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check credentials
        user = db.get_user_by_username(username)
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            session['user_id'] = user['id']
            session['username'] = user['username']
            
            # Update last login
            db.update_last_login(user['id'])
            
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid credentials")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ========== MAIN ROUTES ==========

@app.route('/')
@login_required
def dashboard():
    # Get statistics
    total_videos = len(db.get_all_videos(limit=1000))
    uploaded_videos = len(db.get_all_videos(status='uploaded'))
    
    recent_videos = db.get_all_videos(limit=10)
    
    # Calculate total views/likes
    total_views = sum(v.get('views', 0) for v in recent_videos)
    total_likes = sum(v.get('likes', 0) for v in recent_videos)
    
    # Get quota info
    quota = db.get_today_quota()
    
    # Get active schedules
    active_schedules = db.get_all_schedules(active_only=True)
    
    return render_template('dashboard.html',
                         total_videos=total_videos,
                         uploaded_videos=uploaded_videos,
                         total_views=total_views,
                         total_likes=total_likes,
                         quota=quota,
                         recent_videos=recent_videos,
                         active_schedules=active_schedules,
                         username=session.get('username'))

@app.route('/niches')
@login_required
def niches():
    all_niches = db.get_all_niches()
    return render_template('niches.html', niches=all_niches)

@app.route('/videos')
@login_required
def videos():
    status_filter = request.args.get('status')
    all_videos = db.get_all_videos(limit=100, status=status_filter)
    return render_template('videos.html', videos=all_videos, status_filter=status_filter)

@app.route('/schedules')
@login_required
def schedules():
    all_schedules = db.get_all_schedules()
    channels = db.get_all_channels()
    niches = db.get_all_niches(active_only=True)
    return render_template('schedules.html', 
                         schedules=all_schedules,
                         channels=channels,
                         niches=niches)

@app.route('/settings')
@login_required
def settings():
    all_settings = db.get_all_settings()
    channels = db.get_all_channels()
    return render_template('settings.html', 
                         settings=all_settings,
                         channels=channels)

@app.route('/logs')
@login_required
def logs():
    recent_logs = db.get_recent_errors(limit=100)
    return render_template('logs.html', logs=recent_logs)

# ========== API ROUTES ==========

@app.route('/api/generate-video', methods=['POST'])
@login_required
def api_generate_video():
    data = request.json
    niche_id = data.get('niche_id')
    channel_id = data.get('channel_id', 1)
    duration = data.get('duration', 30)
    auto_upload = data.get('auto_upload', False)
    
    # Run pipeline asynchronously
    result = pipeline.run_full_pipeline(niche_id, channel_id, duration, auto_upload)
    
    if result:
        return jsonify({'success': True, 'video_id': result['video_id']})
    else:
        return jsonify({'success': False, 'error': 'Video generation failed'}), 500

@app.route('/api/niches', methods=['GET', 'POST', 'PUT', 'DELETE'])
@login_required
def api_niches():
    if request.method == 'GET':
        niches = db.get_all_niches()
        return jsonify(niches)
    
    elif request.method == 'POST':
        data = request.json
        niche_id = db.create_niche(
            name=data['name'],
            description=data.get('description', ''),
            keywords=json.dumps(data.get('keywords', []))
        )
        return jsonify({'success': True, 'niche_id': niche_id})
    
    elif request.method == 'PUT':
        data = request.json
        niche_id = data['id']
        db.update_niche(niche_id, **data)
        return jsonify({'success': True})
    
    elif request.method == 'DELETE':
        niche_id = request.args.get('id')
        db.update_niche(int(niche_id), active=0)
        return jsonify({'success': True})

@app.route('/api/schedules', methods=['POST', 'DELETE'])
@login_required
def api_schedules():
    if request.method == 'POST':
        data = request.json
        schedule_id = db.create_schedule(
            channel_id=data['channel_id'],
            niche_id=data['niche_id'],
            cron_expression=data['cron_expression'],
            duration_min=data.get('duration_min', 15),
            duration_max=data.get('duration_max', 60),
            voice_style=data.get('voice_style', 'female')
        )
        
        # Reload scheduler
        scheduler.load_schedules()
        
        return jsonify({'success': True, 'schedule_id': schedule_id})
    
    elif request.method == 'DELETE':
        schedule_id = int(request.args.get('id'))
        scheduler.remove_schedule_job(schedule_id)
        # In real app, also delete from database
        return jsonify({'success': True})

@app.route('/api/video/<int:video_id>')
@login_required
def api_video(video_id):
    video = db.get_video(video_id)
    if video:
        return jsonify(video)
    else:
        return jsonify({'error': 'Video not found'}), 404

@app.route('/api/stats/update')
@login_required
def api_stats_update():
    youtube.update_all_video_stats()
    return jsonify({'success': True})

@app.route('/api/quota')
@login_required
def api_quota():
    quota = db.get_today_quota()
    return jsonify(quota)

# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500

# ========== RUN APP ==========

if __name__ == '__main__':
    print(f"🚀 Starting YouTube Shorts Bot Dashboard on {Config.HOST}:{Config.PORT}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.FLASK_DEBUG
    )
