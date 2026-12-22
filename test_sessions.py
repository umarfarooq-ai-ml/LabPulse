"""Run from the project root with python test_sessions.py."""
import asyncio
import os
import secrets
import shutil
import tempfile
from pathlib import Path

from lab_transport import dispatch


async def check(app, password):
    cookies = {}

    async def call(path, body=None, status=200):
        method = "POST" if body is not None else "GET"
        event = {"method": method, "path": "/api/" + path, "body": body}
        nonlocal cookies
        result, cookies = await dispatch(app, event, cookies)
        assert result["status"] == status, (path, result["status"], status)

    login = {"email": "admin@labpulse.com", "password": password}
    for student_first in (False, True):
        if student_first:
            await call("students/identify", {"name": "Student 1", "roll_number": "1001"})
        await call("admin/login", {**login, "password": "wrong"}, 401)
        await call("admin/login", login)
        await call("admin/dashboard")
        await call("admin/students")
        await call("admin/logout", {})
        assert not cookies
        await call("admin/dashboard", status=401)


if __name__ == "__main__":
    root = Path.cwd()
    os.environ.pop("DATABASE_URL", None)
    password = os.environ["ADMIN_PASSWORD"] = secrets.token_urlsafe()
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        shutil.copytree(root / "frontend", Path(tmp) / "frontend")
        os.chdir(tmp)
        try:
            import seed
            from main import app
            asyncio.run(check(app, password))
            print("Admin sign-in, student switch, invalid password and logout passed.")
        finally:
            os.chdir(root)
            seed.engine.dispose()
