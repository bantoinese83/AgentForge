"""
LangGraph multi-agent workflow
Implements analyzer → generator → validator → deployer pipeline
"""
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
import operator
import time

from app.core.config import settings
from app.core.logging_config import get_logger
from app.agents.tools import (
    extract_sentiment_and_intent,
    generate_support_prompt,
    create_microsite_content,
    generate_outreach_sequence
)

logger = get_logger(__name__)


class AgentState(TypedDict):
    """State for LangGraph workflow"""
    messages: Annotated[List[BaseMessage], operator.add]
    chat_log: str
    parsed_chat: Optional[Dict[str, Any]]
    insights: Optional[Dict[str, Any]]
    generated_agent: Optional[Dict[str, Any]]
    microsite_content: Optional[Dict[str, Any]]
    outreach_sequence: Optional[List[Dict[str, Any]]]
    team_id: str
    analysis_type: str  # "support_bot", "microsite", "outreach", "all"
    error: Optional[str]
    processing_metrics: Dict[str, Any]


def get_llm(model_name: Optional[str] = None, temperature: Optional[float] = None):
    """
    Get LLM instance with fallback
    
    Args:
        model_name: Model name (defaults to config)
        temperature: Temperature (defaults to config)
    
    Returns:
        LLM instance
    """
    model_name = model_name or settings.default_model
    temperature = temperature if temperature is not None else settings.temperature
    
    try:
        if "gpt" in model_name.lower() or "o1" in model_name.lower():
            return ChatOpenAI(
                model=model_name,
                temperature=temperature,
                openai_api_key=settings.openai_api_key,
                max_tokens=settings.max_tokens
            )
        elif "claude" in model_name.lower():
            return ChatAnthropic(
                model=model_name,
                temperature=temperature,
                anthropic_api_key=settings.anthropic_api_key,
                max_tokens=settings.max_tokens
            )
        else:
            # Default to OpenAI
            return ChatOpenAI(
                model=settings.default_model,
                temperature=temperature,
                openai_api_key=settings.openai_api_key,
                max_tokens=settings.max_tokens
            )
    except Exception as e:
        logger.error("llm_init_error", error=str(e), model=model_name)
        # Fallback to default
        return ChatOpenAI(
            model=settings.default_model,
            temperature=0.7,
            openai_api_key=settings.openai_api_key
        )


def analyzer_agent(state: AgentState) -> AgentState:
    """
    Analyze chat log and extract insights
    
    Args:
        state: Current agent state
    
    Returns:
        Updated state with insights
    """
    try:
        logger.info("analyzer_agent_started", team_id=state.get("team_id"))
        start_time = time.time()
        
        chat_log = state.get("chat_log", "")
        if not chat_log:
            return {
                **state,
                "error": "No chat log provided",
                "insights": None
            }
        
        # Extract insights using tool
        insights = extract_sentiment_and_intent.invoke({"chat_log": chat_log})
        
        processing_time = time.time() - start_time
        
        logger.info("analyzer_agent_completed",
                   team_id=state.get("team_id"),
                   sentiment=insights.get("sentiment"),
                   processing_time=processing_time)
        
        return {
            **state,
            "insights": insights,
            "processing_metrics": {
                **state.get("processing_metrics", {}),
                "analysis_time": processing_time
            }
        }
        
    except Exception as e:
        logger.error("analyzer_agent_error", error=str(e), exc_info=True)
        return {
            **state,
            "error": f"Analysis failed: {str(e)}",
            "insights": None
        }


