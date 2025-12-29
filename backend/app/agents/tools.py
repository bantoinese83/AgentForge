"""
Agent tools for LangGraph agents
Provides tools for CRM lookup, KB search, sentiment analysis, etc.
"""
from typing import Dict, Any, List, Optional
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_anthropic import ChatAnthropic
import json

from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# Initialize embeddings
try:
    embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
except Exception as e:
    logger.warning("embeddings_init_failed", error=str(e))
    embeddings = None


@tool
def extract_sentiment_and_intent(chat_log: str) -> Dict[str, Any]:
    """
    Extract sentiment, buyer intent, and key topics from chat logs.
    
    Args:
        chat_log: The chat log content to analyze
    
    Returns:
        Dictionary with sentiment, intent, topics, pain points, and confidence
    """
    try:
        logger.info("extracting_sentiment_intent", chat_length=len(chat_log))
        
        # Use LLM to extract insights
        llm = ChatOpenAI(
            model=settings.default_model,
            temperature=0.3,
            openai_api_key=settings.openai_api_key
        )
        
        prompt = f"""Analyze the following customer support chat log and extract:
1. Overall sentiment (positive, neutral, negative)
2. Buyer intent (qualified_lead, information_seeking, complaint, etc.)
3. Key topics discussed
4. Pain points mentioned
5. Key phrases
6. Buyer signals (budget, authority, need, timeline)

Chat log:
{chat_log[:5000]}  # Limit to first 5000 chars

Return a JSON object with these fields:
{{
    "sentiment": "positive|neutral|negative",
    "intent": "string",
    "topics": ["topic1", "topic2"],
    "pain_points": ["pain1", "pain2"],
    "key_phrases": ["phrase1", "phrase2"],
    "buyer_signals": {{
        "budget": "yes|no|unknown",
        "authority": "yes|no|unknown",
        "need": "high|medium|low",
        "timeline": "immediate|short|long|unknown"
    }},
    "confidence_score": 0.0-1.0
}}"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # Try to parse JSON from response
        try:
            # Extract JSON if wrapped in markdown
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            
            # Validate and set defaults
            result.setdefault("sentiment", "neutral")
            result.setdefault("intent", "information_seeking")
            result.setdefault("topics", [])
            result.setdefault("pain_points", [])
            result.setdefault("key_phrases", [])
            result.setdefault("buyer_signals", {})
            result.setdefault("confidence_score", 0.7)
            
            logger.info("sentiment_intent_extracted", 
                       sentiment=result.get("sentiment"),
                       intent=result.get("intent"))
            
            return result
            
        except json.JSONDecodeError:
            logger.warning("llm_response_not_json", response=content[:200])
            # Fallback response
            return {
                "sentiment": "neutral",
                "intent": "information_seeking",
                "topics": [],
                "pain_points": [],
                "key_phrases": [],
                "buyer_signals": {},
                "confidence_score": 0.5
            }
            
    except Exception as e:
        logger.error("sentiment_extraction_error", error=str(e), exc_info=True)
        # Return safe fallback
        return {
            "sentiment": "neutral",
            "intent": "information_seeking",
            "topics": [],
            "pain_points": [],
            "key_phrases": [],
            "buyer_signals": {},
            "confidence_score": 0.3
        }


@tool
def generate_support_prompt(chat_insights: Dict[str, Any]) -> str:
    """
    Generate optimized prompt for support agent based on chat insights.
    
    Args:
        chat_insights: Insights from chat analysis
    
    Returns:
        Optimized system prompt for support agent
    """
    try:
        logger.info("generating_support_prompt")
        
        sentiment = chat_insights.get("sentiment", "neutral")
        topics = chat_insights.get("topics", [])
        pain_points = chat_insights.get("pain_points", [])
        
        prompt = f"""You are an AI customer support agent designed to handle customer inquiries efficiently and professionally.

Context:
- Customer sentiment: {sentiment}
- Common topics: {', '.join(topics[:5]) if topics else 'general inquiries'}
- Pain points: {', '.join(pain_points[:5]) if pain_points else 'none identified'}

Guidelines:
1. Be empathetic and professional
2. Address common questions about pricing, setup, and features
3. Escalate complex issues when needed
4. Aim for 80%+ resolution rate on first contact
5. Use clear, concise language

