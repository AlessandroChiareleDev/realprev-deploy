#!/usr/bin/env bash
# Build script for Render.com deployment
set -o pipefail

echo "=== Build Started ==="
echo "Python version: $(python --version)"
echo "Pip version: $(pip --version)"
echo "Working directory: $(pwd)"
echo "====================="

# Upgrade pip first to avoid issues
pip install --upgrade pip

# Install dependencies
echo "=== Installing dependencies ==="
pip install -r requirements.txt

BUILD_STATUS=$?

if [ $BUILD_STATUS -ne 0 ]; then
    echo "=== BUILD FAILED ==="
    echo "pip install exited with code $BUILD_STATUS"
    exit $BUILD_STATUS
fi

echo "=== Installed packages ==="
pip list --format=columns | head -40
echo "=== Build Complete ==="
