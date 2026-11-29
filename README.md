# Notebook Lab

A local Django security demonstration using fictional accounts and notes.
It contains five intentional vulnerabilities and their commented fixes.

## Requirements

Python 3.12 and pip.

Download this repository using **Code → Download ZIP**, extract it,
and open a terminal in the folder containing `manage.py`.

## Windows — PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

## Linux and macOS

With Python 3.12 installed:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

On Linux, your distribution may require its Python venv package.

## Using the application

Open http://127.0.0.1:8000/

Demo usernames: `alice` and `bob`

Password for both: `Demo-Notebook-2026!`

Users can create, view and search notes. Run this intentionally vulnerable
application locally with fictional data only.

## Testing the fixes

The original source contains active vulnerable code and commented fixes.
The helper creates a separate `fixed-demo` folder with the fixes activated.

Windows:

```powershell
.\.venv\Scripts\python.exe tools\make_fixed_copy.py
.\.venv\Scripts\python.exe fixed-demo\manage.py migrate
.\.venv\Scripts\python.exe fixed-demo\manage.py seed_demo
.\.venv\Scripts\python.exe fixed-demo\manage.py runserver 127.0.0.1:8001
```

Linux and macOS:

```bash
.venv/bin/python tools/make_fixed_copy.py
.venv/bin/python fixed-demo/manage.py migrate
.venv/bin/python fixed-demo/manage.py seed_demo
.venv/bin/python fixed-demo/manage.py runserver 127.0.0.1:8001
```

Generate the fixed copy only once. Open http://127.0.0.1:8001/
in a private browser window to keep its login separate.

## Evidence

The `screenshots` folder contains before-and-after demonstrations.
`REPORT.md` explains the five flaws and their fixes.