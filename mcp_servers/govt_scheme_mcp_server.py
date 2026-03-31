"""
Government Scheme MCP Server — indexes and serves APAC government agricultural
scheme documents. Ingests PDFs/JSONs from official sources and exposes them
via MCP for AlloyDB-backed RAG retrieval by SchemeNavigatorAgent.
"""

import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

server = Server("govt-scheme-mcp-server")

# Curated scheme catalogue — in production, ingest from official govt portals.
_SCHEMES: list[dict] = [
    {
        "id": "IN_PM_KISAN",
        "country": "IN",
        "name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
        "benefit": "₹6,000/year direct cash transfer in 3 installments",
        "eligibility": "All small and marginal farmers with cultivable land",
        "how_to_apply": "Register at pmkisan.gov.in or nearest Common Service Centre (CSC). Need Aadhaar, bank account, and land records.",
        "deadline": "Ongoing",
        "contact": "PM-KISAN Helpline: 155261 / 011-24300606",
    },
    {
        "id": "IN_PMFBY",
        "country": "IN",
        "name": "PMFBY (Pradhan Mantri Fasal Bima Yojana)",
        "benefit": "Crop insurance covering losses from drought, flood, pests",
        "eligibility": "All farmers growing notified crops. Premium: 1.5-5% of sum insured.",
        "how_to_apply": "Apply through bank, insurance company, or CSC before sowing cutoff date.",
        "deadline": "Before sowing season (Kharif: July 31, Rabi: Dec 31)",
        "contact": "State Agriculture Department",
    },
    {
        "id": "PH_RCEF",
        "country": "PH",
        "name": "Rice Competitiveness Enhancement Fund (RCEF)",
        "benefit": "Free certified seeds, farm machinery, credit, and extension services",
        "eligibility": "Filipino rice farmers with ≤2 hectares",
        "how_to_apply": "Register at nearest PhilRice or DA Regional Field Office.",
        "deadline": "Ongoing",
        "contact": "Department of Agriculture Hotline: 02-8920-0101",
    },
    {
        "id": "ID_KUR",
        "country": "ID",
        "name": "Kredit Usaha Rakyat (KUR) Pertanian",
        "benefit": "Low-interest agricultural loan up to IDR 500 million at 6% p.a.",
        "eligibility": "Indonesian farmers and agribusiness micro-enterprises",
        "how_to_apply": "Apply at BRI, BNI, Mandiri, or other participating banks with land certificate or lease agreement.",
        "deadline": "Ongoing",
        "contact": "Bank BRI: 14017 | Ministry of Agriculture: 021-7804116",
    },
    {
        "id": "VN_NDRRM",
        "country": "VN",
        "name": "Vietnam Agricultural Credit Program",
        "benefit": "Subsidised loans for rice, vegetables, fruit trees at preferential rates",
        "eligibility": "Vietnamese farmers and farmer cooperatives",
        "how_to_apply": "Apply at Agribank or Vietnam Bank for Social Policies (VBSP).",
        "deadline": "Ongoing",
        "contact": "Agribank: 1900 558868",
    },
    {
        "id": "TH_BAAC",
        "country": "TH",
        "name": "BAAC Agricultural Loan (Bank for Agriculture and Agricultural Cooperatives)",
        "benefit": "Low-interest farm loans, crop insurance, and savings products for Thai farmers",
        "eligibility": "Thai farmers registered with local agricultural office",
        "how_to_apply": "Visit nearest BAAC branch with household registration document.",
        "deadline": "Ongoing",
        "contact": "BAAC Call Center: 02-555-0555",
    },
]


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="search_schemes",
            description=(
                "Searches the government agricultural scheme catalogue for a given "
                "country. Returns matching schemes with eligibility and application details."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "country_code": {
                        "type": "string",
                        "description": "ISO 3166-1 alpha-2 country code (e.g. 'IN', 'PH', 'ID')",
                    },
                    "query": {
                        "type": "string",
                        "description": "Optional keyword to filter schemes (e.g. 'insurance', 'loan', 'seeds')",
                    },
                },
                "required": ["country_code"],
            },
        ),
        Tool(
            name="get_scheme_details",
            description="Returns full details for a specific scheme by its ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "scheme_id": {"type": "string", "description": "Scheme ID (e.g. 'IN_PM_KISAN')"},
                },
                "required": ["scheme_id"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "search_schemes":
        country = arguments["country_code"].upper()
        query = arguments.get("query", "").lower()
        matches = [s for s in _SCHEMES if s["country"] == country]
        if query:
            matches = [
                s for s in matches
                if query in s["name"].lower()
                or query in s["benefit"].lower()
                or query in s["eligibility"].lower()
            ]
        if not matches:
            return [TextContent(
                type="text",
                text=f"No schemes found for country '{country}'" + (f" matching '{query}'" if query else "") + ".",
            )]
        lines = [f"Found {len(matches)} scheme(s) for {country}:\n"]
        for s in matches:
            lines.append(
                f"• {s['name']} [{s['id']}]\n"
                f"  Benefit: {s['benefit']}\n"
                f"  Eligibility: {s['eligibility']}\n"
                f"  How to apply: {s['how_to_apply']}\n"
                f"  Deadline: {s['deadline']}\n"
                f"  Contact: {s['contact']}\n"
            )
        return [TextContent(type="text", text="\n".join(lines))]

    elif name == "get_scheme_details":
        scheme_id = arguments["scheme_id"].upper()
        scheme = next((s for s in _SCHEMES if s["id"] == scheme_id), None)
        if not scheme:
            return [TextContent(type="text", text=f"Scheme '{scheme_id}' not found.")]
        result = "\n".join(f"{k.replace('_', ' ').title()}: {v}" for k, v in scheme.items())
        return [TextContent(type="text", text=result)]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def run():
    async with stdio_server() as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(run())
