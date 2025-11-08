"""
Flask application factory and initialization.
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
import logging

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()


def create_app(config_class=None):
    """Application factory pattern."""
    app = Flask(__name__)
    
    # Load config
    if config_class is None:
        from config import DevelopmentConfig
        config_class = DevelopmentConfig
    
    app.config.from_object(config_class)

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Configure CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://127.0.0.1:5173"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type"],
            "expose_headers": ["Content-Type"],
            "supports_credentials": True
        }
    })

    # Import models FIRST (required for db.create_all)
    with app.app_context():
        from app.models import task, comment
        
        # Create database tables
        db.create_all()
        
        # Import and register blueprints INSIDE app context
        from app.routes.tasks import tasks_bp
        from app.routes.comments import comments_bp
        
        app.register_blueprint(tasks_bp)
        app.register_blueprint(comments_bp)
        
        # Debug: Print all registered routes
        print("\n" + "="*50)
        print("REGISTERED ROUTES:")
        print("="*50)
        for rule in app.url_map.iter_rules():
            methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
            print(f"{rule.endpoint:40s} {methods:20s} {rule.rule}")
        print("="*50 + "\n")

    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy'}, 200
    
    @app.route('/')
    def index():
        return {'message': 'Task Manager API', 'status': 'running'}, 200

    return app