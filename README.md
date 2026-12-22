# LabPulse

**My final project for the Bano Qabil Python Programming course**  
[Umar Farooq](https://github.com/umarfarooq-ai-ml)

LabPulse helps students find an available computer before they sit down. A student selects a free workstation and releases it when finished. The lab administrator can see which computers are occupied, manage the student roster and free a workstation if someone forgets to check out.

## [Open the live LabPulse demo](https://labpulse-umarfarooq.streamlit.app/)

1. Enter **Student 1** and roll number **1001**. If that student is busy, try **Student 2** and **1002**.
2. Select **Use This Computer** on a free workstation. The available count drops by one.
3. Select **Release Computer** when finished so someone else can use it.

The live lab has 30 workstations and 40 fictional students. Open a second browser with a different sample student to see updates across sessions. The admin panel is restricted. Use only sample data. When configured with PostgreSQL, the lab keeps its data across app restarts. The local SQLite fallback is temporary on cloud hosts.

## How it works

| Layer | Role |
| --- | --- |
| HTML, CSS and JavaScript | Display workstation availability and handle student and admin actions |
| Python and FastAPI | Serve the interface, validate requests and manage sessions |
| SQLAlchemy with PostgreSQL or SQLite | Store the lab, computers, student records and assignments |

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



## Hosting options

- **Streamlit Community Cloud** runs `streamlit_app.py`. A Streamlit component uses the original HTML, CSS and JavaScript, and forwards actions to FastAPI in the same Python process. Set `DATABASE_URL` to a private PostgreSQL connection string and `ADMIN_PASSWORD` to a unique password in Streamlit Secrets. Restart the app to apply password changes. The first launch initializes an empty database with sample data. Use a dedicated database and keep both values out of Git.
- **Local browser sandbox** in `docs/` uses browser storage and prefilled demo admin fields. Serve that folder with a static web server for an isolated walkthrough without Python API calls.

