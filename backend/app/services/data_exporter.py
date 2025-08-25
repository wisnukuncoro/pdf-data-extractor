"""
Data export service.
Handles exporting extracted data to various formats.
"""
import os
import json
import csv
import io
from typing import Dict, Any, List, Optional
from datetime import datetime


class DataExporter:
    """Service for exporting extracted data to various formats."""
    
    def __init__(self, output_folder: str):
        """
        Initialize the data exporter.
        
        Args:
            output_folder: Folder to save exported files.
        """
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
    
    def export_to_json(
        self,
        data: Dict[str, Any],
        filename: Optional[str] = None,
        pretty: bool = True
    ) -> Dict[str, Any]:
        """
        Export data to JSON format.
        
        Args:
            data: Data to export.
            filename: Output filename (without extension).
            pretty: Whether to format JSON with indentation.
        
        Returns:
            Dictionary with export result.
        """
        result = {
            'success': True,
            'format': 'json',
            'filepath': None,
            'content': None
        }
        
        try:
            if filename:
                filepath = os.path.join(self.output_folder, f"{filename}.json")
                indent = 2 if pretty else None
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=indent, ensure_ascii=False, default=str)
                
                result['filepath'] = filepath
            else:
                # Return as string content
                indent = 2 if pretty else None
                result['content'] = json.dumps(data, indent=indent, ensure_ascii=False, default=str)
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def export_to_csv(
        self,
        data: Dict[str, Any],
        filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Export data to CSV format.
        Handles text, tables, and metadata differently.
        
        Args:
            data: Data to export.
            filename: Output filename (without extension).
        
        Returns:
            Dictionary with export result.
        """
        result = {
            'success': True,
            'format': 'csv',
            'filepath': None,
            'content': None
        }
        
        try:
            output = io.StringIO()
            
            # Export text data
            if 'text' in data and data['text'].get('success'):
                output.write("=== TEXT CONTENT ===\n")
                text_data = data['text']
                
                if text_data.get('pages'):
                    writer = csv.writer(output)
                    writer.writerow(['Page', 'Word Count', 'Character Count', 'Text'])
                    for page in text_data['pages']:
                        writer.writerow([
                            page.get('page_number', ''),
                            page.get('word_count', ''),
                            page.get('character_count', ''),
                            page.get('text', '')[:500]  # Truncate for CSV
                        ])
                output.write("\n")
            
            # Export tables
            if 'tables' in data and data['tables'].get('success'):
                tables_data = data['tables']
                
                for i, table in enumerate(tables_data.get('tables', [])):
                    output.write(f"=== TABLE {i + 1} (Page {table.get('page_number', 'N/A')}) ===\n")
                    writer = csv.writer(output)
                    
                    raw_data = table.get('raw_data', [])
                    for row in raw_data:
                        writer.writerow(row)
                    output.write("\n")
            
            # Export metadata
            if 'metadata' in data and data['metadata'].get('success'):
                output.write("=== METADATA ===\n")
                meta = data['metadata']
                writer = csv.writer(output)
                writer.writerow(['Category', 'Property', 'Value'])
                
                # File info
                for key, value in meta.get('file_info', {}).items():
                    writer.writerow(['File Info', key, value])
                
                # Document info
                for key, value in meta.get('document_info', {}).items():
                    writer.writerow(['Document Info', key, value])
            
            csv_content = output.getvalue()
            
            if filename:
                filepath = os.path.join(self.output_folder, f"{filename}.csv")
                with open(filepath, 'w', encoding='utf-8', newline='') as f:
                    f.write(csv_content)
                result['filepath'] = filepath
            else:
                result['content'] = csv_content
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def export_tables_to_csv(
        self,
        tables_data: Dict[str, Any],
        filename: Optional[str] = None,
        separate_files: bool = False
    ) -> Dict[str, Any]:
        """
        Export only table data to CSV format.
        
        Args:
            tables_data: Tables extraction result.
            filename: Base filename for output.
            separate_files: Whether to create separate files for each table.
        
        Returns:
            Dictionary with export result.
        """
        result = {
            'success': True,
            'format': 'csv',
            'files': []
        }
        
        try:
            if not tables_data.get('success') or not tables_data.get('tables'):
                result['success'] = False
                result['error'] = 'No table data to export'
                return result
            
            tables = tables_data['tables']
            
            if separate_files:
                # Export each table to a separate file
                for i, table in enumerate(tables):
                    table_filename = f"{filename or 'table'}_{i + 1}"
                    filepath = os.path.join(self.output_folder, f"{table_filename}.csv")
                    
                    with open(filepath, 'w', encoding='utf-8', newline='') as f:
                        writer = csv.writer(f)
                        for row in table.get('raw_data', []):
                            writer.writerow(row)
                    
                    result['files'].append(filepath)
            else:
                # Export all tables to a single file
                filepath = os.path.join(self.output_folder, f"{filename or 'tables'}.csv")
                
                with open(filepath, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    
                    for i, table in enumerate(tables):
                        writer.writerow([f"Table {i + 1} - Page {table.get('page_number', 'N/A')}"])
                        for row in table.get('raw_data', []):
                            writer.writerow(row)
                        writer.writerow([])  # Empty row between tables
                
                result['files'].append(filepath)
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def export_text_to_file(
        self,
        text_data: Dict[str, Any],
        filename: Optional[str] = None,
        format_type: str = 'txt'
    ) -> Dict[str, Any]:
        """
        Export text data to a text file.
        
        Args:
            text_data: Text extraction result.
            filename: Output filename.
            format_type: Output format ('txt' or 'md').
        
        Returns:
            Dictionary with export result.
        """
        result = {
            'success': True,
            'format': format_type,
            'filepath': None
        }
        
        try:
            if not text_data.get('success'):
                result['success'] = False
                result['error'] = 'No text data to export'
                return result
            
            content = text_data.get('full_text', '')
            
            if format_type == 'md':
                # Add markdown formatting
                content = f"# Extracted Text\n\n{content}"
            
            filepath = os.path.join(
                self.output_folder,
                f"{filename or 'extracted_text'}.{format_type}"
            )
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            result['filepath'] = filepath
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def generate_report(
        self,
        extraction_data: Dict[str, Any],
        filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive extraction report.
        
        Args:
            extraction_data: All extraction results.
            filename: Output filename.
        
        Returns:
            Dictionary with export result.
        """
        result = {
            'success': True,
            'format': 'html',
            'filepath': None
        }
        
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>PDF Extraction Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; }}
        h2 {{ color: #666; border-bottom: 1px solid #ccc; padding-bottom: 10px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f4f4f4; }}
        .metadata {{ background: #f9f9f9; padding: 15px; border-radius: 5px; }}
        .text-content {{ background: #f5f5f5; padding: 15px; border-radius: 5px; 
                        white-space: pre-wrap; max-height: 500px; overflow-y: auto; }}
        .footer {{ margin-top: 40px; color: #999; font-size: 12px; }}
    </style>
</head>
<body>
    <h1>PDF Data Extraction Report</h1>
    <p>Generated: {timestamp}</p>
"""
            
            # Add metadata section
            if 'metadata' in extraction_data and extraction_data['metadata'].get('success'):
                meta = extraction_data['metadata']
                html += "<h2>Document Information</h2><div class='metadata'>"
                
                if meta.get('file_info'):
                    html += "<h3>File Information</h3><table>"
                    for key, value in meta['file_info'].items():
                        html += f"<tr><td><strong>{key}</strong></td><td>{value}</td></tr>"
                    html += "</table>"
                
                if meta.get('document_info'):
                    html += "<h3>Document Properties</h3><table>"
                    for key, value in meta['document_info'].items():
                        html += f"<tr><td><strong>{key}</strong></td><td>{value}</td></tr>"
                    html += "</table>"
                
                html += "</div>"
            
            # Add text section
            if 'text' in extraction_data and extraction_data['text'].get('success'):
                text = extraction_data['text']
                html += f"""<h2>Text Content</h2>
                <p>Total Pages: {text.get('total_pages', 'N/A')} | 
                   Word Count: {text.get('word_count', 'N/A')} | 
                   Character Count: {text.get('character_count', 'N/A')}</p>
                <div class='text-content'>{text.get('full_text', 'No text extracted')[:5000]}</div>"""
            
            # Add tables section
            if 'tables' in extraction_data and extraction_data['tables'].get('success'):
                tables = extraction_data['tables']
                html += f"<h2>Tables</h2><p>Found {tables.get('total_tables', 0)} table(s)</p>"
                
                for i, table in enumerate(tables.get('tables', [])[:5]):  # Limit to first 5
                    html += f"<h3>Table {i + 1} (Page {table.get('page_number', 'N/A')})</h3><table>"
                    for row in table.get('raw_data', [])[:20]:  # Limit rows
                        html += "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
                    html += "</table>"
            
            html += """
    <div class='footer'>
        <p>Generated by PDF Data Extractor</p>
    </div>
</body>
</html>"""
            
            filepath = os.path.join(
                self.output_folder,
                f"{filename or 'extraction_report'}.html"
            )
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)
            
            result['filepath'] = filepath
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
