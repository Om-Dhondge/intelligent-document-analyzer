# Contributing

Thank you for your interest in contributing! For local development:

- Use Python 3.12+
- Create a virtual environment and install both runtime and dev dependencies:
  - `pip install -r requirements.txt`
  - `pip install -r requirements-dev.txt`
- Run formatting and linting before committing:
  - `black . && isort . && flake8 .`
- Run tests:
  - `pytest -q`

Please open an issue first to discuss major changes.

