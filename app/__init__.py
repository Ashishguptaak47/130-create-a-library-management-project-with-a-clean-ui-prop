import os
from flask import Flask
from app.database import init_db

def create_app(db_path: str = "library.db") -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.urandom(24)
    app.config["DATABASE"] = db_path

    init_db(db_path)

    from app.routes import library_bp
    app.register_blueprint(library_bp)

    return app
