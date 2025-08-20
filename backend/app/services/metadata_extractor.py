"""
PDF metadata extraction service.
Handles extraction of document metadata and properties from PDF files.
"""
import os
import PyPDF2
import pdfplumber
from datetime import datetime
from typing import Dict, Any, Optional


class MetadataExtractor:
    """Service for extracting metadata from PDF documents."""
    
    def __init__(self, filepath: str):
        """
        Initialize the metadata extractor with a PDF file.
        
        Args:
            filepath: Path to the PDF file.
        """
        self.filepath = filepath
    
    def extract_metadata(self) -> Dict[str, Any]:
        """
        Extract all metadata from the PDF.
        
        Returns:
            Dictionary containing document metadata.
        """
        result = {
            'success': True,
            'file_info': self._get_file_info(),
            'document_info': {},
            'page_info': {}
        }
        
        try:
            # Extract metadata using PyPDF2
            with open(self.filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                
                # Document metadata
                if reader.metadata:
                    result['document_info'] = self._parse_document_info(reader.metadata)
                
                # Page information
                result['page_info'] = {
                    'total_pages': len(reader.pages),
                    'pages': []
                }
                
                # Get page dimensions
                for i, page in enumerate(reader.pages):
                    page_data = self._get_page_info(page, i + 1)
                    result['page_info']['pages'].append(page_data)
            
            # Get additional info using pdfplumber
            with pdfplumber.open(self.filepath) as pdf:
                if pdf.metadata:
                    # Merge any additional metadata
                    for key, value in pdf.metadata.items():
                        if key not in result['document_info']:
                            result['document_info'][key] = self._clean_value(value)
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def _get_file_info(self) -> Dict[str, Any]:
        """
        Get basic file information.
        
        Returns:
            Dictionary containing file information.
        """
        stat = os.stat(self.filepath)
        
        return {
            'filename': os.path.basename(self.filepath),
            'filepath': self.filepath,
            'size_bytes': stat.st_size,
            'size_formatted': self._format_size(stat.st_size),
            'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
            'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'accessed': datetime.fromtimestamp(stat.st_atime).isoformat()
        }
    
    def _parse_document_info(self, metadata) -> Dict[str, Any]:
        """
        Parse document metadata from PDF reader.
        
        Args:
            metadata: Metadata object from PyPDF2.
        
        Returns:
            Parsed metadata dictionary.
        """
        info = {}
        
        # Standard PDF metadata fields
        field_mapping = {
            '/Title': 'title',
            '/Author': 'author',
            '/Subject': 'subject',
            '/Keywords': 'keywords',
            '/Creator': 'creator',
            '/Producer': 'producer',
            '/CreationDate': 'creation_date',
            '/ModDate': 'modification_date'
        }
        
        for pdf_key, clean_key in field_mapping.items():
            value = metadata.get(pdf_key)
            if value:
                # Handle date fields
                if 'date' in clean_key.lower():
                    info[clean_key] = self._parse_pdf_date(value)
                else:
                    info[clean_key] = self._clean_value(value)
        
        # Also check without leading slash (for different PyPDF2 versions)
        for key in metadata.keys():
            clean_key_name = key.lstrip('/').lower().replace(' ', '_')
            if clean_key_name not in info:
                value = metadata.get(key)
                if value:
                    info[clean_key_name] = self._clean_value(value)
        
        return info
    
    def _get_page_info(self, page, page_number: int) -> Dict[str, Any]:
        """
        Get information about a specific page.
        
        Args:
            page: PyPDF2 page object.
            page_number: Page number (1-indexed).
        
        Returns:
            Page information dictionary.
        """
        page_info = {
            'page_number': page_number
        }
        
        try:
            # Get page dimensions
            media_box = page.mediabox
            page_info['width'] = float(media_box.width)
            page_info['height'] = float(media_box.height)
            page_info['width_inches'] = round(float(media_box.width) / 72, 2)
            page_info['height_inches'] = round(float(media_box.height) / 72, 2)
            
            # Determine orientation
            if page_info['width'] > page_info['height']:
                page_info['orientation'] = 'landscape'
            else:
                page_info['orientation'] = 'portrait'
            
            # Get rotation
            page_info['rotation'] = page.get('/Rotate', 0) or 0
            
        except Exception:
            pass
        
        return page_info
    
    def _parse_pdf_date(self, date_string: str) -> Optional[str]:
        """
        Parse PDF date format to ISO format.
        
        PDF dates are in format: D:YYYYMMDDHHmmSSOHH'mm'
        
        Args:
            date_string: PDF date string.
        
        Returns:
            ISO formatted date string or original string if parsing fails.
        """
        if not date_string:
            return None
        
        try:
            # Remove D: prefix if present
            if date_string.startswith('D:'):
                date_string = date_string[2:]
            
            # Try to parse the date
            # Format: YYYYMMDDHHmmSS
            if len(date_string) >= 14:
                dt = datetime.strptime(date_string[:14], '%Y%m%d%H%M%S')
                return dt.isoformat()
            elif len(date_string) >= 8:
                dt = datetime.strptime(date_string[:8], '%Y%m%d')
                return dt.isoformat()
            
            return date_string
        except Exception:
            return date_string
    
    def _clean_value(self, value) -> str:
        """
        Clean metadata value for JSON serialization.
        
        Args:
            value: Value to clean.
        
        Returns:
            Cleaned string value.
        """
        if value is None:
            return ''
        
        # Handle bytes
        if isinstance(value, bytes):
            try:
                return value.decode('utf-8', errors='ignore')
            except Exception:
                return str(value)
        
        return str(value).strip()
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: File size in bytes.
        
        Returns:
            Formatted size string.
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"
    
    def get_security_info(self) -> Dict[str, Any]:
        """
        Get security and encryption information about the PDF.
        
        Returns:
            Dictionary containing security information.
        """
        result = {
            'success': True,
            'is_encrypted': False,
            'permissions': {}
        }
        
        try:
            with open(self.filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                
                result['is_encrypted'] = reader.is_encrypted
                
                # If not encrypted or successfully decrypted, get permissions
                if not reader.is_encrypted:
                    result['permissions'] = {
                        'can_print': True,
                        'can_modify': True,
                        'can_copy': True,
                        'can_annotate': True
                    }
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def get_document_structure(self) -> Dict[str, Any]:
        """
        Get the document structure including bookmarks/outlines.
        
        Returns:
            Dictionary containing document structure information.
        """
        result = {
            'success': True,
            'has_outlines': False,
            'outlines': []
        }
        
        try:
            with open(self.filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                
                if reader.outline:
                    result['has_outlines'] = True
                    result['outlines'] = self._parse_outlines(reader.outline)
                
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
        
        return result
    
    def _parse_outlines(self, outlines, level: int = 0) -> list:
        """
        Parse PDF outlines/bookmarks recursively.
        
        Args:
            outlines: Outline items from PyPDF2.
            level: Current nesting level.
        
        Returns:
            List of outline items.
        """
        items = []
        
        for item in outlines:
            if isinstance(item, list):
                # Nested outlines
                items.extend(self._parse_outlines(item, level + 1))
            else:
                try:
                    items.append({
                        'title': str(item.title) if hasattr(item, 'title') else str(item),
                        'level': level
                    })
                except Exception:
                    pass
        
        return items
