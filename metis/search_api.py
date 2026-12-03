"""Internal, keyless search for personal agents; exposes only the METIS web search tool.

No key, by design: the only callers are the ARGUS containers next to it, and the network is the boundary. Never
publish this service on a host port or attach it to a network other containers share. As deployed on 2026-12-02
(checked with docker inspect): factory-vps argus-web-public-search-1 and attested argus-metis-search-1 publish no
port; their client networks (argus-web-public_search-client, argus_search-private) are `internal: true`, with the
demo / argus container as the only other member; their egress networks have no other member.
"""
import asyncio

from fastapi import FastAPI, Response
from pydantic import BaseModel, Field

from metis.tools.registry import TavilySearchTool

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
tool = TavilySearchTool(fallback_search_url="https://html.duckduckgo.com/html/")


class Query(BaseModel):
    query: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/search")
# vx-ok: read-only search on an internal docker network with one caller; no port is published (module docstring)
async def search(body: Query, response: Response):
    try:
        result = await asyncio.wait_for(tool.run(body.query), timeout=12)
    except asyncio.TimeoutError:
        response.status_code = 504
        return {"error": "Search timed out"}
    if not result.success:
        response.status_code = 503
        return {"error": "Search unavailable"}
    return {"sources": result.sources, "excerpts": result.output[:6500]}
