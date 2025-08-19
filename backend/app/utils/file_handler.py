"""
File handling utilities.
"""
import os
import uuid
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {'pdf'}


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
    return f"{safe_name}_{unique_id}.{ext}"


def save_uploaded_file(file, upload_folder):
    """
    Save an uploaded file to the specified folder.
    
    Args:
        file: The uploaded file object.
        upload_folder: The folder to save the file in.
    
    Returns:
        Tuple of (success, filepath or error message).
    """
    if not file or file.filename == '':
        return False, "No file selected"
    
    if not allowed_file(file.filename):
        return False, "Invalid file type. Only PDF files are allowed."
    
    filename = generate_unique_filename(file.filename)
    filepath = os.path.join(upload_folder, filename)
    
    try:
        file.save(filepath)
        return True, filepath
    except Exception as e:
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
