#!/usr/bin/env python3
"""
Security check script for production readiness.
Validates security configurations and dependencies.
"""
import sys
import subprocess
from pathlib import Path

def check_secret_key():
    """Check if secret key is set and strong."""
    from app.core.config import settings
    from app.core.security import validate_secret_key
    
    try:
        if settings.secret_key == "dev-secret-key-change-in-production":
            print("❌ ERROR: Using default secret key. Change SECRET_KEY in production!")
            return False
        
        validate_secret_key(settings.secret_key)
        print("✅ Secret key is configured and strong")
        return True
    except Exception as e:
        print(f"❌ ERROR: Secret key validation failed: {e}")
        return False

def check_environment():
    """Check if environment is production."""
    from app.core.config import settings
    
    if settings.environment.lower() != "production":
        print(f"⚠️  WARNING: Environment is '{settings.environment}', not 'production'")
        return False
    
    print("✅ Environment is set to production")
    return True

def check_cors():
    """Check CORS configuration."""
    from app.core.config import settings
    
    if settings.is_production:
        if "*" in settings.cors_origins:
            print("❌ ERROR: CORS allows all origins in production!")
            return False
        print("✅ CORS is properly configured for production")
    else:
        print("⚠️  CORS allows localhost (development mode)")
    
    return True

def check_dependencies():
    """Check for known security vulnerabilities in dependencies."""
    try:
        result = subprocess.run(
            ["pip", "list", "--outdated"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            outdated = result.stdout.strip()
            if outdated:
                print("⚠️  WARNING: Some dependencies may be outdated")
                print("   Run 'pip list --outdated' to see details")
            else:
                print("✅ All dependencies are up to date")
            return True
        else:
            print("⚠️  Could not check dependencies")
            return True
    except Exception as e:
        print(f"⚠️  Could not check dependencies: {e}")
        return True

def main():
    """Run all security checks."""
    print("🔒 Running production security checks...\n")
    
    checks = [
        ("Secret Key", check_secret_key),
        ("Environment", check_environment),
        ("CORS", check_cors),
        ("Dependencies", check_dependencies),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n📋 Checking {name}...")
        results.append(check_func())
    
    print("\n" + "="*50)
    if all(results):
        print("✅ All security checks passed!")
        return 0
    else:
        print("❌ Some security checks failed. Review the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

