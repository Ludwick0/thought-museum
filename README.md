# Thought Museum

Thought Museum is an application designed to facilitate the creation and preservation of thoughts and ideas in an organized manner.

## Table of Contents
- [Installation](#installation)
- [Application Structure](#application-structure)
- [Features](#features)
- [Usage Instructions](#usage-instructions)

## Installation

From the repository root, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate it with:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project and its `thought` command:

```bash
python -m pip install .
```

For development, install it in editable mode instead:

```bash
python -m pip install -e .
```

## Application Structure

- **thought_museum/core/**: Domain models and thought persistence.
- **thought_museum/cli.py**: Command-line interface.
- **thought_museum/api/**: FastAPI routes and request/response schemas.
- **thought_museum/ui/**: Interactive terminal application and presentation helpers.
- **tests/**: Focused unit tests.

## Features

- **Thought Creation**: Create thoughts with a title and content.
- **Thought Management**: List, open, edit, and delete saved thoughts.
- **JSON Persistence**: Thoughts are stored safely in `thoughts.json`.
- **Timestamp Tracking**: Each thought records when it was created and last edited.
- **Terminal Interfaces**: Use the `thought` command or the interactive menu.
- **HTTP API**: Use FastAPI routes to manage thoughts over HTTP.

## Usage Instructions
### CLI Usage
After installation, use the `thought` command:

1. Create a new thought:
   ```bash
   thought create
   ```
2. List all thoughts:
   ```bash
   thought list
   ```
3. Open a thought by ID:
   ```bash
   thought open --open 1
   ```
4. Edit a thought by ID:
   ```bash
   thought edit --edit 1
   ```
5. Delete a thought by ID:
   ```bash
   thought delete --delete 1
   ```

### Interactive Menu
To use the interactive terminal application:

```bash
python -m thought_museum.ui.interactive
```

Use the menu to create, view, edit, and delete thoughts.

### FastAPI

Start the API development server:

```bash
uvicorn thought_museum.api:app --reload
```

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.
The API exposes `GET`, `POST`, `PUT`, and `DELETE` routes under `/thoughts`.

The CLI, interactive application, and API store thoughts in `thoughts.json` in
the current working directory.