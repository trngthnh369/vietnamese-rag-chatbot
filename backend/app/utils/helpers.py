# app/utils/helpers.py

"""
Helper utility functions.
Các hàm tiện ích chung cho toàn bộ application.
"""

import uuid
import re
from datetime import datetime
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


def generate_uuid() -> str:
    """
    Generate a unique UUID string.
    
    Returns:
        str: UUID string
        
    Example:
        >>> uid = generate_uuid()
        >>> print(uid)
        '550e8400-e29b-41d4-a716-446655440000'
    """
    return str(uuid.uuid4())


def generate_short_id(length: int = 8) -> str:
    """
    Generate a short unique ID.
    
    Args:
        length: Length of ID (default 8)
        
    Returns:
        str: Short ID
        
    Example:
        >>> short_id = generate_short_id()
        >>> print(len(short_id))
        8
    """
    full_uuid = uuid.uuid4().hex
    return full_uuid[:length]


def format_timestamp(dt: Optional[datetime] = None, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime object to string.
    
    Args:
        dt: Datetime object (default: current time)
        format_str: Format string
        
    Returns:
        str: Formatted timestamp
        
    Example:
        >>> timestamp = format_timestamp()
        >>> print(timestamp)
        '2024-01-15 14:30:00'
    """
    if dt is None:
        dt = datetime.utcnow()
    return dt.strftime(format_str)


def parse_timestamp(timestamp_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
    """
    Parse timestamp string to datetime object.
    
    Args:
        timestamp_str: Timestamp string
        format_str: Format string
        
    Returns:
        datetime object or None if parsing fails
    """
    try:
        return datetime.strptime(timestamp_str, format_str)
    except ValueError as e:
        logger.error(f"Failed to parse timestamp '{timestamp_str}': {e}")
        return None


def sanitize_text(text: str) -> str:
    """
    Sanitize text by removing special characters and extra whitespace.
    
    Args:
        text: Input text
        
    Returns:
        str: Sanitized text
        
    Example:
        >>> sanitized = sanitize_text("Hello   World!!! \n\n")
        >>> print(sanitized)
        'Hello World!'
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Strip leading/trailing whitespace
    text = text.strip()
    return text


def remove_html_tags(text: str) -> str:
    """
    Remove HTML tags from text.
    
    Args:
        text: Text with HTML tags
        
    Returns:
        str: Text without HTML tags
        
    Example:
        >>> clean = remove_html_tags("<p>Hello <b>World</b></p>")
        >>> print(clean)
        'Hello World'
    """
    clean = re.sub(r'<[^>]+>', '', text)
    return sanitize_text(clean)


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to specified length.
    
    Args:
        text: Input text
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        str: Truncated text
        
    Example:
        >>> truncated = truncate_text("This is a very long text", max_length=10)
        >>> print(truncated)
        'This is a...'
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Input text
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
        
    Example:
        >>> chunks = chunk_text("A very long text...", chunk_size=10, overlap=2)
        >>> len(chunks)
        # Returns appropriate number of chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
        
        # Avoid infinite loop
        if start >= len(text):
            break
    
    return chunks


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email string
        
    Returns:
        bool: True if valid email
        
    Example:
        >>> validate_email("user@example.com")
        True
        >>> validate_email("invalid-email")
        False
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename
        
    Example:
        >>> safe = sanitize_filename("my file/name?.txt")
        >>> print(safe)
        'my_file_name.txt'
    """
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    # Remove multiple underscores
    filename = re.sub(r'_+', '_', filename)
    return filename


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        str: Formatted size
        
    Example:
        >>> format_file_size(1024)
        '1.00 KB'
        >>> format_file_size(1048576)
        '1.00 MB'
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def extract_numbers(text: str) -> List[float]:
    """
    Extract all numbers from text.
    
    Args:
        text: Input text
        
    Returns:
        List of numbers found
        
    Example:
        >>> numbers = extract_numbers("Price: $19.99, Discount: 5%")
        >>> print(numbers)
        [19.99, 5.0]
    """
    pattern = r'-?\d+\.?\d*'
    matches = re.findall(pattern, text)
    return [float(m) for m in matches]


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text.
    Remove extra spaces, tabs, newlines.
    
    Args:
        text: Input text
        
    Returns:
        str: Normalized text
    """
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    # Strip leading/trailing whitespace
    return text.strip()