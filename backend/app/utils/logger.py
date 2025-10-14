import logging
import sys
from pathlib import Path
from app.config import settings


def setup_logging():
    """Setup logging configuration"""
    
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure logging format dựa trên môi trường
    if settings.DEBUG or settings.ENVIRONMENT == "development":
        # Format chi tiết hơn cho development
        log_format = "%(asctime)s - [%(name)s:%(lineno)d] - %(levelname)s - %(message)s"
        console_level = logging.DEBUG
    else:
        # Format đơn giản hơn cho production
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        console_level = logging.INFO
    
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Create formatter
    formatter = logging.Formatter(log_format, date_format)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(console_level)
    
    # File handler
    file_handler = logging.FileHandler(settings.LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL))
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Reduce noise from some libraries
    if settings.ENVIRONMENT == "production":
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)
        logging.getLogger("chromadb").setLevel(logging.WARNING)
    else:
        # Trong development, cho phép xem nhiều log hơn
        logging.getLogger("httpx").setLevel(logging.INFO)
        logging.getLogger("httpcore").setLevel(logging.INFO)
        logging.getLogger("chromadb").setLevel(logging.INFO)
    
    # Log môi trường hiện tại
    root_logger.info(f"🚀 Application starting in {settings.ENVIRONMENT} mode (DEBUG={settings.DEBUG})")