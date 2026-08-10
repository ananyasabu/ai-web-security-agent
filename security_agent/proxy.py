import httpx
from fastapi import Request
from fastapi.responses import Response

DVWA_URL = "http://127.0.0.1:42001"

HOP_HEADERS = {
    "content-encoding", "transfer-encoding", "connection",
    "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "upgrade",
}

_client: httpx.AsyncClient | None = None


async def _get_client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(follow_redirects=False, trust_env=False)
    return _client


async def shutdown_client():
    """Call on app shutdown to cleanly close the shared HTTP client."""
    global _client
    if _client and not _client.is_closed:
        await _client.aclose()
        _client = None


async def forward_request(request: Request, body: bytes):
    url = f"{DVWA_URL}{request.url.path}"
    if request.url.query:
        url += f"?{request.url.query}"

    headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in ("host", *HOP_HEADERS)
    }

    client = await _get_client()
    resp = await client.request(request.method, url, headers=headers, content=body)

    response_headers = {
        k: v for k, v in resp.headers.items()
        if k.lower() not in HOP_HEADERS
    }

    if "location" in response_headers:
        location = response_headers["location"]
        if DVWA_URL in location:
            response_headers["location"] = location.replace(
                DVWA_URL,
                f"http://{request.headers.get('host', '127.0.0.1:9000')}"
            )

    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=response_headers,
    )
