"""
Main routes blueprint for the application.
"""
from flask import Blueprint, render_template, jsonify


main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@main_bp.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'PDF Data Extractor is running'
    })
