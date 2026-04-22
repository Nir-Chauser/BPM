# TODO: Review this README before publishing

# BPM Hospital Admission Planning

This repository contains Python and Jupyter notebook work for a BPM-focused hospital admission planning and simulation project. It includes planners, simulation support code, and exploratory notebooks used to evaluate scheduling and resource allocation behavior.

## Tech Stack

- Python
- Jupyter Notebook
- Pipenv / `requirements.txt`

## Project Structure

```text
BPM/
├── Code/
│   ├── arrival_times.py
│   ├── planners.py
│   ├── problems.py
│   ├── reporter.py
│   ├── simulator.py
│   ├── smart_planner.py
│   ├── OptimizedPlanner.ipynb
│   ├── example-file-test-run.ipynb
│   └── requirements.txt / Pipfile
├── HW3_4.ipynb
├── PM4PY_Tutorial_1.ipynb
├── PM4PY_Tutorial_2.ipynb
└── supporting PDFs / documents
```

## Setup

Choose either Pipenv or `pip`.

### Option 1: Pipenv

```bash
pip install pipenv
pipenv install
pipenv shell
```

### Option 2: pip

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r Code/requirements.txt
```

## Running the Code

The main reusable source files are under `Code/`.

Examples:

```bash
python Code/simulator.py
```

or open the notebooks in Jupyter:

```bash
jupyter notebook
```

## Notes

- Some coursework documents are still included for reference.
- Temporary and generated files should stay untracked via `.gitignore`.
- Review notebook outputs before publishing if you want a smaller, cleaner repository history.

## What Still Needs Review

- Confirm whether all PDF/DOCX coursework artifacts should remain in the public repository.
- Review notebook outputs and large embedded images.
- Confirm that all Hebrew document filenames and source comments were translated as intended.
