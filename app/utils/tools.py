"""Additional tools registry."""

from typing import List, Dict
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain.tools import Tool
from langchain_community.utilities import DuckDuckGoSearchRun
from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)


def get_available_tools() -> Dict[str, Tool]:
    """
    Get dictionary of available tools.

    Returns:
        Dictionary mapping tool names to Tool instances
    """
    tools = {}

    # Tavily Search
    if settings.tavily_api_key:
        tools["tavily_search"] = TavilySearchResults(
            max_results=settings.tavily_max_results
        )

    # DuckDuckGo Search (fallback, no API key needed)
    try:
        tools["duckduckgo_search"] = DuckDuckGoSearchRun()
    except Exception as e:
        logger.warning(f"Could not initialize DuckDuckGo search: {str(e)}")

    return tools


def get_tools_by_names(tool_names: List[str]) -> List[Tool]:
    """
    Get tools by their names.

    Args:
        tool_names: List of tool names

    Returns:
        List of Tool instances
    """
    available_tools = get_available_tools()
    selected_tools = []

    for name in tool_names:
        if name in available_tools:
            selected_tools.append(available_tools[name])
        else:
            logger.warning(f"Tool '{name}' not available")

    return selected_tools


