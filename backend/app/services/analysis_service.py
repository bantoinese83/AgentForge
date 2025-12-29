"""
Analysis service for processing chat logs
Handles chat log analysis using multi-agent workflow
"""
import uuid
from typing import Dict, Any, Optional
from datetime import datetime

from app.core.logging_config import get_logger
from app.core.config import settings
from app.core.exceptions import AnalysisError, QuotaExceededError
from app.core.models import AnalysisResult, ChatInsights, AnalysisStatus
from app.core.cache import get_analysis_cache, cached
from app.core.profiling import profile_context, get_performance_monitor
from app.agents.graph import get_agent_graph
from app.db.session import get_supabase_client
from app.utils.file_parser import parse_chat_log, detect_file_format

logger = get_logger(__name__)


class AnalysisService:
    """
    Service for chat log analysis.
    
    Optimized with caching and performance monitoring.
    """
    
    def __init__(self):
        self.supabase = get_supabase_client()
        self.agent_graph = get_agent_graph()
        self.cache = get_analysis_cache()
        self.monitor = get_performance_monitor()
    
    async def analyze_chat_log(
        self,
        chat_log_id: str,
        team_id: str,
        analysis_type: str = "support_bot",
        include_recommendations: bool = True
    ) -> AnalysisResult:
        """
        Analyze chat log using multi-agent workflow
        
        Args:
            chat_log_id: Chat log ID
            team_id: Team ID
            analysis_type: Type of analysis ("support_bot", "microsite", "outreach", "all")
            include_recommendations: Include recommendations in result
        
        Returns:
            Analysis result
        """
        try:
            logger.info("analysis_started",
                       chat_log_id=chat_log_id,
                       team_id=team_id,
                       analysis_type=analysis_type)
            
            start_time = datetime.utcnow()
            
            # Check cache first for performance
            cache_key = f"analysis:{chat_log_id}:{analysis_type}"
            cached_result = self.cache.get(cache_key)
            if cached_result:
                logger.info("analysis_cache_hit", chat_log_id=chat_log_id)
                return cached_result
            
            # Fetch chat log from database
            chat_log_data = self._get_chat_log(chat_log_id, team_id)
            if not chat_log_data:
                raise AnalysisError(f"Chat log not found: {chat_log_id}")
            
            # Update status to processing
            self._update_chat_log_status(chat_log_id, AnalysisStatus.PROCESSING)
            
            # Run multi-agent workflow with profiling
            initial_state = {
                "messages": [],
                "chat_log": chat_log_data.get("content", ""),
                "parsed_chat": chat_log_data.get("parsed_data", {}),
                "insights": None,
                "generated_agent": None,
                "microsite_content": None,
                "outreach_sequence": None,
                "team_id": team_id,
                "analysis_type": analysis_type,
                "error": None,
                "processing_metrics": {}
            }
            
            # Profile the agent graph execution
            with profile_context("agent_graph_execution"):
                result = self.agent_graph.invoke(initial_state)
            
            # Check for errors
            if result.get("error"):
                raise AnalysisError(result["error"])
            
            # Extract insights
            insights_data = result.get("insights", {})
            if not insights_data:
                raise AnalysisError("No insights generated")
            
            # Build ChatInsights
            insights = ChatInsights(
                sentiment=insights_data.get("sentiment", "neutral"),
                intent=insights_data.get("intent", "information_seeking"),
                topics=insights_data.get("topics", []),
                pain_points=insights_data.get("pain_points", []),
                key_phrases=insights_data.get("key_phrases", []),
                buyer_signals=insights_data.get("buyer_signals", {}),
                confidence_score=insights_data.get("confidence_score", 0.5)
            )
            
            # Generate recommendations
            recommendations = []
            if include_recommendations:
                recommendations = self._generate_recommendations(insights, result)
            
            # Calculate processing time
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds()
            
            # Build analysis result
            analysis_result = AnalysisResult(
                chat_log_id=chat_log_id,
                insights=insights,
                recommendations=recommendations,
                processing_time_seconds=processing_time,
                model_used=result.get("processing_metrics", {}).get("model", settings.default_model),
                tokens_used=self._estimate_tokens(chat_log_data.get("content", "")),
                cost_usd=self._calculate_cost(chat_log_data.get("content", ""), settings.default_model),
                generated_agent=result.get("generated_agent"),
                microsite_content=result.get("microsite_content"),
                outreach_sequence=result.get("outreach_sequence"),
                status="completed",
                created_at=datetime.utcnow()
            )
            
            # Save analysis result
            self._save_analysis_result(chat_log_id, analysis_result, result)
            
            # Update chat log status
            self._update_chat_log_status(chat_log_id, AnalysisStatus.COMPLETED)
            
            # Cache result for future requests
            self.cache.set(cache_key, analysis_result)
            
            # Record performance metrics
            self.monitor.record("analysis", processing_time)
            
            logger.info(
                "analysis_completed",
                chat_log_id=chat_log_id,
                processing_time=processing_time,
            )
            
            return analysis_result
            
        except AnalysisError:
            raise
        except Exception as e:
            logger.error("analysis_error",
                        chat_log_id=chat_log_id,
                        error=str(e),
                        exc_info=True)
            
            # Update status to failed
            self._update_chat_log_status(chat_log_id, AnalysisStatus.FAILED)
            
            raise AnalysisError(f"Analysis failed: {str(e)}")
    
    def _get_chat_log(self, chat_log_id: str, team_id: str) -> Optional[Dict[str, Any]]:
        """
        Get chat log from database using efficient boolean check.
        
        Args:
            chat_log_id: Chat log identifier
            team_id: Team identifier
        
        Returns:
            Chat log data or None if not found
        """
        try:
            response = (
                self.supabase.table("chat_logs")
                .select("*")
                .eq("id", chat_log_id)
                .eq("team_id", team_id)
                .execute()
            )
            
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error("get_chat_log_error", error=str(e))
            return None
    
    def _update_chat_log_status(self, chat_log_id: str, status: AnalysisStatus):
        """Update chat log status"""
        try:
            self.supabase.table("chat_logs").update({
                "status": status.value,
                "analyzed_at": datetime.utcnow().isoformat() if status == AnalysisStatus.COMPLETED else None
            }).eq("id", chat_log_id).execute()
        except Exception as e:
            logger.error("update_chat_log_status_error", error=str(e))
    
    def _generate_recommendations(
        self,
        insights: ChatInsights,
        result: Dict[str, Any]
    ) -> list[str]:
        """
        Generate recommendations based on insights using list comprehension.
        
        Args:
            insights: Chat analysis insights
            result: Workflow result data
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Use dictionary for recommendation mapping
        recommendation_rules = {
            "negative_sentiment": (
                insights.sentiment == "negative",
                "Consider proactive outreach to address concerns"
            ),
            "qualified_lead": (
                insights.intent == "qualified_lead",
                "High priority: This appears to be a qualified lead"
            ),
            "pain_points": (
                bool(insights.pain_points),
                f"Address pain points: {', '.join(insights.pain_points[:3])}"
            ),
            "budget_confirmed": (
                insights.buyer_signals.get("budget") == "yes",
                "Budget confirmed - prioritize this lead"
            )
        }
        
        # Use list comprehension with conditional filtering
        recommendations = [
            msg for condition, msg in recommendation_rules.values() if condition
        ]
        
        return recommendations
    
    def _estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text
        
        Args:
            text: Input text
        
        Returns:
            Estimated token count
        """
        # Rough estimation: ~4 characters per token
        # This is a simple approximation; actual tokenization varies by model
        return len(text) // 4
    
    def _calculate_cost(self, text: str, model: str) -> float:
        """
        Calculate estimated cost for analysis
        
        Args:
            text: Input text
            model: Model used
        
        Returns:
            Estimated cost in USD
        """
        # Token estimation
        tokens = self._estimate_tokens(text)
        
        # Model pricing (as of 2024, approximate)
        pricing = {
            "gpt-4o-mini": {"input": 0.15 / 1_000_000, "output": 0.60 / 1_000_000},
            "gpt-4o": {"input": 2.50 / 1_000_000, "output": 10.00 / 1_000_000},
            "claude-3-haiku-20240307": {"input": 0.25 / 1_000_000, "output": 1.25 / 1_000_000},
            "claude-3-sonnet-20240229": {"input": 3.00 / 1_000_000, "output": 15.00 / 1_000_000},
        }
        
        model_pricing = pricing.get(model, pricing["gpt-4o-mini"])
        
        # Estimate: 70% input, 30% output
        input_tokens = int(tokens * 0.7)
        output_tokens = int(tokens * 0.3)
        
        cost = (input_tokens * model_pricing["input"]) + (output_tokens * model_pricing["output"])
        
        return round(cost, 6)
    
    def _save_analysis_result(
        self,
        chat_log_id: str,
        analysis_result: AnalysisResult,
        workflow_result: Dict[str, Any]
    ):
        """Save analysis result to database"""
        try:
            analysis_data = {
                "id": str(uuid.uuid4()),
                "chat_log_id": chat_log_id,
                "insights": analysis_result.insights.model_dump(),
                "recommendations": analysis_result.recommendations,
                "processing_time_seconds": analysis_result.processing_time_seconds,
                "model_used": analysis_result.model_used,
                "tokens_used": analysis_result.tokens_used,
                "cost_usd": analysis_result.cost_usd,
                "generated_agent": workflow_result.get("generated_agent"),
                "microsite_content": workflow_result.get("microsite_content"),
                "outreach_sequence": workflow_result.get("outreach_sequence"),
                "created_at": datetime.utcnow().isoformat()
            }
            
            self.supabase.table("analyses").insert(analysis_data).execute()
        except Exception as e:
            logger.error("save_analysis_result_error", error=str(e))


# Global service instance
_analysis_service: Optional[AnalysisService] = None


def get_analysis_service() -> AnalysisService:
    """Get or create analysis service instance"""
    global _analysis_service
    
    if _analysis_service is None:
        _analysis_service = AnalysisService()
    
    return _analysis_service

