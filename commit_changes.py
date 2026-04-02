#!/usr/bin/env python
"""
Verification and commit script for evaluation criteria enhancements.
"""
import subprocess
import sys

def run_cmd(cmd):
    """Execute a command and return output."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout + result.stderr
    except Exception as e:
        return str(e)

# Stage all changes
print("Staging changes...")
print(run_cmd("git add -A"))

print("\nChecking status...")
print(run_cmd("git status"))

print("\nCommitting changes...")
print(run_cmd('git commit -m "Enhance code quality and documentation: add docstrings to all routes, expand README with error handling, validation rules, and troubleshooting"'))

print("\nPushing to GitHub...")
print(run_cmd("git push origin main"))

print("\nDone!")
