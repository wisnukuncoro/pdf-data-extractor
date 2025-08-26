"""
Tests for file handling utilities.
"""
import os
import pytest
import tempfile
from io import BytesIO
from backend.app.utils.file_handler import (
    allowed_file,
    generate_unique_filename,
    validate_file_size,
    save_uploaded_file,
    cleanup_file
)


class TestAllowedFile:
    """Tests for allowed_file function."""
    
    def test_pdf_file_allowed(self):
        """Test that PDF files are allowed."""
        assert allowed_file('document.pdf') is True
        assert allowed_file('Document.PDF') is True
        assert allowed_file('my.document.pdf') is True
    
    def test_non_pdf_file_not_allowed(self):
        """Test that non-PDF files are not allowed."""
        assert allowed_file('document.doc') is False
        assert allowed_file('image.png') is False
        assert allowed_file('data.xlsx') is False
    
    def test_file_without_extension(self):
        """Test that files without extension are not allowed."""
        assert allowed_file('document') is False
        assert allowed_file('noextension') is False


class TestGenerateUniqueFilename:
    """Tests for generate_unique_filename function."""
    
    def test_unique_filename_generated(self):
        """Test that unique filename is generated."""
        filename1 = generate_unique_filename('document.pdf')
        filename2 = generate_unique_filename('document.pdf')
        
        # Should be different due to unique ID
        assert filename1 != filename2
        
        # Should end with .pdf
        assert filename1.endswith('.pdf')
        assert filename2.endswith('.pdf')
    
    def test_preserves_extension(self):
        """Test that file extension is preserved."""
        filename = generate_unique_filename('test.PDF')
        assert filename.endswith('.pdf')
    
    def test_handles_empty_name(self):
        """Test handling of empty or sanitized name."""
        # Characters that get sanitized away
        filename = generate_unique_filename('....pdf')
        assert filename.endswith('.pdf')
        assert 'document' in filename


class TestValidateFileSize:
    """Tests for validate_file_size function."""
    
    def test_valid_file_size(self):
        """Test that valid file sizes pass validation."""
        # Create a small test file
        content = b'Test content' * 100
        file = BytesIO(content)
        
        is_valid, error = validate_file_size(file, max_size=10000)
        assert is_valid is True
        assert error is None
    
    def test_file_too_large(self):
        """Test that large files fail validation."""
        content = b'x' * 1000
        file = BytesIO(content)
        
        is_valid, error = validate_file_size(file, max_size=100)
        assert is_valid is False
        assert 'exceeds' in error.lower()


class TestCleanupFile:
    """Tests for cleanup_file function."""
    
    def test_cleanup_existing_file(self):
        """Test cleanup of existing file."""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False) as f:
            filepath = f.name
            f.write(b'test')
        
        assert os.path.exists(filepath)
        result = cleanup_file(filepath)
        assert result is True
        assert not os.path.exists(filepath)
    
    def test_cleanup_nonexistent_file(self):
        """Test cleanup of non-existent file."""
        result = cleanup_file('/nonexistent/path/file.pdf')
        assert result is True  # Should return True (nothing to delete)
