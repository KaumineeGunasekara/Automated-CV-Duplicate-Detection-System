import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask
from .models import db


def create_app():
    load_dotenv()
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024        # 100 MB per request
    app.config["UPLOAD_FOLDER"] = str(Path(app.root_path).parent / "uploads")

    db.init_app(app)
    from .routes import bp
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
    return app