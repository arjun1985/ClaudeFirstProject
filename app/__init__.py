"""Flask application factory"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import config

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()


def create_app(config_name='development'):
    """Create and configure Flask application"""

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    # User loader for Flask-Login
    from app.models import Parent

    @login_manager.user_loader
    def load_user(user_id):
        return Parent.query.get(int(user_id))

    # Initialize OAuth
    from app.auth.routes import init_oauth
    init_oauth(app)

    # Register blueprints
    from app.auth import auth_bp
    from app.parent import parent_bp
    from app.game import game_bp
    from app.api import api_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(parent_bp, url_prefix='/parent')
    app.register_blueprint(game_bp, url_prefix='/game')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Register main routes
    from app import routes
    app.register_blueprint(routes.main_bp)

    return app
