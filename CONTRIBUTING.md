# Contributing Guidelines

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a feature branch: `git checkout -b feature/your-feature`
4. Make your changes
5. Run tests: `pytest -q` (requires PostgreSQL and Redis for full test suite)
6. Commit with a clear message
7. Push and open a Pull Request

## Code Style

- Follow PEP 8
- Use type hints for all function signatures
- Write docstrings for public functions
- Keep functions small and focused
- Use `ruff` for linting: `ruff check app tests`

## Testing

- Add tests for new features in `tests/`
- Ensure all tests pass before submitting: `pytest -q`
- Aim for meaningful coverage, not just numbers

## Pull Request Process

1. Update documentation if needed
2. Add tests for new functionality
3. Ensure CI passes
4. Request review from maintainers

## Running Locally

```bash
python -m venv .venv
.venv\Scripts\activate  # PowerShell: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## License

By contributing, you agree that your contributions will be licensed under the project's MIT License.
