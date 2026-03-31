"""
AlloyDB MCP Server — exposes vector similarity search over the FarmSense
crop-disease and agronomic knowledge base stored in AlloyDB AI.
ADK agents call this server to perform RAG retrieval.
"""

import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from database.alloydb_client import AlloyDBClient

server = Server("alloydb-mcp-server")
_db_client: AlloyDBClient | None = None


async def get_db() -> AlloyDBClient:
    global _db_client
    if _db_client is None:
        _db_client = AlloyDBClient()
        await _db_client.connect()
    return _db_client


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="vector_search_crop_knowledge",
            description=(
                "Performs semantic vector search over the crop disease and "
                "agronomic knowledge base in AlloyDB AI. Returns top-K relevant "
                "documents with source attribution."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language query about crop disease or farming",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of results to return (default: 5)",
                        "default": 5,
                    },
                    "crop_filter": {
                        "type": "string",
                        "description": "Optional: filter results to a specific crop",
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="vector_search_govt_schemes",
            description=(
                "Performs semantic vector search over government agricultural "
                "scheme documents stored in AlloyDB AI. Filters by country."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language query about government schemes",
                    },
                    "country_code": {
                        "type": "string",
                        "description": "ISO country code to filter schemes (e.g. 'IN', 'PH')",
                    },
                    "top_k": {
                        "type": "integer",
                        "default": 5,
                    },
                },
                "required": ["query", "country_code"],
            },
        ),
        Tool(
            name="log_farmer_interaction",
            description=(
                "Stores a farmer interaction record in AlloyDB for personalisation "
                "and analytics. Does not return sensitive personal data."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string"},
                    "query_type": {
                        "type": "string",
                        "enum": ["disease", "advisory", "market", "scheme"],
                    },
                    "crop": {"type": "string"},
                    "country_code": {"type": "string"},
                    "language_code": {"type": "string"},
                },
                "required": ["session_id", "query_type"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    db = await get_db()

    if name == "vector_search_crop_knowledge":
        results = await db.vector_search(
            table="crop_knowledge",
            query=arguments["query"],
            top_k=arguments.get("top_k", 5),
            filters={"crop": arguments["crop_filter"]} if arguments.get("crop_filter") else None,
        )
        if not results:
            return [TextContent(type="text", text="No relevant knowledge found for this query.")]
        output = "\n\n---\n\n".join(
            f"[Source: {r['source']} | Crop: {r.get('crop', 'General')} | Score: {r['score']:.2f}]\n{r['content']}"
            for r in results
        )
        return [TextContent(type="text", text=output)]

    elif name == "vector_search_govt_schemes":
        results = await db.vector_search(
            table="govt_schemes",
            query=arguments["query"],
            top_k=arguments.get("top_k", 5),
            filters={"country_code": arguments["country_code"]},
        )
        if not results:
            return [TextContent(
                type="text",
                text=f"No government schemes found for {arguments['country_code']} matching this query.",
            )]
        output = "\n\n---\n\n".join(
            f"[Scheme: {r.get('scheme_name', 'Unknown')} | Country: {r.get('country_code')} | Score: {r['score']:.2f}]\n{r['content']}"
            for r in results
        )
        return [TextContent(type="text", text=output)]

    elif name == "log_farmer_interaction":
        await db.log_interaction(
            session_id=arguments["session_id"],
            query_type=arguments["query_type"],
            crop=arguments.get("crop"),
            country_code=arguments.get("country_code"),
            language_code=arguments.get("language_code"),
        )
        return [TextContent(type="text", text="Interaction logged successfully.")]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def run():
    async with stdio_server() as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(run())
