"""
Pydantic models for data validation and serialization
All data models used across the application
"""
from pydantic import BaseModel, Field, EmailStr, validator, field_validator
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime
from enum import Enum
import uuid


# Enums
class AgentType(str, Enum):
    """Types of agents that can be generated"""
    SUPPORT_BOT = "support_bot"
    OUTREACH_SEQUENCE = "outreach_sequence"
    MICROSITE = "microsite"
    CUSTOM = "custom"


class ChatLogFormat(str, Enum):
    """Supported chat log formats"""
    TXT = "txt"
    CSV = "csv"
    JSON = "json"
    PDF = "pdf"


class AnalysisStatus(str, Enum):
    """Status of chat log analysis"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentStatus(str, Enum):
    """Status of generated agent"""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"


# Base Models
class BaseResponse(BaseModel):
    """Base response model"""
    success: bool = True
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# User & Team Models
class UserBase(BaseModel):
    """Base user model"""
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation model"""
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    """User response model"""
    id: str
    created_at: datetime
    is_active: bool = True
    
    class Config:
        from_attributes = True


class TeamBase(BaseModel):
    """Base team model"""
    name: str = Field(..., min_length=1, max_length=100)


class TeamCreate(TeamBase):
    """Team creation model"""
    pass


class TeamResponse(TeamBase):
    """Team response model"""
    id: str
    owner_id: str
    stripe_customer_id: Optional[str] = None
    usage_quota: int = 1000
    usage_current: int = 0
    plan_tier: str = "free"
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Chat Log Models
class ChatLogBase(BaseModel):
    """Base chat log model"""
    filename: Optional[str] = None
    format: ChatLogFormat
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChatLogCreate(ChatLogBase):
    """Chat log creation model"""
    team_id: str
    content: str = Field(..., min_length=10)


class ChatLogResponse(ChatLogBase):
    """Chat log response model"""
    id: str
    team_id: str
    content_preview: str  # First 500 chars
    file_size: int
    status: AnalysisStatus
    created_at: datetime
    analyzed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Analysis Models
class ChatInsights(BaseModel):
    """Insights extracted from chat logs"""
    sentiment: Literal["positive", "neutral", "negative"]
    intent: str
    topics: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    key_phrases: List[str] = Field(default_factory=list)
    buyer_signals: Dict[str, Any] = Field(default_factory=dict)
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class AnalysisResult(BaseModel):
    """Complete analysis result"""
    chat_log_id: str
    insights: ChatInsights
    recommendations: List[str] = Field(default_factory=list)
    processing_time_seconds: float
    model_used: str
    tokens_used: Optional[int] = None
    cost_usd: Optional[float] = None
    generated_agent: Optional[Dict[str, Any]] = None
    microsite_content: Optional[Dict[str, Any]] = None
    outreach_sequence: Optional[Dict[str, Any]] = None
    status: str = "completed"
    created_at: Optional[datetime] = None


# Agent Models
class AgentTool(BaseModel):
    """Agent tool definition"""
    name: str
    description: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    enabled: bool = True


class AgentConfig(BaseModel):
    """Agent configuration"""
    model: str = "gpt-4o-mini"
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(4000, ge=1, le=32000)
    tools: List[AgentTool] = Field(default_factory=list)
    system_prompt: Optional[str] = None
    custom_instructions: Optional[str] = None


class GeneratedAgentBase(BaseModel):
    """Base generated agent model"""
    name: str = Field(..., min_length=1, max_length=100)
    type: AgentType
    description: Optional[str] = None
    config: AgentConfig


class GeneratedAgentCreate(GeneratedAgentBase):
    """Generated agent creation model"""
    team_id: str
    chat_log_id: Optional[str] = None
    analysis_id: Optional[str] = None


class GeneratedAgentResponse(GeneratedAgentBase):
    """Generated agent response model"""
    id: str
    team_id: str
    status: AgentStatus
    prompt_template: str
    performance_metrics: Dict[str, Any] = Field(default_factory=dict)
    deployment_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Microsite Models
class MicrositeContent(BaseModel):
    """Microsite content structure"""
    hero_title: str
    hero_subtitle: Optional[str] = None
    features: List[str] = Field(default_factory=list)
    benefits: List[str] = Field(default_factory=list)
    cta_text: str = "Book Demo"
    cta_url: Optional[str] = None
    custom_css: Optional[str] = None


class MicrositeResponse(BaseModel):
    """Microsite response model"""
    id: str
    team_id: str
    name: str
    content: MicrositeContent
    url: str
    is_published: bool
    created_at: datetime


# Outreach Models
class EmailSequenceStep(BaseModel):
    """Single email in outreach sequence"""
    step_number: int = Field(..., ge=1, le=10)
    subject: str
    body: str
    delay_days: int = Field(0, ge=0, le=30)
    conditions: Optional[Dict[str, Any]] = None


class OutreachSequenceBase(BaseModel):
    """Base outreach sequence model"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    steps: List[EmailSequenceStep] = Field(..., min_length=1, max_length=10)


class OutreachSequenceCreate(OutreachSequenceBase):
    """Outreach sequence creation model"""
    team_id: str
    chat_log_id: Optional[str] = None


class OutreachSequenceResponse(OutreachSequenceBase):
    """Outreach sequence response model"""
    id: str
    team_id: str
    status: str
    total_emails: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Metrics Models
class AgentMetrics(BaseModel):
    """Agent performance metrics"""
    agent_id: str
    total_queries: int = 0
    resolved_queries: int = 0
    resolution_rate: float = Field(0.0, ge=0.0, le=1.0)
    avg_response_time_ms: float = 0.0
    total_cost_usd: float = 0.0
    user_satisfaction_score: Optional[float] = Field(None, ge=0.0, le=5.0)
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class TeamMetrics(BaseModel):
    """Team-level metrics"""
    team_id: str
    total_agents: int = 0
    active_agents: int = 0
    total_analyses: int = 0
    usage_percentage: float = Field(0.0, ge=0.0, le=100.0)
    monthly_cost_usd: float = 0.0
    savings_estimate_usd: float = 0.0


# API Request/Response Models
class FileUploadResponse(BaseResponse):
    """File upload response"""
    file_id: str
    filename: str
    size: int
    format: str


class AnalysisRequest(BaseModel):
    """Analysis request model"""
    chat_log_id: str
    include_recommendations: bool = True
    priority: Literal["low", "normal", "high"] = "normal"


class AnalysisResponse(BaseResponse):
    """Analysis response"""
    analysis_id: str
    result: AnalysisResult


class AgentDeploymentRequest(BaseModel):
    """Agent deployment request"""
    agent_id: str
    platform: Literal["slack", "intercom", "webhook", "api"] = "api"
    config: Dict[str, Any] = Field(default_factory=dict)


class AgentDeploymentResponse(BaseResponse):
    """Agent deployment response"""
    deployment_id: str
    agent_id: str
    platform: str
    endpoint_url: Optional[str] = None
    status: str


# Error Models
class ErrorDetail(BaseModel):
    """Error detail model"""
    field: Optional[str] = None
    message: str
    code: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    error: str
    details: List[ErrorDetail] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

