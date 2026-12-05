# ELYSIAN-VIVA-EXAMINER

A local AI viva examination platform with a FastAPI backend and a React + TypeScript dashboard.

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.10 or newer
- Node.js 18 or newer and npm
- Internet access for the first dependency install and Gemini API requests

The backend uses Gemini for AI questions, scoring, and audio transcription when `GEMINI_API_KEY` is configured. It can still run in rule-based/browser-caption fallback mode without a key. Create your key in [Google AI Studio](https://aistudio.google.com/app/apikey). Never commit a real key.

## Quick start on Windows

Clone the repository, open PowerShell in its root, add your Gemini key to `backend/.env`, then run the included setup script:

```powershell
git clone https://github.com/Manisha-Verma22/ELYSIAN-VIVA-EXAMINER.git
cd ELYSIAN-VIVA-EXAMINER
Copy-Item backend/.env.example backend/.env
notepad backend/.env
powershell -ExecutionPolicy Bypass -File .\Start-ELYSIAN.ps1
```

Put your key after `GEMINI_API_KEY=` and save before running the script. The script creates the Python virtual environment, installs backend and frontend dependencies, seeds the demo database, starts both servers, and opens the dashboard. The first setup needs internet access.

The backend is at <http://localhost:8000>; its API documentation is at <http://localhost:8000/docs>. The dashboard is at <http://localhost:5173>.

## Manual setup

From the repository root, create and populate the Python environment:

```powershell
py -3 -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r requirements.txt
Copy-Item backend/.env.example backend/.env
```

Edit `backend/.env` and set `GEMINI_API_KEY`. In the first terminal:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

In a second terminal, from the repository root:

```powershell
Set-Location frontend/AI-Viva-Examiner-Frontend
npm ci
npm run dev
```

Open the local URL printed by Vite, usually <http://localhost:5173>. Keep both terminals open. On macOS/Linux, use `python3 -m venv backend/.venv`, `backend/.venv/bin/python -m pip install -r requirements.txt`, and `npm ci` / `npm run dev` from the frontend directory.

## Demo accounts

Seeded demo accounts use institution ID 1:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@nitsikkim.edu` | `Admin@12345` |
| Teacher | `teacher@nitsikkim.edu` | `Teacher@12345` |
| Student | `student@nitsikkim.edu` | `Student@12345` |

The seed command only fills an empty local database. To recreate demo data, run `..\.venv\Scripts\python.exe -m app.seed --reset` from `backend`.

## Project layout

- `backend/`: FastAPI API, Gemini integration, SQLite development database setup, and demo-data seeder
- `frontend/AI-Viva-Examiner-Frontend/`: React + TypeScript dashboard (install exact npm dependency versions with the included `package-lock.json`)
- `requirements.txt` and `backend/requirements.txt`: Python dependencies

The local `.env`, virtual environments, `node_modules`, uploaded files, and generated SQLite database are excluded from Git. The frontend lockfile is committed so a clone installs the same JavaScript package tree.
