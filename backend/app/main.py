"""
Main Flask application factory and entry point.
"""
import os
from flask import Flask
from flask_cors import CORS

from .config import get_config


def create_app(config_class=None):
    """
    Application factory function.
    
    Args:
        config_class: Configuration class to use. If None, uses environment-based config.
    
    Returns:
        Flask application instance.
    """
    app = Flask(
        __name__,
        static_folder='../../frontend/static',
        template_folder='../../frontend/templates'
    )
    
    # Load configuration
    if config_class is None:
        config_class = get_config()
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app)
    
    # Ensure upload and temp directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['TEMP_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from .routes.main import main_bp
    from .routes.pdf import pdf_bp
    from .routes.export import export_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(pdf_bp)
    app.register_blueprint(export_bp)
    
    return app


# Create app instance for running directly
app = create_app()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
