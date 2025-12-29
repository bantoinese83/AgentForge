"""
Chat log service for managing chat log uploads and storage
"""
import uuid
import os
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path

from app.core.logging_config import get_logger
from app.core.config import settings
from app.core.exceptions import FileUploadError, NotFoundError, DatabaseError
from app.core.models import ChatLogCreate, ChatLogResponse, AnalysisStatus, ChatLogFormat
from app.core.cache import get_chat_log_cache
from app.core.profiling import profile_context
from app.db.session import get_supabase_client
from app.utils.file_parser import parse_chat_log, detect_file_format
from app.utils.validators import validate_file_size, validate_file_type, validate_chat_content

logger = get_logger(__name__)


class ChatLogService:
    """
    Service for chat log management.
    
    Optimized with caching and memory-efficient file handling.
    """
    
    def __init__(self):
        self.supabase = get_supabase_client()
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.cache = get_chat_log_cache()
    
    async def upload_chat_log(
        self,
        file_content: bytes,
        filename: str,
        team_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ChatLogResponse:
        """
        Upload and parse chat log
        
        Args:
            file_content: File content bytes
            filename: Original filename
            team_id: Team ID
            metadata: Optional metadata
        
        Returns:
            Chat log response
        """
        try:
            logger.info("chat_log_upload_started", filename=filename, team_id=team_id)
            
            # Validate file size
            file_size = len(file_content)
            if not validate_file_size(file_size, settings.max_upload_size):
                raise FileUploadError(
                    f"File size {file_size} exceeds maximum {settings.max_upload_size} bytes"
                )
            
            # Validate file type
            if not validate_file_type(filename, settings.allowed_file_types):
                raise FileUploadError(
                    f"File type not allowed. Allowed types: {settings.allowed_file_types}"
                )
            
            # Detect format
            file_format = detect_file_format(filename)
            
            # Parse chat log with profiling
            try:
                with profile_context("file_parsing"):
                    parsed_data = parse_chat_log(
                        content=file_content,
                        format=file_format,
                        filename=filename
                    )
            except Exception as e:
                raise FileUploadError(f"Failed to parse file: {str(e)}")
            
            # Clear file_content from memory after parsing (memory management)
            del file_content
            
            # Validate content
            raw_content = parsed_data.get("raw_content", "")
            if not validate_chat_content(raw_content):
                raise FileUploadError("Chat content is too short or invalid")
            
            # Save file to disk (optional, for backup)
            file_id = str(uuid.uuid4())
            file_path = self.upload_dir / f"{file_id}_{filename}"
            try:
                with open(file_path, "wb") as f:
                    f.write(file_content)
            except Exception as e:
                logger.warning("file_save_failed", error=str(e))
                # Continue without saving to disk
            
            # Create chat log record
            chat_log_data = {
                "id": file_id,
                "team_id": team_id,
                "filename": filename,
                "content": raw_content,
                "content_preview": raw_content[:500],
                "file_size": file_size,
                "format": file_format.value,
                "status": AnalysisStatus.PENDING.value,
                "parsed_data": parsed_data,
                "metadata": metadata or {},
                "file_path": str(file_path) if file_path.exists() else None,
                "created_at": datetime.utcnow().isoformat(),
                "analyzed_at": None
            }
            
            # Save to database
            try:
                response = self.supabase.table("chat_logs").insert(chat_log_data).execute()
                
                if not response.data:
                    raise DatabaseError("Failed to save chat log to database")
                
                saved_data = response.data[0]
                
                logger.info("chat_log_uploaded",
                           chat_log_id=file_id,
                           filename=filename,
                           size=file_size)
                
                return ChatLogResponse(
                    id=saved_data["id"],
                    team_id=saved_data["team_id"],
                    filename=saved_data["filename"],
                    format=ChatLogFormat(saved_data["format"]),
                    content_preview=saved_data["content_preview"],
                    file_size=saved_data["file_size"],
                    status=AnalysisStatus(saved_data["status"]),
                    metadata=saved_data.get("metadata", {}),
                    created_at=datetime.fromisoformat(saved_data["created_at"].replace("Z", "+00:00")),
                    analyzed_at=datetime.fromisoformat(saved_data["analyzed_at"].replace("Z", "+00:00")) if saved_data.get("analyzed_at") else None
                )
                
            except Exception as e:
                logger.error("database_save_error", error=str(e))
                # Cleanup file if database save failed
                if file_path.exists():
                    try:
                        file_path.unlink()
                    except:
                        pass
                raise DatabaseError(f"Failed to save chat log: {str(e)}")
                
        except FileUploadError:
            raise
        except Exception as e:
            logger.error("chat_log_upload_error", error=str(e), exc_info=True)
            raise FileUploadError(f"Upload failed: {str(e)}")
    
    def get_chat_log(self, chat_log_id: str, team_id: str) -> Optional[ChatLogResponse]:
        """
        Get chat log by ID with caching for performance.
        
        Args:
            chat_log_id: Chat log ID
            team_id: Team ID
        
        Returns:
            Chat log response or None
        """
        try:
            # Check cache first
            cache_key = f"chat_log:{chat_log_id}:{team_id}"
            cached_result = self.cache.get(cache_key)
            if cached_result:
                logger.debug("chat_log_cache_hit", chat_log_id=chat_log_id)
                return cached_result
            
            # Fetch from database
            response = (
                self.supabase.table("chat_logs")
                .select("*")
                .eq("id", chat_log_id)
                .eq("team_id", team_id)
                .execute()
            )

            if not response.data or len(response.data) == 0:
                return None

            data = response.data[0]
            
            chat_log = ChatLogResponse(
                id=data["id"],
                team_id=data["team_id"],
                filename=data.get("filename"),
                format=ChatLogFormat(data["format"]),
                content_preview=data.get("content_preview", ""),
                file_size=data.get("file_size", 0),
                status=AnalysisStatus(data["status"]),
                metadata=data.get("metadata", {}),
                created_at=datetime.fromisoformat(data["created_at"].replace("Z", "+00:00")),
                analyzed_at=datetime.fromisoformat(data["analyzed_at"].replace("Z", "+00:00")) if data.get("analyzed_at") else None
            )
            
            # Cache result
            self.cache.set(cache_key, chat_log)
            
            return chat_log
        except Exception as e:
            logger.error("get_chat_log_error", error=str(e))
            return None
    
    def list_chat_logs(self, team_id: str, limit: int = 50, offset: int = 0) -> list[ChatLogResponse]:
        """
        List chat logs for team
        
        Args:
            team_id: Team ID
            limit: Maximum number of results
            offset: Offset for pagination
        
        Returns:
            List of chat log responses
        """
        try:
            response = self.supabase.table("chat_logs").select("*").eq("team_id", team_id).order("created_at", desc=True).limit(limit).offset(offset).execute()
            
            results = []
            for data in response.data or []:
                results.append(ChatLogResponse(
                    id=data["id"],
                    team_id=data["team_id"],
                    filename=data.get("filename"),
                    format=ChatLogFormat(data["format"]),
                    content_preview=data.get("content_preview", ""),
                    file_size=data.get("file_size", 0),
                    status=AnalysisStatus(data["status"]),
                    metadata=data.get("metadata", {}),
                    created_at=datetime.fromisoformat(data["created_at"].replace("Z", "+00:00")),
                    analyzed_at=datetime.fromisoformat(data["analyzed_at"].replace("Z", "+00:00")) if data.get("analyzed_at") else None
                ))
            
            return results
        except Exception as e:
            logger.error("list_chat_logs_error", error=str(e))
            return []
    
    def delete_chat_log(self, chat_log_id: str, team_id: str) -> bool:
        """
        Delete chat log
        
        Args:
            chat_log_id: Chat log ID
            team_id: Team ID
        
        Returns:
            True if deleted
        """
        try:
            # Get file path before deletion
            chat_log = self.get_chat_log(chat_log_id, team_id)
            if not chat_log:
                return False
            
            # Delete from database
            response = self.supabase.table("chat_logs").delete().eq("id", chat_log_id).eq("team_id", team_id).execute()
            
            # Delete file if exists
            if chat_log.metadata.get("file_path"):
                file_path = Path(chat_log.metadata["file_path"])
                if file_path.exists():
                    try:
                        file_path.unlink()
                    except Exception as e:
                        logger.warning("file_delete_failed", error=str(e))
            
            logger.info("chat_log_deleted", chat_log_id=chat_log_id)
            return True
            
        except Exception as e:
            logger.error("delete_chat_log_error", error=str(e))
            return False


# Global service instance
_chat_log_service: Optional[ChatLogService] = None


def get_chat_log_service() -> ChatLogService:
    """Get or create chat log service instance"""
    global _chat_log_service
    
    if _chat_log_service is None:
        _chat_log_service = ChatLogService()
    
    return _chat_log_service

