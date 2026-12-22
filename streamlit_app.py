"""Serve the existing LabPulse interface inside Streamlit Community Cloud."""
import asyncio
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading

import httpx
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="LabPulse | Computer Lab", layout="wide", initial_sidebar_state="collapsed")
ROOT = Path(__file__).resolve().parent


@st.cache_resource
def initialize():
    # Streamlit exposes top-level secrets as environment variables.
    try:
        settings = st.secrets.to_dict()
    except FileNotFoundError:
        settings = {}
    for name in ("DATABASE_URL", "ADMIN_PASSWORD"):
        if name in settings:
            os.environ[name] = settings[name]
    os.environ["LABPULSE_DEMO"] = "1"
    if os.getenv("DATABASE_URL") and not os.getenv("ADMIN_PASSWORD"):
        raise RuntimeError("Set ADMIN_PASSWORD in Streamlit Secrets before connecting PostgreSQL.")
    os.environ.setdefault("ADMIN_PASSWORD", secrets.token_urlsafe(32))
    import seed
    from main import app

    # Expose only the public interface through Streamlit's component server.
    public = Path(tempfile.mkdtemp(prefix="labpulse-"))
    ui = ROOT / "frontend"
    html = (ui / "index.html").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="/static/style.css">', "")
    html = html.replace('/static/app.js', 'app.js').replace(
        '<script src="app.js">', '<script src="bridge.js"></script><script src="app.js">'
    )
    (public / "index.html").write_text(html, encoding="utf-8")
    (public / "style.css").write_bytes((ui / "style.css").read_bytes())
    (public / "bridge.js").write_bytes((ROOT / "bridge.js").read_bytes())
    js = (ui / "app.js").read_text(encoding="utf-8").replace("fetch(", "labRequest(")
    (public / "app.js").write_text(js, encoding="utf-8")
    return app, public, threading.Lock()


async def dispatch(app, request, cookies):
    path = request["path"]
    method = request["method"]
    if method not in ("GET", "POST", "DELETE") or not re.fullmatch(
        r"/api/[a-z0-9/]+(?:\?student_id=[0-9]+)?", path
    ):
        raise ValueError("Invalid request")
    # ASGITransport calls the local FastAPI app directly, without a network port.
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                 base_url="https://labpulse.local", cookies=cookies) as client:
        response = await client.request(method, path, json=request.get("body"))
        return {"status": response.status_code, "body": response.json()}, dict(client.cookies)


api, directory, lock = initialize()
component = components.declare_component("labpulse", path=str(directory))
st.markdown("""<style>
.stMainBlockContainer {padding:0!important;max-width:100%!important}
[data-testid="stHeader"] {background:transparent;pointer-events:none}
[data-testid="stToolbar"] {pointer-events:auto}
iframe[title*="labpulse"] {height:100dvh!important;display:block}
</style>""", unsafe_allow_html=True)
state = st.session_state
last = state.get("reply", {})
event = component(reply=last, key="labpulse_ui", default=None)
if event and event.get("id") != last.get("id"):
    try:
        with lock:
            result, state.cookies = asyncio.run(dispatch(api, event, state.get("cookies", {})))
    except Exception:
        result = {"status": 400, "body": {"detail": "Unable to process this request."}}
    state.reply = {"id": event["id"], **result}
    st.rerun()
