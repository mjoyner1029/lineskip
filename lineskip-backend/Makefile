# Makefile for LineSkip Backend Development

.PHONY: help install test test-unit test-integration test-cov lint format clean run migrate

# Default target
help:
	@echo "LineSkip Backend - Available Commands:"
	@echo ""
	@echo "  make install          - Install all dependencies"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make test-cov         - Run tests with coverage report"
	@echo "  make test-watch       - Run tests in watch mode"
	@echo "  make lint             - Run linting checks"
	@echo "  make format           - Format code with black and isort"
	@echo "  make type-check       - Run mypy type checking"
	@echo "  make security         - Run security checks"
	@echo "  make clean            - Clean up generated files"
	@echo "  make run              - Run development server"
	@echo "  make migrate          - Run database migrations"
	@echo "  make pre-commit       - Install pre-commit hooks"
	@echo ""

# Installation
install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

install-prod:
	pip install -r requirements.txt

# Testing
test:
	pytest

test-unit:
	pytest -m unit

test-integration:
	pytest -m integration

test-cov:
	pytest --cov=src --cov-report=html --cov-report=term-missing
	@echo "Coverage report generated in htmlcov/index.html"

test-watch:
	pytest-watch

test-verbose:
	pytest -vv -s

test-debug:
	pytest -vv -s --pdb

# Code quality
lint:
	flake8 src tests --max-line-length=100 --extend-ignore=E203,W503
	black --check src tests
	isort --check-only src tests

format:
	black src tests
	isort src tests

type-check:
	mypy src --ignore-missing-imports

security:
	bandit -r src -ll
	safety check --file requirements.txt

# Pre-commit hooks
pre-commit:
	pip install pre-commit
	pre-commit install

pre-commit-run:
	pre-commit run --all-files

# Clean
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf coverage.xml
	rm -rf dist
	rm -rf build

# Development
run:
	python src/app.py

migrate:
	flask db upgrade

migrate-create:
	@read -p "Enter migration message: " msg; \
	flask db migrate -m "$$msg"

migrate-down:
	flask db downgrade

# Database
db-reset:
	rm -f instance/lineskip.db
	flask db upgrade

# Quick checks before commit
check: format lint test-unit
	@echo "✓ All checks passed!"

# CI/CD simulation
ci: lint type-check security test-cov
	@echo "✓ CI checks complete!"
