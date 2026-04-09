from celery.schedules import crontab
from celery import Celery

Celery.conf.beat_schedule = {
    # send daily reminders at 09:00 Asia/Kolkata
    "daily-deadline-reminders": {
        "task": "tasks.send_daily_deadline_reminders",
        "schedule": crontab(hour=9, minute=0, timezone="Asia/Kolkata"),
    },
    # monthly report on 1st day at 06:00 Asia/Kolkata
    "monthly-activity-report": {
        "task": "tasks.generate_monthly_activity_report",
        "schedule": crontab(day_of_month="1", hour=6, minute=0, timezone="Asia/Kolkata"),
    },
}