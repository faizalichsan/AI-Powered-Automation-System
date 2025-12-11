"""
Scheduler for automated video generation and upload
Uses APScheduler for cron-like scheduling
"""
import os
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from config.config import Config
from database.db import get_db
from bot.pipeline import get_pipeline

class AutoScheduler:
    def __init__(self):
        """Initialize scheduler"""
        self.db = get_db()
        self.pipeline = get_pipeline()
        self.scheduler = BackgroundScheduler(
            timezone=pytz.timezone(Config.SCHEDULER_TIMEZONE)
        )
        self.jobs = {}
        
        print("⏰ Auto Scheduler initialized")
    
    def start(self):
        """Start the scheduler"""
        if not Config.ENABLE_AUTO_SCHEDULER:
            print("⏸️  Auto scheduler is disabled in config")
            return
        
        # Load all active schedules from database
        self.load_schedules()
        
        # Start scheduler
        self.scheduler.start()
        print("✅ Scheduler started")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        print("⏹️  Scheduler stopped")
    
    def load_schedules(self):
        """Load all active schedules from database"""
        schedules = self.db.get_all_schedules(active_only=True)
        
        for schedule in schedules:
            self.add_schedule_job(schedule)
        
        print(f"📋 Loaded {len(schedules)} active schedules")
    
    def add_schedule_job(self, schedule: dict):
        """
        Add a schedule job
        
        Args:
            schedule: Schedule dict from database
        """
        schedule_id = schedule['id']
        cron_expression = schedule['cron_expression']
        
        # Parse cron expression (format: "minute hour day month day_of_week")
        parts = cron_expression.split()
        
        if len(parts) != 5:
            print(f"⚠️  Invalid cron expression for schedule {schedule_id}: {cron_expression}")
            return
        
        try:
            trigger = CronTrigger(
                minute=parts[0],
                hour=parts[1],
                day=parts[2],
                month=parts[3],
                day_of_week=parts[4],
                timezone=Config.SCHEDULER_TIMEZONE
            )
            
            # Add job
            job = self.scheduler.add_job(
                func=self.execute_schedule,
                trigger=trigger,
                args=[schedule],
                id=f"schedule_{schedule_id}",
                name=f"{schedule.get('niche_name', 'Unknown')} - {schedule.get('channel_name', 'Default')}",
                replace_existing=True
            )
            
            self.jobs[schedule_id] = job
            
            print(f"  ✅ Added job: {job.name} ({cron_expression})")
            
        except Exception as e:
            print(f"❌ Failed to add schedule {schedule_id}: {e}")
    
    def execute_schedule(self, schedule: dict):
        """
        Execute a scheduled task
        
        Args:
            schedule: Schedule dict from database
        """
        schedule_id = schedule['id']
        channel_id = schedule['channel_id']
        niche_id = schedule['niche_id']
        duration_min = schedule.get('duration_min', 15)
        duration_max = schedule.get('duration_max', 60)
        
        print(f"\n⏰ Executing schedule: {schedule_id} at {datetime.now()}")
        print(f"   Niche: {schedule.get('niche_name')}")
        print(f"   Channel: {schedule.get('channel_name')}")
        
        # Random duration within range
        import random
        duration = random.randint(duration_min, duration_max)
        
        try:
            # Run pipeline
            result = self.pipeline.run_full_pipeline(
                niche_id=niche_id,
                channel_id=channel_id,
                duration=duration,
                auto_upload=True
            )
            
            if result:
                print(f"✅ Schedule {schedule_id} completed successfully")
                print(f"   Video ID: {result['video_id']}")
                if result.get('youtube_result'):
                    print(f"   YouTube: {result['youtube_result']['url']}")
                
                # Update schedule last run time
                next_run = self.jobs[schedule_id].next_run_time
                self.db.update_schedule_run_time(schedule_id, next_run)
            else:
                print(f"❌ Schedule {schedule_id} failed")
                
        except Exception as e:
            print(f"❌ Schedule {schedule_id} error: {e}")
            
            # Log error
            self.db.log_error(
                module='scheduler',
                function_name='execute_schedule',
                error_message=str(e),
                severity='error'
            )
    
    def add_one_time_job(self, run_time: datetime, niche_id: int, 
                        channel_id: int, duration: int = 30):
        """
        Add a one-time scheduled job
        
        Args:
            run_time: When to run the job
            niche_id: Niche ID
            channel_id: Channel ID
            duration: Video duration
        """
        job = self.scheduler.add_job(
            func=self.pipeline.run_full_pipeline,
            trigger='date',
            run_date=run_time,
            args=[niche_id, channel_id, duration, True],
            id=f"onetime_{datetime.now().timestamp()}",
            name=f"One-time job at {run_time}"
        )
        
        print(f"✅ Added one-time job: {job.name}")
        return job
    
    def remove_schedule_job(self, schedule_id: int):
        """Remove a schedule job"""
        job_id = f"schedule_{schedule_id}"
        
        if job_id in self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
            del self.jobs[schedule_id]
            print(f"✅ Removed schedule job: {schedule_id}")
    
    def list_jobs(self):
        """List all scheduled jobs"""
        jobs = self.scheduler.get_jobs()
        
        print(f"\n📋 Active Jobs ({len(jobs)}):")
        for job in jobs:
            print(f"  - {job.name}")
            print(f"    Next run: {job.next_run_time}")


# Singleton instance
_scheduler = None

def get_scheduler() -> AutoScheduler:
    """Get AutoScheduler singleton"""
    global _scheduler
    if _scheduler is None:
        _scheduler = AutoScheduler()
    return _scheduler


# Standalone script to run scheduler
if __name__ == "__main__":
    print("🚀 Starting YouTube Shorts Auto Bot Scheduler...")
    
    scheduler = get_scheduler()
    scheduler.start()
    
    # Keep running
    try:
        import time
        while True:
            time.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.stop()
        print("\n👋 Scheduler stopped")
