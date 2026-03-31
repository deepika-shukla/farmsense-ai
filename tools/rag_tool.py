"""
RAG tools — called by specialist agents to perform semantic search over
the AlloyDB AI knowledge base (crop knowledge + government schemes).
These are synchronous wrappers around the async AlloyDB client,
compatible with ADK's FunctionTool interface.
"""

import asyncio
from database.alloydb_client import AlloyDBClient

_db_client: AlloyDBClient | None = None


def _get_client() -> AlloyDBClient:
    global _db_client
    if _db_client is None:
        _db_client = AlloyDBClient()
        # Initialise synchronously on first access
        asyncio.get_event_loop().run_until_complete(_db_client.connect())
    return _db_client


def search_crop_knowledge_base(query: str, crop: str = "", top_k: int = 5) -> str:
    """
    Searches the crop disease and agronomic knowledge base in AlloyDB AI
    using semantic vector similarity.

    Args:
        query: Natural language question or description (e.g. 'yellow spots on rice leaves').
        crop: Optional crop name to narrow results (e.g. 'rice', 'tomato').
        top_k: Number of results to return (max 10).

    Returns:
        Formatted string of relevant knowledge chunks with source attribution.
    """
    top_k = max(1, min(int(top_k), 10))
    filters = {"crop": crop} if crop and crop.strip() else None

    client = _get_client()
    results = asyncio.get_event_loop().run_until_complete(
        client.vector_search(
            table="crop_knowledge",
            query=query,
            top_k=top_k,
            filters=filters,
        )
    )

    if not results:
        return "No relevant agronomic knowledge found for this query."

    sections = []
    for r in results:
        sections.append(
            f"[Source: {r.get('source', 'Unknown')} | Crop: {r.get('crop', 'General')} "
            f"| Category: {r.get('category', '')} | Relevance: {r.get('score', 0):.2f}]\n"
            f"{r['content']}"
        )
    return "\n\n---\n\n".join(sections)


def search_scheme_knowledge_base(
    query: str, country_code: str, top_k: int = 5
) -> str:
    """
    Searches the government agricultural scheme knowledge base in AlloyDB AI.

    Args:
        query: Natural language query (e.g. 'insurance for rice farmers').
        country_code: ISO 3166-1 alpha-2 country code (e.g. 'IN', 'PH').
        top_k: Number of results to return (max 10).

    Returns:
        Formatted string of matching government schemes.
    """
    top_k = max(1, min(int(top_k), 10))
    if not country_code or len(country_code) != 2:
        return "Please provide a valid 2-letter country code (e.g. 'IN', 'PH', 'ID')."

    client = _get_client()
    results = asyncio.get_event_loop().run_until_complete(
        client.vector_search(
            table="govt_schemes",
            query=query,
            top_k=top_k,
            filters={"country_code": country_code.upper()},
        )
    )

    if not results:
        return f"No government schemes found for {country_code.upper()} matching this query."

    sections = []
    for r in results:
        sections.append(
            f"[Scheme: {r.get('scheme_name', 'Unknown')} | Country: {r.get('country_code')} "
            f"| Relevance: {r.get('score', 0):.2f}]\n"
            f"{r['content']}"
        )
    return "\n\n---\n\n".join(sections)
