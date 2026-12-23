# Leave Desk

A local employee leave-management and advisory prototype built with Python, Streamlit, SQLite, LangGraph and Groq.

## Features
- Employee calendar and sign-in for fictional demonstration accounts.
- Casual, earned and hourly emergency leave checks using synthetic employee data.
- Working-day and holiday calculations, balance checks, team/role conflict checks, and suggestions.
- Explicit submission and withdrawal, with a separate HR demonstration workflow for approval/rejection.
- Optional AI-assisted, read-only policy Q&A; human review remains the decision authority.

## Run locally

Download [Leave-Desk-Source.zip](./Leave-Desk-Source.zip) and extract it. Open the extracted project folder before running the commands below. The archive contains the application source, synthetic data, tests and sample policy files.

Python 3.13 is recommended. From the extracted project root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe SQL_Connection/lookup_database.py
.\.venv\Scripts\python.exe verify_setup.py
.\.venv\Scripts\python.exe -m streamlit run UI/app.py --server.address 127.0.0.1
```

The local sign-in page displays the intentionally public demo account credentials. Account databases and request histories are created locally and are not included in this repository. They must never be uploaded. The app is designed for local demonstrations, not production or real HR data.

## Optional AI chat

Set your own Groq API key as the `GROQ_API_KEY` environment variable in the process launching Streamlit. Never commit keys, `.env` files, or private account/request databases. The core calculations and leave checks work without the API.

## Project structure

- `UI/`: Streamlit interface and calendar.
- `Core/`: decision logic, advisory chat, approval and coverage workflow.
- `SQL_Connection/`: SQLite helpers, local accounts and request export.
- `Datasets/`: explicitly synthetic demonstration data.
- `Documents/`: fictional sample policy and guidance.
- `Tests/`: automated tests.

## Automated tests

Run from the project root with the environment activated:

```powershell
$env:PYTHONPATH = "Core;SQL_Connection;UI;Tests"
python -m unittest discover -s Tests -p "test_*.py"
```

## Disclaimer

This is a student project, not an official HR platform. All included data and policy examples are fictional. Do not enter real employee records or rely on this software for actual HR decisions.
