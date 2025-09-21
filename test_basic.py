#!/usr/bin/env python3
"""
Basic test script for social_fetcher.py
Tests core functionality without external dependencies.
"""

import json
import os
import sys
from unittest.mock import Mock, patch

# Import our module
from social_fetcher import SocialFetcher

def test_keyword_matching():
    """Test the keyword matching functionality."""
    print("🧪 Testing keyword matching...")
    
    fetcher = SocialFetcher("x", "testuser", "Python", "test.json")
    
    # Test cases
    test_cases = [
        ("I love Python programming!", True),
        ("Learning PYTHON is fun", True),
        ("Check out this python script", True),
        ("Java is also great", False),
        ("", False),
        ("python", True),
        ("PYTHON", True),
    ]
    
    for text, expected in test_cases:
        result = fetcher._matches_keyword(text)
        assert result == expected, f"Failed for '{text}': expected {expected}, got {result}"
    
    print("✅ Keyword matching tests passed!")

def test_html_cleaning():
    """Test HTML tag removal."""
    print("🧪 Testing HTML cleaning...")
    
    fetcher = SocialFetcher("medium", "testuser", "test", "test.json")
    
    test_cases = [
        ("<p>Hello world</p>", "Hello world"),
        ("Plain text", "Plain text"),
        ("<div><span>Nested <b>tags</b></span></div>", "Nested tags"),
        ("", ""),
        ("Text with <br> breaks", "Text with  breaks"),
    ]
    
    for html, expected in test_cases:
        result = fetcher._clean_html(html)
        assert result == expected, f"Failed for '{html}': expected '{expected}', got '{result}'"
    
    print("✅ HTML cleaning tests passed!")

def test_json_output():
    """Test JSON output functionality."""
    print("🧪 Testing JSON output...")
    
    fetcher = SocialFetcher("x", "testuser", "test", "test_output.json")
    
    # Mock posts data
    test_posts = [
        {
            "content": "This is a test post with test keyword",
            "date": "2024-09-21",
            "url": "https://example.com/1"
        },
        {
            "content": "Another TEST post",
            "date": "2024-09-20",
            "url": "https://example.com/2"
        }
    ]
    
    # Save results
    fetcher.save_results(test_posts)
    
    # Verify file was created and content is correct
    assert os.path.exists("test_output.json"), "Output file was not created"
    
    with open("test_output.json", 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    assert data["platform"] == "x"
    assert data["username"] == "testuser"
    assert data["keyword"] == "test"
    assert len(data["results"]) == 2
    assert data["results"][0]["content"] == "This is a test post with test keyword"
    
    # Clean up
    os.remove("test_output.json")
    
    print("✅ JSON output tests passed!")

def test_platform_validation():
    """Test that unsupported platforms are handled correctly."""
    print("🧪 Testing platform validation...")
    
    fetcher = SocialFetcher("invalid_platform", "testuser", "test", "test.json")
    posts = fetcher.fetch_posts()
    
    assert posts == [], "Invalid platform should return empty list"
    
    print("✅ Platform validation tests passed!")

def test_mock_medium_functionality():
    """Test Medium RSS parsing with mocked feedparser."""
    print("🧪 Testing Medium functionality (mocked)...")
    
    # Mock feedparser
    mock_entry1 = Mock()
    mock_entry1.title = "Python Tutorial for Beginners"
    mock_entry1.summary = "Learn Python programming from scratch"
    mock_entry1.link = "https://medium.com/@test/python-tutorial"
    mock_entry1.published_parsed = (2024, 9, 21, 12, 0, 0, 0, 0, 0)
    
    mock_entry2 = Mock()
    mock_entry2.title = "JavaScript Best Practices"
    mock_entry2.summary = "How to write better JavaScript code"
    mock_entry2.link = "https://medium.com/@test/js-practices"
    mock_entry2.published_parsed = (2024, 9, 20, 12, 0, 0, 0, 0, 0)
    
    mock_feed = Mock()
    mock_feed.bozo = False
    mock_feed.entries = [mock_entry1, mock_entry2]
    
    with patch('social_fetcher.feedparser') as mock_feedparser:
        mock_feedparser.parse.return_value = mock_feed
        
        fetcher = SocialFetcher("medium", "testuser", "python", "test.json")
        posts = fetcher.fetch_medium_posts()
        
        assert len(posts) == 1, f"Expected 1 post, got {len(posts)}"
        assert "Python Tutorial" in posts[0]["title"]
        assert posts[0]["date"] == "2024-09-21"
    
    print("✅ Medium functionality tests passed!")

def run_all_tests():
    """Run all tests."""
    print("🚀 Starting basic functionality tests...\n")
    
    try:
        test_keyword_matching()
        test_html_cleaning()
        test_json_output()
        test_platform_validation()
        test_mock_medium_functionality()
        
        print("\n🎉 All tests passed! The social_fetcher tool is working correctly.")
        print("📝 Next steps:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Run the tool with real data")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()