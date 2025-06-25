#!/bin/bash
# CI Pre-Deployment Script for Literacy Assessment App
# This script performs checks before deploying to catch common errors

set -e  # Exit immediately if a command exits with a non-zero status

echo "===== STARTING PRE-DEPLOYMENT CHECKS ====="

# Step 1: Navigate to frontend directory
cd frontend
echo "Changed to frontend directory"

# Step 2: Install dependencies (if needed)
echo "Installing dependencies..."
npm ci

# Step 3: Lint check
echo "Running ESLint to check for coding errors..."
npm run lint
if [ $? -ne 0 ]; then
  echo "ESLint check failed! Fix the errors before deploying."
  exit 1
fi
echo "ESLint check passed."

# Step 4: Type check (if using TypeScript)
# Uncomment if/when migrating to TypeScript
# echo "Running TypeScript check..."
# npm run typecheck
# if [ $? -ne 0 ]; then
#   echo "TypeScript check failed! Fix type errors before deploying."
#   exit 1
# fi
# echo "TypeScript check passed."

# Step 5: Run tests
echo "Running tests..."
CI=true npm test -- --passWithNoTests
if [ $? -ne 0 ]; then
  echo "Tests failed! Fix failing tests before deploying."
  exit 1
fi
echo "Tests passed."

# Step 6: Build check
echo "Checking if build succeeds..."
npm run build
if [ $? -ne 0 ]; then
  echo "Build failed! Fix build errors before deploying."
  exit 1
fi
echo "Build succeeded."

# Step 7: Check for undefined function calls
echo "Checking for undefined functions..."
grep -r --include="*.js" --include="*.jsx" "[^a-zA-Z0-9_]processSubQuestionData[^a-zA-Z0-9_]" src/ | grep -v "function processSubQuestionData" || true
grep -r --include="*.js" --include="*.jsx" "[^a-zA-Z0-9_]ensureSentenceHighlightData[^a-zA-Z0-9_]" src/ | grep -v "function ensureSentenceHighlightData" || true
echo "Function check completed."

# Return to the root directory
cd ..
echo "Changed back to root directory"

echo "===== PRE-DEPLOYMENT CHECKS COMPLETED SUCCESSFULLY ====="
echo "The application is ready for deployment!"
exit 0 