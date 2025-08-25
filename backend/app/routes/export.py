"""
Export routes for data extraction results.
"""
import os
from flask import Blueprint, request, jsonify, send_file, current_app

from ..services.data_exporter import DataExporter
from ..services.text_extractor import TextExtractor
from ..services.table_extractor import TableExtractor
from ..services.metadata_extractor import MetadataExtractor


export_bp = Blueprint('export', __name__, url_prefix='/api/export')


@export_bp.route('/json', methods=['POST'])
def export_json():
    """
    Export extraction results to JSON.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
        - include: List of what to include ['text', 'tables', 'metadata'].
        - download: Whether to return as downloadable file.
    
    Returns:
        JSON response with exported data or file download.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    include = data.get('include', ['text', 'tables', 'metadata'])
    download = data.get('download', False)
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    # Extract requested data
    extraction_data = {}
    
    if 'text' in include:
        extractor = TextExtractor(filepath)
        extraction_data['text'] = extractor.extract_all_text()
    
    if 'tables' in include:
        extractor = TableExtractor(filepath)
        extraction_data['tables'] = extractor.extract_all_tables()
    
    if 'metadata' in include:
        extractor = MetadataExtractor(filepath)
        extraction_data['metadata'] = extractor.extract_metadata()
    
    # Export to JSON
    temp_folder = current_app.config['TEMP_FOLDER']
    exporter = DataExporter(temp_folder)
    
    if download:
        # Save to file and return as download
        filename = os.path.splitext(os.path.basename(filepath))[0] + '_export'
        result = exporter.export_to_json(extraction_data, filename=filename)
        
        if result['success'] and result['filepath']:
            return send_file(
                result['filepath'],
                mimetype='application/json',
                as_attachment=True,
                download_name=f"{filename}.json"
            )
        else:
            return jsonify(result), 400
    else:
        # Return JSON content directly
        result = exporter.export_to_json(extraction_data, filename=None)
        if result['success']:
            return jsonify({
                'success': True,
                'data': extraction_data
            })
        else:
            return jsonify(result), 400


@export_bp.route('/csv', methods=['POST'])
def export_csv():
    """
    Export extraction results to CSV.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
        - include: List of what to include ['text', 'tables', 'metadata'].
        - download: Whether to return as downloadable file.
    
    Returns:
        CSV file download or CSV content.
    """
    data = request.get_json()
    
    if not data or 'filepath' not in data:
        return jsonify({
            'success': False,
            'error': 'filepath is required'
        }), 400
    
    filepath = data['filepath']
    include = data.get('include', ['text', 'tables', 'metadata'])
    download = data.get('download', True)
    
    if not os.path.exists(filepath):
        return jsonify({
            'success': False,
            'error': 'File not found'
        }), 404
    
    # Extract requested data
    extraction_data = {}
    
    if 'text' in include:
        extractor = TextExtractor(filepath)
        extraction_data['text'] = extractor.extract_all_text()
    
    if 'tables' in include:
        extractor = TableExtractor(filepath)
        extraction_data['tables'] = extractor.extract_all_tables()
    
    if 'metadata' in include:
        extractor = MetadataExtractor(filepath)
        extraction_data['metadata'] = extractor.extract_metadata()
    
    # Export to CSV
    temp_folder = current_app.config['TEMP_FOLDER']
    exporter = DataExporter(temp_folder)
    
    filename = os.path.splitext(os.path.basename(filepath))[0] + '_export'
    
    if download:
        result = exporter.export_to_csv(extraction_data, filename=filename)
        
        if result['success'] and result['filepath']:
            return send_file(
                result['filepath'],
                mimetype='text/csv',
                as_attachment=True,
                download_name=f"{filename}.csv"
            )
        else:
            return jsonify(result), 400
    else:
        result = exporter.export_to_csv(extraction_data, filename=None)
        if result['success']:
            return jsonify({
                'success': True,
                'content': result['content']
            })
        else:
            return jsonify(result), 400


@export_bp.route('/report', methods=['POST'])
def export_report():
    """
    Generate and export an HTML report.
    
    Expects JSON body with:
        - filepath: Path to the uploaded PDF file.
    
    Returns:
        HTML report file download.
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
    
    # Extract all data
    extraction_data = {}
    
    text_extractor = TextExtractor(filepath)
    extraction_data['text'] = text_extractor.extract_all_text()
    
    table_extractor = TableExtractor(filepath)
    extraction_data['tables'] = table_extractor.extract_all_tables()
    
    metadata_extractor = MetadataExtractor(filepath)
    extraction_data['metadata'] = metadata_extractor.extract_metadata()
    
    # Generate report
    temp_folder = current_app.config['TEMP_FOLDER']
    exporter = DataExporter(temp_folder)
    
    filename = os.path.splitext(os.path.basename(filepath))[0] + '_report'
    result = exporter.generate_report(extraction_data, filename=filename)
    
    if result['success'] and result['filepath']:
        return send_file(
            result['filepath'],
            mimetype='text/html',
            as_attachment=True,
            download_name=f"{filename}.html"
        )
    else:
        return jsonify(result), 400
