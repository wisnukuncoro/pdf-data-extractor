"""
PDF upload and extraction routes.
"""
import os
from flask import Blueprint, request, jsonify, current_app

from ..utils.file_handler import save_uploaded_file, cleanup_file
from ..services.text_extractor import TextExtractor
from ..services.table_extractor import TableExtractor
from ..services.metadata_extractor import MetadataExtractor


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


@pdf_bp.route('/extract/text', methods=['POST'])
def extract_text():
    """
    Extract text from uploaded PDF.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
        - page (optional): Specific page number to extract.
        - start_page (optional): Start of page range.
        - end_page (optional): End of page range.
    
    Returns:
        JSON response with extracted text.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    extractor = TextExtractor(filepath)
    
    # Handle different extraction modes
    if 'page' in data:
        result = extractor.extract_text_from_page(data['page'])
    elif 'start_page' in data and 'end_page' in data:
        result = extractor.extract_text_range(data['start_page'], data['end_page'])
    else:
        result = extractor.extract_all_text()
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@pdf_bp.route('/search', methods=['POST'])
def search_text():
    """
    Search for text within a PDF.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
        - query: Text to search for.
        - case_sensitive (optional): Whether search is case-sensitive.
    
    Returns:
        JSON response with search results.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data or 'query' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath and query are required'
        }), 400
    
    filepath = data['filepath']
    query = data['query']
    case_sensitive = data.get('case_sensitive', False)
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    extractor = TextExtractor(filepath)
    result = extractor.search_text(query, case_sensitive)
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@pdf_bp.route('/extract/tables', methods=['POST'])
def extract_tables():
    """
    Extract tables from uploaded PDF.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
        - page (optional): Specific page number to extract tables from.
    
    Returns:
        JSON response with extracted tables.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    extractor = TableExtractor(filepath)
    
    if 'page' in data:
        result = extractor.extract_tables_from_page(data['page'])
    else:
        result = extractor.extract_all_tables()
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@pdf_bp.route('/tables/summary', methods=['POST'])
def get_table_summary():
    """
    Get a summary of tables in the PDF.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
    
    Returns:
        JSON response with table summary.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    extractor = TableExtractor(filepath)
    result = extractor.get_table_summary()
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@pdf_bp.route('/extract/metadata', methods=['POST'])
def extract_metadata():
    """
    Extract metadata from uploaded PDF.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
    
    Returns:
        JSON response with document metadata.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    extractor = MetadataExtractor(filepath)
    result = extractor.extract_metadata()
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@pdf_bp.route('/security', methods=['POST'])
def get_security_info():
    """
    Get security information about the PDF.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
    
    Returns:
        JSON response with security information.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    extractor = MetadataExtractor(filepath)
    result = extractor.get_security_info()
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400
