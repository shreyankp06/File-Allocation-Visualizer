# File Allocation Visualizer (uv setup)

This branch uses **uv** for Python environment and dependency management.
uv provides fast, reproducible installs and keeps project dependencies isolated.

The project runs using **Python 3.12** inside a virtual environment, without affecting your global Python installation.

---

## Prerequisites

Install uv (if not already installed):

### Windows (Scoop)

```
scoop install uv
```

### Mac/Linux

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify installation:

```
uv --version
```

---

## Clone the repository

Clone the repo and checkout the uv branch:

```
git clone https://github.com/shreyankp06/File-Allocation-Visualizer.git
cd File-Allocation-Visualizer
git checkout using-uv
```

---

## Setup environment

Install Python 3.12 locally (uv manages it separately from system Python):

```
uv python install 3.12
```

Create virtual environment using Python 3.12:

```
uv venv --python 3.12
```

Install dependencies from pyproject.toml:

```
uv sync
```

---

## Run the project

Run the visualizer:

```
uv run python main.py
```

OR activate environment first:

### Windows

```
.venv\Scripts\activate
python main.py
```

### Mac/Linux

```
source .venv/bin/activate
python main.py
```

---

## Project structure

```
project/
│
├── main.py
├── pyproject.toml
├── uv.lock
└── .venv/
```

Notes:

* `.venv` is not committed to git
* `uv.lock` ensures reproducible installs
* Python 3.12 is used only inside this project

---

## Why uv?

uv provides:

* very fast dependency installation
* automatic virtual environment management
* reproducible environments via lockfile
* ability to manage multiple Python versions easily

---

## One-command setup (quick start)

```
uv python install 3.12
uv sync
uv run python main.py
```

---

## Exit virtual environment (if activated manually)

```
deactivate
```
