#!/usr/bin/env python3
"""
Example usage of the social_fetcher.py tool
Demonstrates different ways to use the social media fetcher.
"""

import subprocess
import sys
import os

def run_example(platform, username, keyword, output_file=None, verbose=False):
    """Run an example social_fetcher command."""
    cmd = [
        "python", "social_fetcher.py", 
        "--platform", platform,
        "--username", username,
        "--keyword", keyword
    ]
    
    if output_file:
        cmd.extend(["--output", output_file])
    
    if verbose:
        cmd.append("--verbose")
    
    print(f"🚀 Running: {' '.join(cmd)}")
    print("=" * 50)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        print("STDOUT:")
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        print(f"Exit code: {result.returncode}")
        
    except Exception as e:
        print(f"Error running command: {e}")
    
    print("=" * 50)
    print()

def main():
    """Run various examples."""
    print("📱 Social Media Fetcher - Example Usage")
    print("=" * 50)
    print()
    
    print("ℹ️  Note: These examples will show warnings about missing dependencies.")
    print("   Install dependencies with: pip install -r requirements.txt")
    print()
    
    # Example 1: X (Twitter) - will show warnings but demonstrate the CLI
    print("📋 Example 1: X (Twitter) Posts")
    run_example("x", "elonmusk", "AI", "elon_ai_posts.json")
    
    # Example 2: Medium - will show warnings but demonstrate the CLI
    print("📋 Example 2: Medium Articles")
    run_example("medium", "towardsdatascience", "python", "medium_python.json")
    
    # Example 3: LinkedIn with verbose output
    print("📋 Example 3: LinkedIn Posts (Verbose)")
    run_example("linkedin", "johndoe", "technology", "linkedin_tech.json", verbose=True)
    
    # Example 4: Show help
    print("📋 Example 4: Help Documentation")
    subprocess.run(["python", "social_fetcher.py", "--help"])
    
    print("\n✅ Example usage complete!")
    print("💡 To use with real data, install dependencies:")
    print("   pip install -r requirements.txt")

if __name__ == "__main__":
    main()