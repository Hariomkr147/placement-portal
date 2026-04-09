# backend/app.py

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_caching import Cache

from config import Config
from controllers.database import db

from controllers.auth_api import auth_bp
from controllers.admin_api import admin_bp
from controllers.company_api import company_bp
from controllers.student_api import student_bp

# redis cache
cache = Cache()


def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    # CORS
    CORS(
        app,
        resources={r"/api/*": {"origins": "http://localhost:5173"}},
        supports_credentials=True
    )

    # database
    db.init_app(app)

    # JWT
    jwt = JWTManager(app)

    # redis caching
    app.config["CACHE_TYPE"] = "RedisCache"
    app.config["CACHE_REDIS_URL"] = Config.REDIS_URL
    app.config["CACHE_DEFAULT_TIMEOUT"] = 300
    cache.init_app(app)

    # register blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(company_bp, url_prefix="/api/company")
    app.register_blueprint(student_bp, url_prefix="/api/student")

    # create tables + default admin
    with app.app_context():

        db.create_all()

        from controllers.models import User
        from werkzeug.security import generate_password_hash

        admin = User.query.filter_by(role="admin").first()

        if not admin:

            admin = User(
                name="Institute Admin",
                email="admin@institute.local",
                password=generate_password_hash("admin123"),
                role="admin",
                approved=True,
                active=True
            )

            db.session.add(admin)
            db.session.commit()

            print("Default admin created")
            print("Email: admin@institute.local")
            print("Password: admin123")

    return app


app = create_app()


# celery integration
from celery_app import make_celery
celery = make_celery(app)


if __name__ == "__main__":
    app.run(debug=True)