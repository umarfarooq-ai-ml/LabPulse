import re

import httpx


async def dispatch(app, request, cookies):
    path = request["path"]
    method = request["method"]
    if method not in ("GET", "POST", "DELETE") or not re.fullmatch(
        r"/api/[a-z0-9/]+(?:\?student_id=[0-9]+)?", path
    ):
        raise ValueError("Invalid request")
    # ASGITransport calls the local FastAPI app directly, without a network port.
    # Match the host and path used by Starlette's Set-Cookie header so
    # signing in replaces the previous session and logout expires it.
    jar = httpx.Cookies()
    if cookies.get("session"):
        jar.set("session", cookies["session"], domain="labpulse.local", path="/")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                 base_url="https://labpulse.local", cookies=jar) as client:
        response = await client.request(method, path, json=request.get("body"))
        return {"status": response.status_code, "body": response.json()}, dict(client.cookies)
