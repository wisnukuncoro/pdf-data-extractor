"""
PDF upload and extraction routes.
"""
import os
from flask import Blueprint, request, jsonify, current_app

from ..utils.file_handler import save_uploaded_file, cleanup_file


pdf_bp = Blueprint('pdf', __name__, url_prefix='/api/pdf')


@pdf_bp.route('/upload', methods=['POST'])
def upload_pdf():
    """
    Handle PDF file upload.
    
    Expects a multipart/form-data request with a 'file' field.
    
    Returns:
        JSON response with upload status and file information.
    """
    # Check if file is present in request
    if 'file' not in request.files:
        return jsonify({
            'success': False,
            'error': 'No file provided in request'
        }), 400
    
    file = request.files['file']
    
    # Validate and save the file
    upload_folder = current_app.config['UPLOAD_FOLDER']
    success, result = save_uploaded_file(file, upload_folder)
    
    if not success:
        return jsonify({
            'success': False,
            'error': result
        }), 400
    
    # Get file info
    file_size = os.path.getsize(result)
    filename = os.path.basename(result)
    
    return jsonify({
        'success': True,
        'message': 'File uploaded successfully',
        'data': {
            'filename': filename,
            'filepath': result,
            'size': file_size,
            'size_formatted': format_file_size(file_size)
        }
    })


@pdf_bp.route('/delete/<filename>', methods=['DELETE'])
def delete_pdf(filename):
    """
    Delete an uploaded PDF file.
    
    Args:
        filename: Name of the file to delete.
    
    Returns:
        JSON response with deletion status.
    """
    upload_folder = current_app.config['UPLOAD_FOLDER']
    filepath = os.path.join(upload_folder, filename)
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    if cleanup_file(filepath):
        return jsonify({
            'success': True,
            'message': 'File deleted successfully'
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Failed to delete file'
        }), 500


def format_file_size(size_bytes):
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: File size in bytes.
    
    Returns:
        Formatted string with appropriate unit.
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"
