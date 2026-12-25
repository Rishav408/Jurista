"""
Online search tool integration using LangChain.

Retrieves structured search results and integrates them with Gemini responses.
"""

import logging
import re
from typing import Dict, List, Optional, Any
from urllib.parse import urlsplit
from ddgs import DDGS
from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from config import get_config
from india_code import search_acts

logger = logging.getLogger(__name__)

SEARCH_STOP_WORDS = frozenset({
    "about", "against", "answer", "could", "does", "explain", "from", "have", "latest",
    "official", "please", "should", "text", "that", "their", "these", "they", "this",
    "under", "what", "when", "where", "which", "will", "with", "would", "your",
})

class SearchToolManager:
    """
    Manages online search functionality using LangChain tools.
    
    This class provides search capabilities and integrates search results
    with Gemini LLM for comprehensive responses.
    """
    
    def __init__(self):
        """Initialize the search tool manager."""
        self.config = get_config()
        self.llm = None
        self.search_agent = None
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize search tools and LLM components."""
        try:
            # Initialize Gemini LLM for search integration
            self.llm = ChatGoogleGenerativeAI(
                model=self.config.GEMINI_MODEL,
                google_api_key=self.config.GEMINI_API_KEY,
                temperature=self.config.GEMINI_TEMPERATURE,
                max_tokens=self.config.GEMINI_MAX_TOKENS,
                convert_system_message_to_human=True
            )
            
            # Create search tools list
            tools = [
                Tool(
                    name="Web Search",
                    description="Search for current information on the internet. "
                               "Use this tool when you need to find recent or specific information "
                               "that might not be in your training data.",
                    func=lambda query: self._robust_search(query)["content"]
                )
            ]
            
            # Initialize search agent
            self.search_agent = initialize_agent(
                tools=tools,
                llm=self.llm,
                agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                verbose=False,
                max_iterations=3,
                early_stopping_method="generate"
            )
            
            logger.info("Search tool components initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize search tool components: {e}")
            raise
    
    def search_and_synthesize(self, query: str, max_results: Optional[int] = None) -> Dict[str, Any]:
        """
        Search for information and synthesize results using Gemini.
        
        Args:
            query (str): Search query
            max_results (int, optional): Maximum number of search results
            
        Returns:
            Dict[str, Any]: Search results with synthesized response
        """
        try:
            logger.info("Processing search request")
            
            # Use robust search with fallbacks
            search_data = self._robust_search(query, max_results)
            
            result = {
                "query": query,
                "search_response": search_data.get("content", ""),
                "sources": search_data.get("sources", []),
                "search_method": search_data.get("search_method", "unknown"),
                "model": self.config.GEMINI_MODEL,
                "timestamp": self._get_timestamp(),
                "search_used": bool(search_data["sources"])
            }
            
            logger.info("Search request processed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error processing search request: {e}")
            raise
    
    def simple_search(self, query: str, max_results: Optional[int] = None) -> Dict[str, Any]:
        """
        Perform a simple search without LLM synthesis.
        
        Args:
            query (str): Search query
            max_results (int, optional): Maximum number of results
            
        Returns:
            Dict[str, Any]: Raw search results
        """
        try:
            logger.info("Processing simple search request")
            
            # Perform robust search
            search_data = self._robust_search(query, max_results)
            
            result = {
                "query": query,
                "search_results": search_data.get("content", ""),
                "sources": search_data.get("sources", []),
                "search_method": search_data.get("search_method", "unknown"),
                "timestamp": self._get_timestamp(),
                "search_type": "simple"
            }
            
            logger.info("Simple search request processed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error processing simple search request: {e}")
            raise
    
    def search_with_context(self, query: str, context: str, max_results: Optional[int] = None) -> Dict[str, Any]:
        """
        Search with additional context for more targeted results.
        
        Args:
            query (str): Search query
            context (str): Additional context to refine the search
            max_results (int, optional): Maximum number of results
            
        Returns:
            Dict[str, Any]: Contextual search results
        """
        try:
            logger.info("Processing contextual search request")
            
            # Create enhanced query with context
            enhanced_query = f"Context: {context}\n\nSearch for: {query}"
            
            # Use search agent with enhanced query
            search_response = self.search_agent.run(enhanced_query)
            
            result = {
                "query": query,
                "context": context,
                "search_response": search_response,
                "model": self.config.GEMINI_MODEL,
                "timestamp": self._get_timestamp(),
                "contextual_search": True
            }
            
            logger.info("Contextual search request processed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error processing contextual search request: {e}")
            raise
    
    def multi_query_search(self, queries: List[str], synthesize: bool = True) -> Dict[str, Any]:
        """
        Perform multiple searches and optionally synthesize results.
        
        Args:
            queries (List[str]): List of search queries
            synthesize (bool): Whether to synthesize results with LLM
            
        Returns:
            Dict[str, Any]: Combined search results
        """
        try:
            logger.info(f"Processing multi-query search with {len(queries)} queries")
            
            all_results = []
            
            for i, query in enumerate(queries):
                logger.info("Processing search query %s of %s", i + 1, len(queries))
                
                if synthesize:
                    result = self.search_and_synthesize(query)
                else:
                    result = self.simple_search(query)
                
                all_results.append({
                    "query_index": i + 1,
                    "query": query,
                    "result": result
                })
            
            # If synthesis is requested, combine all results
            if synthesize and len(queries) > 1:
                combined_prompt = f"""Based on the following search results from multiple queries, 
                provide a comprehensive synthesis:

                {[r['result'].get('search_response', r['result'].get('search_results', '')) for r in all_results]}

                Please synthesize these results into a coherent response."""
                
                synthesis = self.llm.predict(combined_prompt)
                
                result = {
                    "queries": queries,
                    "individual_results": all_results,
                    "synthesis": synthesis,
                    "timestamp": self._get_timestamp(),
                    "multi_query": True
                }
            else:
                result = {
                    "queries": queries,
                    "results": all_results,
                    "timestamp": self._get_timestamp(),
                    "multi_query": True
                }
            
            logger.info("Multi-query search processed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error processing multi-query search: {e}")
            raise
    
    def _robust_search(self, query: str, max_results: Optional[int] = None) -> Dict[str, Any]:
        """Return linkable sources and excerpts from the first usable backend."""
        limit = min(10, max(1, max_results or self.config.SEARCH_MAX_RESULTS))
        official_sources = search_acts(query, limit, self.config.SEARCH_TIMEOUT)
        if official_sources:
            return self._search_result(official_sources, "india_code")
        sites = set(re.findall(r"(?:^|\s)site:([\w.-]+)", query.lower()))
        terms = set(re.findall(r"[^\W\d_]{4,}", re.sub(r"\bsite:\S+", "", query.lower()))) - SEARCH_STOP_WORDS
        client = DDGS(timeout=min(8, self.config.SEARCH_TIMEOUT))
        for provider, method in (("duckduckgo", "duckduckgo"), ("yahoo", "yahoo_fallback")):
            try:
                results = client.text(query, backend=provider, max_results=limit)
                sources = self._linkable_sources(results, sites, terms)
                if sources:
                    return self._search_result(sources, method)
            except Exception as error:
                logger.warning("Search backend %s failed (%s)", provider, type(error).__name__)

        return {
            "content": "Web search returned no sources. The answer could not be checked against live web results.",
            "sources": [],
            "search_method": "fallback",
        }

    @staticmethod
    def _search_result(sources: list[dict[str, str]], method: str) -> Dict[str, Any]:
        return {
            "content": "\n\n".join(
                f"{source['title']}\n{source['url']}\n{source['description']}"
                for source in sources
            ),
            "sources": sources,
            "search_method": method,
        }

    @staticmethod
    def _linkable_sources(results, sites: set[str], terms: set[str]) -> list[dict[str, str]]:
        sources = []
        seen = set()
        for result in results:
            url = (result.get("href") or "").strip()
            title = (result.get("title") or "").strip()
            description = (result.get("body") or "").strip()
            if not title or not description or url in seen or any(char.isspace() for char in url):
                continue
            try:
                parsed = urlsplit(url)
                if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username:
                    continue
            except ValueError:
                continue
            if sites and not any(parsed.hostname == site or parsed.hostname.endswith(f".{site}") for site in sites):
                continue
            # Scraped engines sometimes return related suggestions for a different query.
            excerpt_words = set(re.findall(r"[^\W\d_]{4,}", f"{title} {description} {parsed.path}".lower()))
            if len(terms & excerpt_words) < min(len(terms), 2):
                continue
            seen.add(url)
            sources.append({"title": title, "url": url, "description": description})
        return sources

    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.utcnow().isoformat()

# Global instance for the application
search_tool = SearchToolManager()
