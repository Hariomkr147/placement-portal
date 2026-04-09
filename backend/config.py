import os

class Config:
    SECRET_KEY = "placement-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///placement.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = "jwt-secret"
    
    # Change these three lines to use 127.0.0.1 instead of localhost
    REDIS_URL = "redis://127.0.0.1:6379/0"
    broker_url = "redis://127.0.0.1:6379/0"
    result_backend = "redis://127.0.0.1:6379/0"






   