#!/usr/bin/env python3
"""
Python Version Compatibility Checker for Social Media Fetcher
Checks which features are available with your Python version.
"""

import sys
import platform

def check_python_version():
    """Check Python version and feature compatibility."""
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    print("🐍 Python Version Compatibility Check")
    print("=" * 40)
    print(f"Python Version: {version_str}")
    print(f"Platform: {platform.system()} {platform.release()}")
    print()
    
    # Check basic compatibility
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7+ is required")
        return False
    
    print("✅ Python version is compatible")
    print()
    
    # Check feature compatibility
    print("📋 Feature Compatibility:")
    print("-" * 25)
    
    # Core features (always work)
    print("✅ CLI Interface: Available")
    print("✅ JSON Output: Available")
    print("✅ Keyword Filtering: Available")
    
    # Platform-specific features
    if version.major == 3 and version.minor >= 13:
        print("⚠️  X (Twitter): Limited (snscrape incompatible)")
        print("   → Consider using Python 3.11 or 3.12 for full X support")
    else:
        print("✅ X (Twitter): Available (with snscrape)")
    
    print("✅ Medium: Available")
    print("✅ LinkedIn: Available (with playwright)")
    print()
    
    # Check optional dependencies
    print("📦 Optional Dependencies:")
    print("-" * 25)
    
    dependencies = [
        ("snscrape", "X (Twitter) scraping"),
        ("feedparser", "Medium RSS parsing"),
        ("playwright", "LinkedIn web scraping"),
        ("rich", "Pretty terminal output")
    ]
    
    for dep_name, description in dependencies:
        try:
            if dep_name == "snscrape":
                # Special handling for snscrape Python 3.13+ issue
                import snscrape.modules.twitter
                print(f"✅ {dep_name}: Installed - {description}")
            else:
                __import__(dep_name)
                print(f"✅ {dep_name}: Installed - {description}")
        except ImportError:
            print(f"❌ {dep_name}: Not installed - {description}")
        except AttributeError as e:
            if "find_module" in str(e):
                print(f"⚠️  {dep_name}: Incompatible with Python {version_str} - {description}")
            else:
                print(f"❌ {dep_name}: Error loading - {description}")
    
    print()
    
    # Recommendations
    print("💡 Recommendations:")
    print("-" * 18)
    
    if version.major == 3 and version.minor >= 13:
        print("• For full X (Twitter) support, consider using Python 3.11 or 3.12")
        print("• Medium and LinkedIn platforms work perfectly with your Python version")
    else:
        print("• Your Python version supports all features")
        print("• Install missing dependencies with: pip install -r requirements.txt")
    
    print("• Run 'python social_fetcher.py --help' to see usage options")
    
    return True

def main():
    """Main function."""
    try:
        check_python_version()
    except Exception as e:
        print(f"Error checking compatibility: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()