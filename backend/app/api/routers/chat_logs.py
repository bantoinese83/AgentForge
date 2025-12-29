"""
Chat log endpoints.

Handles file uploads and chat log management operations.
"""
from typing import Dict, List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.dependencies import get_current_team, get_current_user
from app.core.config import settings
from app.core.exceptions import FileUploadError, NotFoundError
from app.core.logging_config import get_logger
from app.core.models import BaseResponse, ChatLogResponse
from app.services.chat_log_service import get_chat_log_service
from app.utils.rate_limiter import check_rate_limit

logger = get_logger(__name__)

router = APIRouter(prefix="/chat-logs", tags=["chat-logs"])


@router.post("/upload", response_model=ChatLogResponse)
async def upload_chat_log(
    file: UploadFile = File(...),
    current_user: Dict[str, str] = Depends(get_current_user),
    current_team: Dict[str, str] = Depends(get_current_team),
) -> ChatLogResponse:
    """
    Upload and process a chat log file.
    
    Args:
        file: Uploaded file containing chat log
        current_user: Current authenticated user information
        current_team: Current team information
    
    Returns:
        Chat log response with uploaded file information
    
    Raises:
        HTTPException: If upload fails or file is invalid
    """
    try:
        # Rate limiting
        check_rate_limit(current_user["id"])

        logger.info(
            "chat_log_upload_request",
            filename=file.filename,
            user_id=current_user["id"],
            team_id=current_team["id"],
        )

        # Read file content
        content = await file.read()

        # Validate file
        if len(content) == 0:
            raise FileUploadError("File is empty")

        if len(content) > settings.max_upload_size:
            raise FileUploadError(
                f"File size {len(content)} exceeds maximum "
                f"{settings.max_upload_size} bytes"
            )

        # Upload chat log
        service = get_chat_log_service()
        chat_log = await service.upload_chat_log(
            file_content=content,
            filename=file.filename or "unknown",
            team_id=current_team["id"],
            metadata={"uploaded_by": current_user["id"]},
        )

        logger.info(
            "chat_log_uploaded",
            chat_log_id=chat_log.id,
            filename=file.filename,
        )

        return chat_log

    except FileUploadError as e:
        logger.warning("chat_log_upload_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e)},
        )
    except Exception as e:
        logger.error("chat_log_upload_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Upload failed"},
        )


@router.get("/{chat_log_id}", response_model=ChatLogResponse)
async def get_chat_log(
    chat_log_id: str,
    current_user: Dict[str, str] = Depends(get_current_user),
    current_team: Dict[str, str] = Depends(get_current_team),
) -> ChatLogResponse:
    """
    Retrieve a chat log by ID.
    
    Args:
        chat_log_id: Unique identifier for the chat log
        current_user: Current authenticated user information
        current_team: Current team information
    
    Returns:
        Chat log response with file information
    
    Raises:
        HTTPException: If chat log not found or access denied
    """
    try:
        service = get_chat_log_service()
        chat_log = service.get_chat_log(chat_log_id, current_team["id"])

        if not chat_log:
            raise NotFoundError("Chat log", chat_log_id)

        return chat_log

    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)},
        )
    except Exception as e:
        logger.error("get_chat_log_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get chat log"},
        )


@router.get("/", response_model=List[ChatLogResponse])
async def list_chat_logs(
    limit: int = 50,
    offset: int = 0,
    current_user: Dict[str, str] = Depends(get_current_user),
    current_team: Dict[str, str] = Depends(get_current_team),
) -> List[ChatLogResponse]:
    """
    List all chat logs for the current team.
    
    Args:
        limit: Maximum number of results (capped at 100)
        offset: Offset for pagination
        current_user: Current authenticated user information
        current_team: Current team information
    
    Returns:
        List of chat log responses
    
    Raises:
        HTTPException: If listing fails
    """
    try:
        service = get_chat_log_service()
        chat_logs = service.list_chat_logs(
            team_id=current_team["id"],
            limit=min(limit, 100),  # Cap at 100
            offset=max(offset, 0),
        )

        return chat_logs

    except Exception as e:
        logger.error("list_chat_logs_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to list chat logs"},
        )


@router.delete("/{chat_log_id}", response_model=BaseResponse)
async def delete_chat_log(
    chat_log_id: str,
    current_user: Dict[str, str] = Depends(get_current_user),
    current_team: Dict[str, str] = Depends(get_current_team),
) -> BaseResponse:
    """
    Delete a chat log by ID.
    
    Args:
        chat_log_id: Unique identifier for the chat log
        current_user: Current authenticated user information
        current_team: Current team information
    
    Returns:
        Success response indicating deletion status
    
    Raises:
        HTTPException: If chat log not found or deletion fails
    """
    try:
        service = get_chat_log_service()
        deleted = service.delete_chat_log(chat_log_id, current_team["id"])

        if not deleted:
            raise NotFoundError("Chat log", chat_log_id)

        return BaseResponse(
            success=True,
            message="Chat log deleted successfully",
        )

    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)},
        )
    except Exception as e:
        logger.error("delete_chat_log_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to delete chat log"},
        )

