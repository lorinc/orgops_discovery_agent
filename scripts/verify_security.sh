#!/bin/bash
#
# Security Verification Script
# Checks that sensitive files are properly gitignored before committing
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Security Verification Script${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

# Check if git is initialized
if [ ! -d .git ]; then
    echo -e "${YELLOW}⚠️  Git repository not initialized yet${NC}"
    echo -e "${YELLOW}   This is fine - run this script after 'git init'${NC}"
    echo ""
fi

# Function to check if file/pattern is in gitignore
check_pattern() {
    local pattern=$1
    local description=$2
    
    if [ -d .git ]; then
        # If git is initialized, use git check-ignore
        if git check-ignore -q "$pattern" 2>/dev/null; then
            echo -e "${GREEN}✅ $description${NC}"
            return 0
        else
            echo -e "${RED}❌ $description (NOT IGNORED!)${NC}"
            return 1
        fi
    else
        # If git not initialized, just check if pattern exists in .gitignore
        if grep -F "$pattern" .gitignore >/dev/null 2>&1; then
            echo -e "${GREEN}✅ $description (pattern in .gitignore)${NC}"
            return 0
        else
            echo -e "${RED}❌ $description (pattern not in .gitignore!)${NC}"
            return 1
        fi
    fi
}

# Check critical patterns
echo -e "${BLUE}Checking .gitignore patterns...${NC}"
echo ""

FAILED=0

# Critical patterns that must be in .gitignore
echo "Core Patterns:"
check_pattern ".env" "Environment files (.env)" || FAILED=1
check_pattern ".env.*" "Environment file variants (.env.*)" || FAILED=1
check_pattern "*.env" "All .env files (*.env)" || FAILED=1

echo ""
echo "Infrastructure Patterns:"
check_pattern ".old_project" "Symbolic link to old project" || FAILED=1
check_pattern "infrastructure/old_deployment/" "Old deployment directory" || FAILED=1
check_pattern "**/keys/" "All keys directories" || FAILED=1
check_pattern "**/*-key.json" "All key JSON files" || FAILED=1
check_pattern "**/*credentials*.json" "All credentials files" || FAILED=1

echo ""
echo "Documentation Patterns:"
check_pattern "infrastructure/GCP_INFRASTRUCTURE.md" "GCP infrastructure docs" || FAILED=1
check_pattern "infrastructure/INFRASTRUCTURE_INVENTORY.md" "Infrastructure inventory" || FAILED=1
check_pattern "infrastructure/SETUP_SUMMARY.md" "Setup summary" || FAILED=1
check_pattern "infrastructure/QUICK_REFERENCE.md" "Quick reference" || FAILED=1
check_pattern "infrastructure/SECURITY_AUDIT.md" "Security audit" || FAILED=1

echo ""
echo -e "${BLUE}================================${NC}"

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All sensitive files are properly protected!${NC}"
    echo ""
    echo -e "${GREEN}Safe to proceed with git operations.${NC}"
    exit 0
else
    echo -e "${RED}❌ SECURITY ISSUE: Some sensitive files are not protected!${NC}"
    echo ""
    echo -e "${RED}DO NOT commit until this is fixed!${NC}"
    echo ""
    echo "Review .gitignore and ensure all sensitive files are listed."
    exit 1
fi