def generator_agent(state: AgentState) -> AgentState:
    """
    Generate agent based on insights
    
    Args:
        state: Current agent state
    
    Returns:
        Updated state with generated agent
    """
    try:
        logger.info("generator_agent_started", team_id=state.get("team_id"))
        start_time = time.time()
        
        insights = state.get("insights")
        analysis_type = state.get("analysis_type", "support_bot")
        
        if not insights:
            return {
                **state,
                "error": "No insights available for generation",
                "generated_agent": None
            }
        
        result = {}
        
        # Generate based on type
        if analysis_type in ["support_bot", "all"]:
            # Generate support agent
            prompt = generate_support_prompt.invoke({"chat_insights": insights})
            
            agent_config = {
                "type": "support_bot",
                "name": f"Support Agent - {insights.get('intent', 'General')}",
                "prompt_template": prompt,
                "model": settings.default_model,
                "temperature": 0.7,
                "tools": [
                    {"name": "kb_search", "enabled": True},
                    {"name": "ticket_create", "enabled": True},
                    {"name": "crm_lookup", "enabled": True}
                ],
                "config": {
                    "max_tokens": settings.max_tokens,
                    "response_format": "text"
                }
            }
            result["generated_agent"] = agent_config
        
        if analysis_type in ["microsite", "all"]:
            # Generate microsite content
            parsed_chat = state.get("parsed_chat", {})
            chat_content = parsed_chat.get("raw_content", state.get("chat_log", ""))
            microsite = create_microsite_content.invoke({
                "chat_log": chat_content,
                "insights": insights
            })
            result["microsite_content"] = microsite
        
        if analysis_type in ["outreach", "all"]:
            # Generate outreach sequence
            sequence = generate_outreach_sequence.invoke({
                "insights": insights,
                "num_emails": 5
            })
            result["outreach_sequence"] = sequence
        
        processing_time = time.time() - start_time
        
        logger.info("generator_agent_completed",
                   team_id=state.get("team_id"),
                   analysis_type=analysis_type,
                   processing_time=processing_time)
        
        return {
            **state,
            **result,
            "processing_metrics": {
                **state.get("processing_metrics", {}),
                "generation_time": processing_time
            }
        }
        
    except Exception as e:
        logger.error("generator_agent_error", error=str(e), exc_info=True)
        return {
            **state,
            "error": f"Generation failed: {str(e)}",
            "generated_agent": None
        }


def validator_agent(state: AgentState) -> AgentState:
    """
    Validate generated agent and content
    
    Args:
        state: Current agent state
    
    Returns:
        Updated state with validation results
    """
    try:
        logger.info("validator_agent_started", team_id=state.get("team_id"))
        start_time = time.time()
        
        # Validate generated agent
        generated_agent = state.get("generated_agent")
        if generated_agent:
            # Check required fields
            required_fields = ["type", "name", "prompt_template"]
            missing_fields = [f for f in required_fields if f not in generated_agent]
            
            if missing_fields:
                return {
                    **state,
                    "error": f"Missing required fields: {missing_fields}",
                    "generated_agent": None
                }
        
        # Validate microsite content
        microsite = state.get("microsite_content")
        if microsite:
            required_fields = ["hero_title", "features"]
            missing_fields = [f for f in required_fields if f not in microsite]
            
            if missing_fields:
                logger.warning("microsite_validation_warning",
                             missing_fields=missing_fields)
                # Don't fail, just log warning
        
        # Validate outreach sequence
        sequence = state.get("outreach_sequence")
        if sequence:
            if not isinstance(sequence, list) or len(sequence) == 0:
                logger.warning("outreach_sequence_validation_warning")
            else:
                # Validate each email
                for email in sequence:
                    if "subject" not in email or "body" not in email:
                        logger.warning("outreach_email_validation_warning",
                                     email=email.get("step_number"))
        
        processing_time = time.time() - start_time
        
        logger.info("validator_agent_completed",
                   team_id=state.get("team_id"),
                   processing_time=processing_time)
        
        return {
            **state,
            "processing_metrics": {
                **state.get("processing_metrics", {}),
                "validation_time": processing_time
            }
        }
        
    except Exception as e:
        logger.error("validator_agent_error", error=str(e), exc_info=True)
        # Don't fail validation, just log
        return state


def build_agent_graph() -> StateGraph:
    """
    Build LangGraph workflow
    
    Returns:
        Compiled LangGraph application
    """
    logger.info("building_agent_graph")
    
    # Create graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("analyzer", analyzer_agent)
    workflow.add_node("generator", generator_agent)
    workflow.add_node("validator", validator_agent)
    
    # Define edges
    workflow.add_edge(START, "analyzer")
    workflow.add_edge("analyzer", "generator")
    workflow.add_edge("generator", "validator")
    workflow.add_edge("validator", END)
    
    # Compile graph
    app = workflow.compile()
    
    logger.info("agent_graph_built")
    return app


# Global graph instance
_agent_graph: Optional[StateGraph] = None


def get_agent_graph() -> StateGraph:
    """
    Get or create agent graph instance
    
    Returns:
        Compiled LangGraph application
    """
    global _agent_graph
    
    if _agent_graph is None:
        _agent_graph = build_agent_graph()
    
    return _agent_graph

