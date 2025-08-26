"""
Tests for extraction services.
Note: These tests require actual PDF files for full functionality.
For unit testing, we test the service initialization and error handling.
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock

from backend.app.services.text_extractor import TextExtractor
from backend.app.services.table_extractor import TableExtractor
from backend.app.services.metadata_extractor import MetadataExtractor


class TestTextExtractor:
    """Tests for TextExtractor service."""
    
    def test_initialization(self):
        """Test extractor initialization."""
        extractor = TextExtractor('/path/to/file.pdf')
        assert extractor.filepath == '/path/to/file.pdf'
    
    def test_extract_invalid_page_number(self):
        """Test extraction with invalid page number."""
        with patch('pdfplumber.open') as mock_open:
            # Mock a PDF with 5 pages
            mock_pdf = MagicMock()
            mock_pdf.pages = [MagicMock() for _ in range(5)]
            mock_open.return_value.__enter__.return_value = mock_pdf
            
            extractor = TextExtractor('/path/to/file.pdf')
            
            # Test page number too high
            result = extractor.extract_text_from_page(10)
            assert result['success'] is False
            assert 'Invalid page number' in result.get('error', '')
            
            # Test page number too low
            result = extractor.extract_text_from_page(0)
            assert result['success'] is False
    
    def test_search_text_with_matches(self):
        """Test text search functionality."""
        with patch('pdfplumber.open') as mock_open:
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "This is a test document with test content."
            
            mock_pdf = MagicMock()
            mock_pdf.pages = [mock_page]
            mock_open.return_value.__enter__.return_value = mock_pdf
            
            extractor = TextExtractor('/path/to/file.pdf')
            result = extractor.search_text('test')
            
            assert result['success'] is True
            assert result['total_matches'] == 2
            assert len(result['matches']) == 1


class TestTableExtractor:
    """Tests for TableExtractor service."""
    
    def test_initialization(self):
        """Test extractor initialization."""
        extractor = TableExtractor('/path/to/file.pdf')
        assert extractor.filepath == '/path/to/file.pdf'
    
    def test_is_numeric_detection(self):
        """Test numeric value detection."""
        extractor = TableExtractor('/path/to/file.pdf')
        
        assert extractor._is_numeric('123') is True
        assert extractor._is_numeric('12.34') is True
        assert extractor._is_numeric('$1,234.56') is True
        assert extractor._is_numeric('50%') is True
        assert extractor._is_numeric('hello') is False
        assert extractor._is_numeric('') is False
    
    def test_process_table(self):
        """Test table processing."""
        extractor = TableExtractor('/path/to/file.pdf')
        
        raw_table = [
            ['Name', 'Age', 'City'],
            ['John', '25', 'New York'],
            ['Jane', '30', 'Los Angeles']
        ]
        
        result = extractor._process_table(raw_table, 0, 1)
        
        assert result['index'] == 0
        assert result['page_number'] == 1
        assert result['row_count'] == 3
        assert result['column_count'] == 3


class TestMetadataExtractor:
    """Tests for MetadataExtractor service."""
    
    def test_initialization(self):
        """Test extractor initialization."""
        extractor = MetadataExtractor('/path/to/file.pdf')
        assert extractor.filepath == '/path/to/file.pdf'
    
    def test_format_size(self):
        """Test file size formatting."""
        extractor = MetadataExtractor('/path/to/file.pdf')
        
        assert 'B' in extractor._format_size(500)
        assert 'KB' in extractor._format_size(2048)
        assert 'MB' in extractor._format_size(5 * 1024 * 1024)
    
    def test_parse_pdf_date(self):
        """Test PDF date parsing."""
        extractor = MetadataExtractor('/path/to/file.pdf')
        
        # Valid date
        result = extractor._parse_pdf_date('D:20230815120000')
        assert '2023-08-15' in result
        
        # Invalid date returns original
        result = extractor._parse_pdf_date('invalid')
        assert result == 'invalid'
        
        # None handling
        result = extractor._parse_pdf_date(None)
        assert result is None
    
    def test_clean_value(self):
        """Test value cleaning."""
        extractor = MetadataExtractor('/path/to/file.pdf')
        
        assert extractor._clean_value('  test  ') == 'test'
        assert extractor._clean_value(None) == ''
        assert extractor._clean_value(b'bytes') == 'bytes'
