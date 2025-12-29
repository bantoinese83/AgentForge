"""
File parsing utilities for chat logs
Supports TXT, CSV, JSON, and PDF formats
"""
import json
import csv
import io
from typing import Dict, List, Any, Optional
from pathlib import Path
import pandas as pd

from app.core.logging_config import get_logger
from app.core.exceptions import FileUploadError
from app.core.models import ChatLogFormat

logger = get_logger(__name__)


def parse_txt(content: str) -> Dict[str, Any]:
    """
    Parse plain text chat log using list comprehension for efficiency.
    
    Args:
        content: Text content
    
    Returns:
        Parsed chat data with messages list
    
    Raises:
        FileUploadError: If parsing fails
    """
    try:
        if not content or not isinstance(content, str):
            raise FileUploadError("Invalid content: must be a non-empty string")
        
        # Filter and strip lines in one comprehension
        lines = [line.strip() for line in content.strip().split('\n') if line.strip()]
        
        if not lines:
            raise FileUploadError("No content found in file")
        
        # Use list comprehension with helper function for clarity
        def parse_line(line: str) -> Dict[str, Any]:
            """Parse a single line into message dict."""
            if ':' in line:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    return {
                        "sender": parts[0].strip() or "unknown",
                        "message": parts[1].strip(),
                        "timestamp": None
                    }
            return {
                "sender": "unknown",
                "message": line,
                "timestamp": None
            }
        
        messages = [parse_line(line) for line in lines]
        
        return {
            "format": "txt",
            "messages": messages,
            "total_messages": len(messages),
            "raw_content": content
        }
    except FileUploadError:
        raise
    except Exception as e:
        logger.error("txt_parse_error", error=str(e), exc_info=True)
        raise FileUploadError(f"Failed to parse TXT file: {str(e)}")


def parse_csv(content: str) -> Dict[str, Any]:
    """
    Parse CSV chat log
    
    Args:
        content: CSV content
    
    Returns:
        Parsed chat data
    """
    try:
        # Try to read CSV
        df = pd.read_csv(io.StringIO(content))
        
        # Common column names
        sender_col = None
        message_col = None
        timestamp_col = None
        
        # Find columns using dictionary mapping for efficiency
        col_mapping = {
            'sender': ['sender', 'user', 'author', 'from'],
            'message': ['message', 'text', 'content', 'body'],
            'timestamp': ['timestamp', 'time', 'date', 'created']
        }
        
        column_finder = {
            'sender': None,
            'message': None,
            'timestamp': None
        }
        
        for col in df.columns:
            col_lower = col.lower()
            for key, keywords in col_mapping.items():
                if column_finder[key] is None and any(kw in col_lower for kw in keywords):
                    column_finder[key] = col
                    break
        
        # Default to first two columns if not found
        sender_col = column_finder['sender'] or (df.columns[0] if len(df.columns) > 0 else None)
        message_col = column_finder['message'] or (df.columns[1] if len(df.columns) > 1 else sender_col)
        timestamp_col = column_finder['timestamp']
        
        # Use vectorized operations instead of iterrows() for better performance
        # iterrows() is slow - use .to_dict('records') or vectorized operations
        if sender_col and message_col:
            # Vectorized approach - much faster than iterrows()
            messages = [
                {
                    "sender": str(sender) if pd.notna(sender) else "unknown",
                    "message": str(msg) if pd.notna(msg) else "",
                    "timestamp": str(ts) if timestamp_col and pd.notna(ts) else None
                }
                for sender, msg, ts in zip(
                    df[sender_col] if sender_col in df.columns else [None] * len(df),
                    df[message_col] if message_col in df.columns else [None] * len(df),
                    df[timestamp_col] if timestamp_col and timestamp_col in df.columns else [None] * len(df)
                )
            ]
        else:
            # Fallback to iterrows only if columns not found
            messages = [
                {
                    "sender": str(row[sender_col]) if sender_col else "unknown",
                    "message": str(row[message_col]) if message_col else "",
                    "timestamp": str(row[timestamp_col]) if timestamp_col and timestamp_col in row else None
                }
                for _, row in df.iterrows()
            ]
        
        return {
            "format": "csv",
            "messages": messages,
            "total_messages": len(messages),
            "columns": list(df.columns),
            "raw_content": content
        }
    except Exception as e:
        logger.error("csv_parse_error", error=str(e))
        raise FileUploadError(f"Failed to parse CSV file: {str(e)}")


