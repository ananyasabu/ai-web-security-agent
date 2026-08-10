from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from security_agent.middleware import security_middleware
from security_agent.proxy import forward_request, shutdown_client
from dashboard.api import router as dashboard_router
from dashboard.chat_api import router as chat_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting proxy server...")
    yield
    # Shutdown
    print("👋 Shutting down...")
    await shutdown_client()

app = FastAPI(lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers with proper prefixes
app.include_router(dashboard_router, prefix="")
app.include_router(chat_router, prefix="/api")

# Static files
app.mount("/static", StaticFiles(directory="dashboard/static"), name="static")

# Dashboard page
@app.get("/dashboard", response_class=HTMLResponse)
async def get_dashboard():
    with open("dashboard/templates/index.html") as f:
        return f.read()

# Root redirect to dashboard
@app.get("/")
async def root():
    return {"message": "AI Security Chat Agent - Go to /dashboard"}

@app.middleware("http")
async def monitor(request: Request, call_next):
    # Routes that should NOT go through proxy
    excluded_paths = (
        "/dashboard",
        "/api/",
        "/ws/",
        "/static",
        "/favicon.ico"
    )
    
    # Check if path starts with any excluded path
    for path in excluded_paths:
        if request.url.path.startswith(path):
            return await call_next(request)
    
    # For all other paths, we need to:
    # 1. Read the body for security analysis
    # 2. Run security detection (without calling next)
    # 3. Forward to target and return response
    
    body = await request.body()
    
    # Run security detection in background (don't await it)
    if not any(request.url.path.endswith(ext) for ext in ['.css', '.js', '.png', '.jpg', '.gif', '.ico']):
        try:
            # Import here to avoid circular imports
            import asyncio
            asyncio.create_task(run_security_check(request, body))
        except Exception as e:
            print(f"Security check error: {e}")
    
    # Forward to target and return response
    return await forward_request(request, body)

# Helper function to run security check without affecting the request flow
async def run_security_check(original_request: Request, body: bytes):
    """Run security check without consuming the request body"""
    from security_agent.middleware import engine
    from alerts.session_manager import session_manager
    import urllib.parse
    
    params = dict(original_request.query_params)
    body_payload = ""

    # Parse POST body
    if original_request.method == "POST" and body:
        try:
            body_payload = body.decode("utf-8", errors="ignore")
            # Parse form data
            parsed = urllib.parse.parse_qs(body_payload)
            for k, v in parsed.items():
                params[k] = v[0]
        except Exception:
            pass

    request_data = {
        "ip": original_request.client.host,
        "url": str(original_request.url),
        "method": original_request.method,
        "params": params,
        "headers": dict(original_request.headers),
        "body": body_payload
    }

    alerts = engine.scan(request_data)

    if alerts:
        session = session_manager.create_session(alerts, request_data)
        print("\n⚠ SECURITY ALERT DETECTED")
        print(f"Session ID: {session['id']}")
        for alert in alerts:
            print(f"  {alert['vulnerability']} ({alert['confidence']:.2f})")
    
    return alerts

# Proxy everything else to target
@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def proxy(path: str, request: Request):
    body = await request.body()
    return await forward_request(request, body)
