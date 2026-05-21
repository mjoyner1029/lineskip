#!/bin/bash

# LineSkip Test Installation and Execution Script
# This script installs dependencies and runs the test suite

set -e  # Exit on error

echo "======================================"
echo "  LineSkip Backend Test Suite Setup  "
echo "======================================"
echo ""

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "Error: requirements.txt not found. Please run from lineskip-backend directory."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ] && [ ! -d "venv" ]; then
    echo "⚠️  No virtual environment found. Creating one..."
    python3 -m venv .venv
fi

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
pip install -q -r requirements-dev.txt

echo "✓ Dependencies installed"
echo ""

# Run tests
echo "======================================"
echo "  Running Test Suite                 "
echo "======================================"
echo ""

# Run tests with coverage
pytest --cov=src --cov-report=html --cov-report=term-missing -v

echo ""
echo "======================================"
echo "  Test Suite Complete                "
echo "======================================"
echo ""
echo "📊 Coverage report: htmlcov/index.html"
echo ""
echo "Available commands:"
echo "  make test              - Run all tests"
echo "  make test-unit         - Run unit tests only"
echo "  make test-integration  - Run integration tests only"
echo "  make test-cov          - Run with coverage"
echo "  make lint              - Run linting"
echo "  make format            - Format code"
echo ""
