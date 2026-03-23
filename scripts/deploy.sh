#!/bin/bash

# Backup and Deploy Script
echo "Creating backup and preparing deployment..."

# Create backup
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="backup_${TIMESTAMP}"
mkdir -p $BACKUP_DIR

# Backup important files
cp -r backend/ $BACKUP_DIR/
cp -r frontend/ $BACKUP_DIR/
cp -r docs/ $BACKUP_DIR/
cp README.md $BACKUP_DIR/
cp .gitignore $BACKUP_DIR/

echo "Backup created in $BACKUP_DIR"

# Clean temporary files
find . -name "*.log" -delete
find . -name "*.tmp" -delete
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null
find . -name ".pytest_cache" -type d -exec rm -rf {} + 2>/dev/null
find . -name "*.pyc" -delete

echo "Temporary files cleaned"
echo "Project is ready for deployment!"