.DEFAULT_GOAL := help

.PHONY: help
help:
	@echo "Usage: make <target>"
	@echo ""
	@echo "  format-check     Check code formatting with black and isort"
	@echo "  format-fix       Auto-format code with black and isort"
	@echo "  lint-check       Run flake8 for lint checks"
	@echo "  type-check       Run mypy for static type checks"
	@echo "  docstring-check  Check for missing docstrings using pydocstyle"
	@echo "  test             Run gameplay regression tests"
	@echo "  static-check     Run all static analysis checks"

.PHONY: format-check
format-check:
	poetry run black --check src/
	poetry run isort --check-only --profile black src/

.PHONY: format-fix
format-fix:
	poetry run black src/
	poetry run isort --profile black src/

.PHONY: lint-check
lint-check:
	poetry run flake8 --max-line-length=88 src/

.PHONY: type-check
type-check:
	poetry run mypy src/

.PHONY: docstring-check
docstring-check:
	poetry run pydocstyle src/

.PHONY: static-check
static-check: format-check lint-check type-check docstring-check

.PHONY: test
test:
	python -m unittest discover -s tests
