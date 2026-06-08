# Contributing

Thank you for your interest in contributing. This is primarily a portfolio project, but issues and pull requests are welcome.

## Getting Started

1. **Fork** the repository and clone your fork.
2. **Create a branch** from `main` with a descriptive name:
   ```bash
   git checkout -b feat/your-feature-name
   # or
   git checkout -b fix/the-bug-you-are-fixing
   ```
3. **Set up the development environment** — see [README.md](README.md#local-setup).

## Development Workflow

```bash
# Install backend deps
cd backend && python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Run tests before making changes (should be 25/25)
make test

# Make your changes, then lint and type-check
make lint

# Run tests again after your changes
make test
```

## Pull Request Guidelines

- **One concern per PR.** Bug fixes and features should not be mixed.
- **Tests required.** New features need new tests. Bug fixes should include a test that would have caught the bug.
- **No secrets.** Never commit `.env`, credentials, or AWS keys.
- **Pass CI.** All GitHub Actions checks must be green before merge.

## Commit Style

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add batch document upload endpoint
fix: handle empty PDF files without crashing
docs: update AWS deployment instructions
refactor: extract S3 retry logic into helper
test: add integration test for document deletion
chore: upgrade FastAPI to 0.116
```

## Reporting Issues

Please open a GitHub Issue with:
- A clear title and description
- Steps to reproduce (for bugs)
- Expected vs. actual behaviour
- Environment info (OS, Python version, Docker version)

## Code Style

- **Python**: `ruff` for formatting and linting, `mypy` for type checking. Run `make format` to auto-fix.
- **TypeScript**: ESLint with strict mode. Run `npm run lint` in `frontend/`.
- No unused imports or variables — both linters enforce this.
