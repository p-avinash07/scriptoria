import os
from flask import Flask
from flask_session import Session
from backend.config import Config

def create_app(config_class=Config):
    # Absolute paths to frontend templates and static assets
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    template_dir = os.path.join(base_dir, 'frontend', 'templates')
    static_dir = os.path.join(base_dir, 'frontend', 'static')

    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.config.from_object(config_class)

    # Initialize session extension
    Session(app)

    # Register Main routes blueprint
    from backend.app.routes import main as main_bp
    app.register_blueprint(main_bp)

    # Register API blueprint
    from backend.app.api import api_bp
    app.register_blueprint(api_bp)

    return app
