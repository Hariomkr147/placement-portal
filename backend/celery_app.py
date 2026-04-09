# backend/celery_app.py
from celery import Celery
from config import Config

# 1. Create the instance globally so the worker and tasks can find it directly
celery = Celery(
    "placement_app",
    broker="redis://127.0.0.1:6379/0",
    backend="redis://127.0.0.1:6379/0",
    include=['tasks']
)

def make_celery(app):
    # 2. Bind it to Flask
    celery.conf.update(app.config)
    celery.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="Asia/Kolkata",
        enable_utc=False
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery