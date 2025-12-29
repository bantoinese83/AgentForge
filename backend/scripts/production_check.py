#!/usr/bin/env python3
"""
Production readiness check script.
Validates all aspects of production deployment.
"""
import sys
import os
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has required variables."""
    env_file = Path(".env")
    required_vars = [
        "OPENAI_API_KEY",
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "SECRET_KEY",
        "ENVIRONMENT",
    ]
    
    if not env_file.exists():
        print("❌ ERROR: .env file not found")
        return False
    
    missing_vars = []
    with open(env_file) as f:
        env_content = f.read()
        for var in required_vars:
            if f"{var}=" not in env_content:
                missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ ERROR: Missing required environment variables: {', '.join(missing_vars)}")
        return False
    
    print("✅ .env file exists with required variables")
    return True

def check_database_connection():
    """Check database connectivity."""
    try:
        from app.db.session import get_supabase_client
        
        supabase = get_supabase_client()
        # Simple query to verify connection
        supabase.table("teams").select("id").limit(1).execute()
        
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ ERROR: Database connection failed: {e}")
        return False

def check_uploads_directory():
    """Check uploads directory exists and is writable."""
    from app.core.config import settings
    
    upload_dir = Path(settings.upload_dir)
    try:
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Test write
        test_file = upload_dir / ".test_write"
        test_file.write_text("test")
        test_file.unlink()
        
        print("✅ Uploads directory is writable")
        return True
    except Exception as e:
        print(f"❌ ERROR: Uploads directory check failed: {e}")
        return False

def check_logging():
    """Check logging configuration."""
    try:
        from app.core.logging_config import get_logger
        
        logger = get_logger(__name__)
        logger.info("test_log_message")
        
        print("✅ Logging is configured")
        return True
    except Exception as e:
        print(f"❌ ERROR: Logging check failed: {e}")
        return False

def main():
    """Run all production readiness checks."""
    print("🚀 Running production readiness checks...\n")
    
    checks = [
        ("Environment File", check_env_file),
        ("Database Connection", check_database_connection),
        ("Uploads Directory", check_uploads_directory),
        ("Logging", check_logging),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n📋 Checking {name}...")
        try:
            results.append(check_func())
        except Exception as e:
            print(f"❌ ERROR: {name} check failed with exception: {e}")
            results.append(False)
    
    print("\n" + "="*50)
    if all(results):
        print("✅ All production readiness checks passed!")
        return 0
    else:
        print("❌ Some checks failed. Review the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

