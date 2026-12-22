# LabPulse

**My final project for the Bano Qabil Python Programming course**  
[Umar Farooq](https://github.com/umarfarooq-ai-ml)

LabPulse helps students find an available computer before they sit down. A student selects a free workstation and releases it when finished. The lab administrator can see which computers are occupied, manage the student roster and free a workstation if someone forgets to check out.

## Shared Streamlit lab

Run `streamlit run streamlit_app.py` in the project environment or deploy that entry point on Streamlit Community Cloud. The Streamlit component reuses the original HTML, CSS and JavaScript and sends requests to the FastAPI app in the same Python process. Connected sessions share a temporary SQLite database. Data can reset when the host restarts. Use only fictional records.

To enable administrator access, configure `ADMIN_PASSWORD` as a private environment variable or Streamlit root secret before the first run. Otherwise the server generates a random password. Never commit it to GitHub.

## Try the demo

1. Enter **Student 1** and roll number **1001**. If that student is already using a computer, try **Student 2** and **1002**.
2. Choose a free PC and watch its status change to **In Use**.
3. Release the PC so the next student can use it.

The optional browser-only version in `docs/` starts with 30 workstations and 40 fictional students. Open the admin view in a second tab of the same browser and use the prefilled demo fields to watch a workstation change status. Only enter fictional data.

That version uses browser storage. Each browser has its own lab. For a shared lab with server-side admin authentication, run the original Python app below.

## How it works

| Layer | Role |
| --- | --- |
| HTML, CSS and JavaScript | Display workstation availability and handle student and admin actions |
| Python and FastAPI | Serve the interface, validate requests and manage sessions |
| SQLAlchemy and SQLite | Store the lab, computers, student records and assignments |

Student identification uses a name and roll number for demonstration. It does not verify a real identity. Admin routes require a signed session, and admin passwords are hashed with Argon2.

## Run locally

With Python installed, open PowerShell in the repository folder.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m uvicorn main:app
~~~

Choose a local admin password when prompted. Open [LabPulse](http://127.0.0.1:8000/) or explore the [API documentation](http://127.0.0.1:8000/docs). The local admin email is `admin@labpulse.com`. Re-running the seed script preserves the existing account.

## Optional deployment on Render

Use the included [Blueprint](render.yaml) to create a free Python web service. The service seeds sample records at startup and checks `/api/health`. Keep the generated admin password in Render. The public demo restricts student sign-in to existing records.


