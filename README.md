# CodeLens — AI Code Review Assistant

A Python code-review web application combining local AST-based static checks with optional OpenAI Responses API feedback. It reviews readability, performance, security, correctness, and maintainability at Beginner, Intermediate, or Expert depth.

## Features
- Paste Python source or upload `.py` files
- Local static analysis without third-party packages
- Optional OpenAI-powered contextual review
- Severity-ranked findings with line references and suggested fixes
- Local SQLite review history
- Markdown and PDF report export
- Simple browser UI and JSON API
- Automated unit and HTTP API tests

## Requirements
Python 3.10+. The core app uses only the standard library. An OpenAI API key is optional.

## Run

**Windows PowerShell**
```powershell
py -3 -m venv .venv
.venv\\Scripts\\Activate.ps1
Copy-Item .env.example .env
python run.py
```

**macOS/Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
python run.py
```


## Tests
```bash
python -m unittest discover -s tests -v
```

## API
- `GET /api/health`
- `POST /api/reviews` with JSON `{ "code": "x = 1", "level": "intermediate", "use_llm": false }`
- `GET /api/reviews`
- `GET /api/reviews/{id}`
- `GET /api/reviews/{id}/export?format=md|pdf`

## Project layout
```text
reviewer/   analyzer, OpenAI client, persistence, reports, service
web/        browser interface
sample_code/ sample Python source
tests/      unit and HTTP tests
run.py      local HTTP server
```
