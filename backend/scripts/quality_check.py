#!/usr/bin/env python3
"""
Quality check script for AgentForge backend
Runs all quality checks: linting, formatting, type checking, tests
"""
import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and return success status"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} passed")
        if result.stdout:
            print(result.stdout)
        return True
    else:
        print(f"❌ {description} failed")
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr)
        return False

def main():
    """Run all quality checks"""
    print("AgentForge Backend - Quality Check")
    print("="*60)
    
    checks = [
        ("black --check app/ tests/ --line-length=100", "Code Formatting (Black)"),
        ("flake8 app/ tests/ --max-line-length=100 --extend-ignore=E203,E266,E501,W503", "Linting (Flake8)"),
        ("mypy app/ --ignore-missing-imports", "Type Checking (MyPy)"),
        ("pytest tests/ -v", "Tests (Pytest)"),
    ]
    
    results = []
    for cmd, desc in checks:
        success = run_command(cmd, desc)
        results.append((desc, success))
    
    # Summary
    print(f"\n{'='*60}")
    print("Quality Check Summary")
    print(f"{'='*60}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for desc, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {desc}")
    
    print(f"\nTotal: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All quality checks passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} check(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())

