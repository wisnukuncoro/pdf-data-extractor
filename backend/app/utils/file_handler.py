"""
File handling utilities.
"""
import os
import uuid
import hashlib
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB default max


def allowed_file(filename):
    """
    Check if the file extension is allowed.
    
    Args:
        filename: Name of the file to check.
    
    Returns:
        True if the file extension is allowed, False otherwise.
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_file_size(file, max_size=MAX_FILE_SIZE):
    """
    Validate that the file doesn't exceed the maximum size.
    
    Args:
        file: The uploaded file object.
        max_size: Maximum file size in bytes.
    
    Returns:
        Tuple of (is_valid, error_message or None).
    """
    # Seek to end to get file size
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)  # Reset to beginning
    
    if size > max_size:
        max_mb = max_size / (1024 * 1024)
        return False, f"File size exceeds maximum allowed size of {max_mb:.0f}MB"
    
    return True, None


def generate_unique_filename(original_filename):
    """
    Generate a unique filename while preserving the original extension.
    
    Args:
        original_filename: The original filename.
    
    Returns:
        A unique filename with the same extension.
    """
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'pdf'
    unique_id = str(uuid.uuid4())[:8]
    safe_name = secure_filename(original_filename.rsplit('.', 1)[0])
    # Handle empty safe_name after sanitization
    if not safe_name:
        safe_name = 'document'
    return f"{safe_name}_{unique_id}.{ext}"


def calculate_file_hash(file):
    """
    Calculate MD5 hash of file for integrity checking.
    
    Args:
        file: The file object.
    
    Returns:
        MD5 hash string.
    """
    hash_md5 = hashlib.md5()
    file.seek(0)
    for chunk in iter(lambda: file.read(4096), b""):
        hash_md5.update(chunk)
    file.seek(0)
    return hash_md5.hexdigest()


def save_uploaded_file(file, upload_folder, max_size=MAX_FILE_SIZE):
    """
    Save an uploaded file to the specified folder.
    
    Args:
        file: The uploaded file object.
        upload_folder: The folder to save the file in.
        max_size: Maximum allowed file size in bytes.
    
    Returns:
        Tuple of (success, filepath or error message).
    """
    if not file or file.filename == '':
        return False, "No file selected"
    
    if not allowed_file(file.filename):
        return False, "Invalid file type. Only PDF files are allowed."
    
    # Validate file size
    is_valid, size_error = validate_file_size(file, max_size)
    if not is_valid:
        return False, size_error
    
    filename = generate_unique_filename(file.filename)
    filepath = os.path.join(upload_folder, filename)
    
    try:
        # Ensure upload folder exists
        os.makedirs(upload_folder, exist_ok=True)
        
        # Save file in chunks for large files
        file.seek(0)
        with open(filepath, 'wb') as f:
            while True:
                chunk = file.read(8192)  # 8KB chunks
                if not chunk:
                    break
                f.write(chunk)
        
        return True, filepath
    except Exception as e:
        # Cleanup if save failed partially
        cleanup_file(filepath)
        return False, str(e)


def cleanup_file(filepath):
    """
    Remove a file from the filesystem.
    
    Args:
        filepath: Path to the file to remove.
    
    Returns:
        True if successful, False otherwise.
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
        return True
    except Exception:
        return False