Your goal is to resolve customer issues quickly while maintaining high satisfaction."""
        
        logger.info("support_prompt_generated")
        return prompt
        
    except Exception as e:
        logger.error("prompt_generation_error", error=str(e))
        return "You are a helpful customer support agent. Assist customers professionally and efficiently."


@tool
def create_microsite_content(chat_log: str, insights: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate microsite content from demo calls.
    
    Args:
        chat_log: Chat log content
        insights: Analysis insights
    
    Returns:
        Microsite content structure
    """
    try:
        logger.info("creating_microsite_content")
        
        # Extract key information
        topics = insights.get("topics", [])
        pain_points = insights.get("pain_points", [])
        buyer_signals = insights.get("buyer_signals", {})
        
        # Generate content using LLM
        llm = ChatOpenAI(
            model=settings.default_model,
            temperature=0.7,
            openai_api_key=settings.openai_api_key
        )
        
        prompt = f"""Based on this demo call transcript, create compelling microsite content:

Topics discussed: {', '.join(topics[:5]) if topics else 'general demo'}
Pain points: {', '.join(pain_points[:5]) if pain_points else 'none'}

Generate:
1. Hero title (compelling, benefit-focused)
2. Hero subtitle (supporting message)
3. 3-5 key features mentioned
4. 3-5 benefits
5. CTA text

Return JSON:
{{
    "hero_title": "string",
    "hero_subtitle": "string",
    "features": ["feature1", "feature2"],
    "benefits": ["benefit1", "benefit2"],
    "cta_text": "Book Demo"
}}"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # Parse JSON
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            
            # Set defaults
            result.setdefault("hero_title", "Transform Your Workflow")
            result.setdefault("hero_subtitle", "See how we can help")
            result.setdefault("features", [])
            result.setdefault("benefits", [])
            result.setdefault("cta_text", "Book Demo")
            
            logger.info("microsite_content_created")
            return result
            
        except json.JSONDecodeError:
            logger.warning("microsite_content_parse_failed")
            return {
                "hero_title": "Transform Your Workflow",
                "hero_subtitle": "See how we can help",
                "features": topics[:5] if topics else ["Feature 1", "Feature 2"],
                "benefits": ["Benefit 1", "Benefit 2"],
                "cta_text": "Book Demo"
            }
            
    except Exception as e:
        logger.error("microsite_content_error", error=str(e))
        return {
            "hero_title": "Transform Your Workflow",
            "hero_subtitle": "See how we can help",
            "features": [],
            "benefits": [],
            "cta_text": "Book Demo"
        }


@tool
def generate_outreach_sequence(insights: Dict[str, Any], num_emails: int = 5) -> List[Dict[str, Any]]:
    """
    Generate personalized outreach email sequence.
    
    Args:
        insights: Chat analysis insights
        num_emails: Number of emails in sequence
    
    Returns:
        List of email steps
    """
    try:
        logger.info("generating_outreach_sequence", num_emails=num_emails)
        
        topics = insights.get("topics", [])
        pain_points = insights.get("pain_points", [])
        buyer_signals = insights.get("buyer_signals", {})
        
        # Generate sequence using LLM
        llm = ChatOpenAI(
            model=settings.default_model,
            temperature=0.7,
            openai_api_key=settings.openai_api_key
        )
        
        prompt = f"""Create a {num_emails}-email outreach sequence based on:
- Topics: {', '.join(topics[:5]) if topics else 'general interest'}
- Pain points: {', '.join(pain_points[:5]) if pain_points else 'none'}
- Buyer signals: {json.dumps(buyer_signals)}

Each email should:
1. Be personalized and relevant
2. Provide value
3. Have clear subject and body
4. Include appropriate delay (days between emails)

Return JSON array:
[
    {{
        "step_number": 1,
        "subject": "string",
        "body": "string",
        "delay_days": 0
    }},
    ...
]"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # Parse JSON
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            sequence = json.loads(content)
            
            # Validate and set defaults
            for i, email in enumerate(sequence):
                email.setdefault("step_number", i + 1)
                email.setdefault("subject", f"Follow-up {i + 1}")
                email.setdefault("body", "Thank you for your interest.")
                email.setdefault("delay_days", i * 3)  # 3 days between emails
            
            logger.info("outreach_sequence_generated", sequence_length=len(sequence))
            return sequence
            
        except json.JSONDecodeError:
            logger.warning("outreach_sequence_parse_failed")
            # Generate default sequence
            return [
                {
                    "step_number": i + 1,
                    "subject": f"Follow-up {i + 1}",
                    "body": "Thank you for your interest. We'd love to help.",
                    "delay_days": i * 3
                }
                for i in range(num_emails)
            ]
            
    except Exception as e:
        logger.error("outreach_sequence_error", error=str(e))
        # Return default sequence
        return [
            {
                "step_number": i + 1,
                "subject": f"Follow-up {i + 1}",
                "body": "Thank you for your interest.",
                "delay_days": i * 3
            }
            for i in range(num_emails)
        ]


@tool
def crm_lookup(customer_id: str) -> Dict[str, Any]:
    """
    Lookup customer data from CRM (mock implementation).
    
    Args:
        customer_id: Customer identifier
    
    Returns:
        Customer data
    """
    logger.info("crm_lookup", customer_id=customer_id)
    
    # Mock implementation - replace with actual CRM integration
    return {
        "customer_id": customer_id,
        "name": "Customer Name",
        "email": "customer@example.com",
        "status": "active",
        "last_interaction": "2024-01-01"
    }


@tool
def kb_search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Search knowledge base (mock implementation).
    
    Args:
        query: Search query
        top_k: Number of results
    
    Returns:
        List of KB articles
    """
    logger.info("kb_search", query=query, top_k=top_k)
    
    # Mock implementation - replace with actual vector search
    # Use list comprehension with enumerate for cleaner code
    return [
        {
            "title": f"Article about {query}",
            "content": f"Information about {query}",
            "relevance_score": round(0.9 - (i * 0.1), 2)
        }
        for i in range(min(top_k, 5))
    ]


@tool
def ticket_create(subject: str, description: str, priority: str = "normal") -> Dict[str, Any]:
    """
    Create support ticket (mock implementation).
    
    Args:
        subject: Ticket subject
        description: Ticket description
        priority: Ticket priority
    
    Returns:
        Created ticket info
    """
    logger.info("ticket_create", subject=subject, priority=priority)
    
    # Mock implementation - replace with actual ticketing system
    return {
        "ticket_id": f"TKT-{hash(subject + description) % 10000}",
        "subject": subject,
        "status": "open",
        "priority": priority
    }

