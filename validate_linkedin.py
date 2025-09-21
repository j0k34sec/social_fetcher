#!/usr/bin/env python3
"""
LinkedIn Username Validator
Helps validate LinkedIn usernames before using with social_fetcher.py
"""

import requests
import sys
from urllib.parse import urlparse

def validate_linkedin_username(username):
    """Validate if a LinkedIn username is accessible."""
    print(f"🔍 Validating LinkedIn username: '{username}'")
    print("=" * 50)
    
    # Clean username (remove @ if present)
    clean_username = username.strip().lstrip('@')
    
    # Build profile URL
    profile_url = f"https://www.linkedin.com/in/{clean_username}/"
    print(f"Profile URL: {profile_url}")
    
    try:
        # Check if URL is accessible (basic check)
        response = requests.get(profile_url, timeout=10, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Profile appears to be accessible")
            print(f"✅ Use this username: {clean_username}")
            
            # Check if it looks like a real profile
            if "linkedin.com/in/" in response.url:
                print("✅ Confirmed LinkedIn profile format")
            else:
                print("⚠️  Redirected - might be a different type of page")
                
        elif response.status_code == 404:
            print("❌ Profile not found (404)")
            print("💡 Check if username is correct")
            
        elif response.status_code == 403:
            print("⚠️  Access forbidden (403)")
            print("💡 Profile might be private or restricted")
            
        else:
            print(f"⚠️  Unexpected response: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {str(e)}")
        print("💡 Check your internet connection")
    
    print("\n" + "=" * 50)
    return clean_username

def extract_username_from_url(url):
    """Extract username from full LinkedIn URL."""
    try:
        # Parse the URL
        parsed = urlparse(url)
        
        if 'linkedin.com' in parsed.netloc:
            path_parts = parsed.path.strip('/').split('/')
            if len(path_parts) >= 2 and path_parts[0] == 'in':
                return path_parts[1]
        
        return None
    except:
        return None

def main():
    """Main function."""
    print("🔗 LinkedIn Username Validator")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        input_value = sys.argv[1]
    else:
        input_value = input("Enter LinkedIn username or full profile URL: ").strip()
    
    if not input_value:
        print("❌ No input provided")
        sys.exit(1)
    
    # Check if it's a full URL
    if input_value.startswith('http'):
        print(f"📋 Extracting username from URL: {input_value}")
        username = extract_username_from_url(input_value)
        if username:
            print(f"✅ Extracted username: {username}")
        else:
            print("❌ Could not extract username from URL")
            sys.exit(1)
    else:
        username = input_value
    
    # Validate the username
    validated_username = validate_linkedin_username(username)
    
    print("\n🚀 Ready to use with social_fetcher:")
    print(f"python social_fetcher.py --platform linkedin --username \"{validated_username}\" --keyword \"your_keyword\"")

if __name__ == "__main__":
    main()