def parse_json(content: str) -> Dict[str, Any]:
    """
    Parse JSON chat log
    
    Args:
        content: JSON content
    
    Returns:
        Parsed chat data
    """
    try:
        data = json.loads(content)
        
        # Handle different JSON structures
        if isinstance(data, list):
            messages = data
        elif isinstance(data, dict):
            # Try common keys
            if "messages" in data:
                messages = data["messages"]
            elif "chat" in data:
                messages = data["chat"]
            elif "conversation" in data:
                messages = data["conversation"]
            else:
                # Use dict as single message
                messages = [data]
        else:
            raise ValueError("Unsupported JSON structure")
        
        # Normalize messages using list comprehension for better performance
        # Use dict.get() with fallback chain for efficient lookups
        sender_keys = ("sender", "user", "author", "from")
        message_keys = ("message", "text", "content", "body")
        timestamp_keys = ("timestamp", "time", "date")
        
        def get_nested_value(d: dict, keys: tuple) -> Any:
            """Efficiently get first available value from multiple keys."""
            return next((d.get(k) for k in keys if d.get(k)), None)
        
        normalized = [
            {
                "sender": get_nested_value(msg, sender_keys) or "unknown" if isinstance(msg, dict) else "unknown",
                "message": get_nested_value(msg, message_keys) or "" if isinstance(msg, dict) else msg,
                "timestamp": get_nested_value(msg, timestamp_keys) if isinstance(msg, dict) else None
            }
            for msg in messages
        ]
        
        return {
            "format": "json",
            "messages": normalized,
            "total_messages": len(normalized),
            "raw_content": content
        }
    except json.JSONDecodeError as e:
        logger.error("json_parse_error", error=str(e))
        raise FileUploadError(f"Invalid JSON format: {str(e)}")
    except Exception as e:
        logger.error("json_parse_error", error=str(e))
        raise FileUploadError(f"Failed to parse JSON file: {str(e)}")


def parse_pdf(content: bytes) -> Dict[str, Any]:
    """
    Parse PDF chat log (basic text extraction)
    
    Args:
        content: PDF binary content
    
    Returns:
        Parsed chat data
    """
    try:
        # For MVP, we'll extract text and treat as TXT
        # In production, use PyPDF2 or pdfplumber for better extraction
        import PyPDF2
        
        pdf_file = io.BytesIO(content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        # Use generator and join for memory efficiency with large PDFs
        text_pages = (page.extract_text() for page in pdf_reader.pages)
        text_content = "\n".join(text_pages)
        
        # Parse as text
        return parse_txt(text_content)
    except ImportError:
        logger.warning("pdf_parser_not_available", message="PyPDF2 not installed, treating PDF as text")
        # Fallback: try to decode as text
        try:
            text_content = content.decode('utf-8', errors='ignore')
            return parse_txt(text_content)
        except Exception as e:
            raise FileUploadError(f"Failed to parse PDF file: {str(e)}")
    except Exception as e:
        logger.error("pdf_parse_error", error=str(e))
        raise FileUploadError(f"Failed to parse PDF file: {str(e)}")


def parse_chat_log(content: str | bytes, format: ChatLogFormat, filename: Optional[str] = None) -> Dict[str, Any]:
    """
    Parse chat log based on format
    
    Args:
        content: File content (string or bytes)
        format: File format
        filename: Optional filename for context
    
    Returns:
        Parsed chat data with metadata
    """
    try:
        logger.info("parsing_chat_log", format=format.value, filename=filename)
        
        if format == ChatLogFormat.TXT:
            if isinstance(content, bytes):
                content = content.decode('utf-8', errors='ignore')
            result = parse_txt(content)
        elif format == ChatLogFormat.CSV:
            if isinstance(content, bytes):
                content = content.decode('utf-8', errors='ignore')
            result = parse_csv(content)
        elif format == ChatLogFormat.JSON:
            if isinstance(content, bytes):
                content = content.decode('utf-8', errors='ignore')
            result = parse_json(content)
        elif format == ChatLogFormat.PDF:
            if isinstance(content, str):
                content = content.encode('utf-8')
            result = parse_pdf(content)
        else:
            raise FileUploadError(f"Unsupported format: {format}")
        
        # Add metadata
        result["filename"] = filename
        result["parsed_format"] = format.value
        
        logger.info("chat_log_parsed", 
                   format=format.value,
                   messages_count=result.get("total_messages", 0))
        
        return result
        
    except FileUploadError:
        raise
    except Exception as e:
        logger.error("parse_chat_log_error", error=str(e), format=format.value)
        raise FileUploadError(f"Failed to parse chat log: {str(e)}")


def detect_file_format(filename: str) -> ChatLogFormat:
    """
    Detect file format from filename
    
    Args:
        filename: File name
    
    Returns:
        Detected format
    """
    ext = Path(filename).suffix.lower()
    
    format_map = {
        ".txt": ChatLogFormat.TXT,
        ".csv": ChatLogFormat.CSV,
        ".json": ChatLogFormat.JSON,
        ".pdf": ChatLogFormat.PDF,
    }
    
    return format_map.get(ext, ChatLogFormat.TXT)

