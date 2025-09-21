#!/usr/bin/env python3
"""
Social Media Post Fetcher
A command-line tool to fetch and filter posts from X (Twitter), Medium, and LinkedIn.
"""

import argparse
import json
import re
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

try:
    import snscrape.modules.twitter as sntwitter
except (ImportError, AttributeError) as e:
    if "find_module" in str(e):
        logger.warning("snscrape is incompatible with Python 3.13+. X (Twitter) functionality will be unavailable.")
        logger.warning("Consider using Python 3.11 or 3.12 for full snscrape support.")
    else:
        logger.warning("snscrape not installed. X (Twitter) functionality will be unavailable.")
    sntwitter = None

try:
    import feedparser
except ImportError:
    logger.warning("feedparser not installed. Medium functionality will be unavailable.")
    feedparser = None

try:
    from rich.console import Console
    from rich.table import Table
    from rich import print as rich_print
    console = Console()
    RICH_AVAILABLE = True
except ImportError:
    logger.warning("rich not installed. Terminal output will be plain text.")
    console = None
    RICH_AVAILABLE = False

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    logger.warning("playwright not installed. LinkedIn functionality will be unavailable.")
    PLAYWRIGHT_AVAILABLE = False


class SocialFetcher:
    """Main class for fetching social media posts."""
    
    def __init__(self, platform: str, username: str, keyword: str, output: str = "results.json"):
        self.platform = platform.lower()
        self.username = username
        self.keyword = keyword.lower()
        self.output = output
        self.results = []
    
    def fetch_x_posts(self) -> List[Dict[str, Any]]:
        """Fetch posts from X (Twitter) using snscrape."""
        if not sntwitter:
            logger.error("snscrape is not installed. Cannot fetch X posts.")
            return []
        
        posts = []
        try:
            logger.info(f"Fetching X posts for @{self.username}...")
            
            # Use snscrape to get user tweets
            for i, tweet in enumerate(sntwitter.TwitterSearchScraper(f'from:{self.username}').get_items()):
                if i >= 100:  # Limit to 100 recent tweets
                    break
                
                content = tweet.rawContent or tweet.content or ""
                if self._matches_keyword(content):
                    post_data = {
                        "content": content,
                        "date": tweet.date.strftime("%Y-%m-%d") if tweet.date else "Unknown",
                        "url": tweet.url or f"https://x.com/{self.username}/status/{tweet.id}"
                    }
                    posts.append(post_data)
                    
        except Exception as e:
            logger.error(f"Error fetching X posts: {str(e)}")
            
        return posts
    
    def fetch_medium_posts(self) -> List[Dict[str, Any]]:
        """Fetch articles from Medium RSS feed."""
        if not feedparser:
            logger.error("feedparser is not installed. Cannot fetch Medium posts.")
            return []
        
        posts = []
        try:
            logger.info(f"Fetching Medium articles for @{self.username}...")
            
            # Medium RSS feed URL
            feed_url = f"https://medium.com/feed/@{self.username}"
            feed = feedparser.parse(feed_url)
            
            if feed.bozo:
                logger.warning("RSS feed might be malformed or user doesn't exist.")
            
            for entry in feed.entries:
                title = entry.title if hasattr(entry, 'title') else ""
                summary = entry.summary if hasattr(entry, 'summary') else ""
                
                # Check if keyword matches in title or summary
                if self._matches_keyword(title) or self._matches_keyword(summary):
                    # Parse date
                    date_str = "Unknown"
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        date_str = datetime(*entry.published_parsed[:6]).strftime("%Y-%m-%d")
                    
                    post_data = {
                        "title": title,
                        "summary": self._clean_html(summary),
                        "date": date_str,
                        "url": entry.link if hasattr(entry, 'link') else ""
                    }
                    posts.append(post_data)
                    
        except Exception as e:
            logger.error(f"Error fetching Medium posts: {str(e)}")
            
        return posts
    
    def fetch_linkedin_posts(self) -> List[Dict[str, Any]]:
        """Fetch posts from LinkedIn using Playwright (headless) with ethical practices."""
        if not PLAYWRIGHT_AVAILABLE:
            logger.error("playwright is not installed. Cannot fetch LinkedIn posts.")
            return []
        
        posts = []
        try:
            logger.info(f"Fetching LinkedIn posts for {self.username}... (using ethical scraping practices)")
            logger.info("Note: LinkedIn actively blocks scraping. Results may be limited.")
            
            with sync_playwright() as p:
                # Launch browser with realistic settings
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-blink-features=AutomationControlled'
                    ]
                )
                
                # Create page with realistic user agent and viewport
                page = browser.new_page(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080}
                )
                
                # Add reasonable delays to appear more human-like
                profile_url = f"https://www.linkedin.com/in/{self.username}/"
                logger.info(f"Navigating to: {profile_url}")
                
                try:
                    # Navigate with timeout
                    page.goto(profile_url, timeout=30000, wait_until='networkidle')
                    
                    # Human-like delay after page load
                    page.wait_for_timeout(2000 + (hash(self.username) % 3000))  # 2-5 second random delay
                    
                    # Check for LinkedIn login or access restrictions
                    if page.url != profile_url and 'linkedin.com/authwall' in page.url:
                        logger.warning("LinkedIn is requesting login. Public profile may not be accessible.")
                        return []
                    
                    if 'linkedin.com/in/' not in page.url:
                        logger.warning("Redirected away from profile. User may not exist or profile is restricted.")
                        return []
                    
                    # Try to find activity/posts sections with more comprehensive selectors
                    post_selectors = [
                        'article[data-urn*="activity"]',
                        '.feed-shared-update-v2',
                        '.activity-shares-container',
                        '.pv-profile-section__section-info',
                        '.pv-recent-activity-section',
                        '[data-test-id="recent-activity"]',
                        '.recent-activity'
                    ]
                    
                    found_posts = False
                    for i, selector in enumerate(post_selectors):
                        try:
                            logger.debug(f"Trying selector {i+1}/{len(post_selectors)}: {selector}")
                            
                            # Wait for potential content with timeout
                            try:
                                page.wait_for_selector(selector, timeout=5000)
                            except:
                                continue  # Selector not found, try next
                            
                            elements = page.query_selector_all(selector)
                            logger.debug(f"Found {len(elements)} elements with selector: {selector}")
                            
                            if elements:
                                found_posts = True
                                # Respectful processing with delays
                                processed_count = 0
                                for element in elements:
                                    if processed_count >= 10:  # Strict limit
                                        break
                                        
                                    try:
                                        # Small delay between processing elements
                                        page.wait_for_timeout(500)
                                        
                                        text_content = element.inner_text().strip()
                                        if text_content and len(text_content) > 10:  # Minimum content check
                                            if self._matches_keyword(text_content):
                                                # Trim content if too long
                                                content = text_content[:200] + "..." if len(text_content) > 200 else text_content
                                                
                                                # Try to extract date if available
                                                date_str = "Unknown"
                                                try:
                                                    date_element = element.query_selector('[datetime], time, .time-ago')
                                                    if date_element:
                                                        date_text = date_element.get_attribute('datetime') or date_element.inner_text()
                                                        if date_text:
                                                            date_str = date_text[:10]  # Basic date extraction
                                                except:
                                                    pass
                                                
                                                post_data = {
                                                    "content": content,
                                                    "date": date_str,
                                                    "url": profile_url  # Use profile URL as fallback
                                                }
                                                posts.append(post_data)
                                                processed_count += 1
                                                
                                                logger.debug(f"Found matching post: {content[:50]}...")
                                                
                                    except Exception as element_error:
                                        logger.debug(f"Error processing element: {element_error}")
                                        continue
                                
                                if processed_count > 0:
                                    logger.info(f"Successfully processed {processed_count} posts")
                                    break  # Found posts, no need to try other selectors
                                    
                        except Exception as selector_error:
                            logger.debug(f"Selector {selector} failed: {selector_error}")
                            continue
                    
                    if not found_posts:
                        logger.warning("No post content found. This could be due to:")
                        logger.warning("- Profile is private or restricted")
                        logger.warning("- No recent activity on the profile")
                        logger.warning("- LinkedIn's anti-bot measures")
                        logger.warning("- Changes in LinkedIn's page structure")
                    
                except Exception as navigation_error:
                    logger.error(f"Navigation error: {navigation_error}")
                    
                finally:
                    # Always close browser
                    browser.close()
                    
        except Exception as e:
            logger.error(f"Error fetching LinkedIn posts: {str(e)}")
            logger.warning("LinkedIn scraping is challenging due to anti-bot measures and changing DOM structure.")
            logger.info("This is expected behavior. Consider using Medium or X platforms for more reliable results.")
            
        if posts:
            logger.info(f"Successfully extracted {len(posts)} LinkedIn posts matching '{self.keyword}'")
        else:
            logger.info("No LinkedIn posts found. This is normal due to platform restrictions.")
            
        return posts
    
    def _matches_keyword(self, text: str) -> bool:
        """Check if text contains the keyword (case-insensitive)."""
        if not text:
            return False
        return re.search(self.keyword, text, re.IGNORECASE) is not None
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        import re
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text).strip()
    
    def fetch_posts(self) -> List[Dict[str, Any]]:
        """Fetch posts based on the selected platform."""
        if self.platform == "x":
            return self.fetch_x_posts()
        elif self.platform == "medium":
            return self.fetch_medium_posts()
        elif self.platform == "linkedin":
            return self.fetch_linkedin_posts()
        else:
            logger.error(f"Unsupported platform: {self.platform}")
            return []
    
    def display_results(self, posts: List[Dict[str, Any]]) -> None:
        """Display results in terminal with pretty formatting."""
        if not posts:
            print(f"🔎 No matching posts found for '{self.keyword}' in @{self.username}'s profile")
            return
        
        count = len(posts)
        print(f"🔎 Found {count} matching post{'s' if count != 1 else ''} for '{self.keyword}' in @{self.username}'s profile")
        print(f"Results saved to {self.output}\n")
        
        if RICH_AVAILABLE and console:
            # Rich formatting
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Date", style="cyan")
            
            if self.platform == "medium":
                table.add_column("Title", style="green")
                table.add_column("Summary", style="white")
            else:
                table.add_column("Content", style="white")
            
            table.add_column("URL", style="blue")
            
            for i, post in enumerate(posts):
                if self.platform == "medium":
                    table.add_row(
                        post.get("date", "Unknown"),
                        post.get("title", "")[:50] + "..." if len(post.get("title", "")) > 50 else post.get("title", ""),
                        post.get("summary", "")[:100] + "..." if len(post.get("summary", "")) > 100 else post.get("summary", ""),
                        post.get("url", "")
                    )
                else:
                    content = post.get("content", "")
                    table.add_row(
                        post.get("date", "Unknown"),
                        content[:100] + "..." if len(content) > 100 else content,
                        post.get("url", "")
                    )
            
            console.print(table)
        else:
            # Plain text formatting
            for i, post in enumerate(posts, 1):
                print(f"{i}️⃣ [{post.get('date', 'Unknown')}]", end=" ")
                
                if self.platform == "medium":
                    print(f"{post.get('title', 'No title')}")
                    if post.get('summary'):
                        print(f"   Summary: {post['summary'][:150]}{'...' if len(post.get('summary', '')) > 150 else ''}")
                else:
                    content = post.get('content', 'No content')
                    print(f"{content[:150]}{'...' if len(content) > 150 else ''}")
                
                print(f"🔗 {post.get('url', 'No URL')}\n")
    
    def save_results(self, posts: List[Dict[str, Any]]) -> None:
        """Save results to JSON file."""
        output_data = {
            "platform": self.platform,
            "username": self.username,
            "keyword": self.keyword,
            "fetch_time": datetime.now().isoformat(),
            "results": posts
        }
        
        try:
            with open(self.output, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Results saved to {self.output}")
        except Exception as e:
            logger.error(f"Error saving results: {str(e)}")
    
    def run(self) -> None:
        """Main execution method."""
        logger.info(f"Starting social media fetch: {self.platform} - @{self.username} - keyword: '{self.keyword}'")
        
        # Fetch posts
        posts = self.fetch_posts()
        
        # Display results
        self.display_results(posts)
        
        # Save results
        self.save_results(posts)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Fetch and filter social media posts by keyword",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python social_fetcher.py --platform x --username elonmusk --keyword "AI"
  python social_fetcher.py --platform medium --username towards-data-science --keyword "python"
  python social_fetcher.py --platform linkedin --username johndoe --keyword "technology" --output my_results.json
        """
    )
    
    parser.add_argument(
        "--platform",
        type=str,
        choices=["x", "medium", "linkedin"],
        required=True,
        help="Social media platform to fetch from"
    )
    
    parser.add_argument(
        "--username",
        type=str,
        required=True,
        help="Username/profile handle"
    )
    
    parser.add_argument(
        "--keyword",
        type=str,
        required=True,
        help="Keyword to search in posts (case-insensitive)"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="results.json",
        help="Output file name (default: results.json)"
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Create and run fetcher
    fetcher = SocialFetcher(
        platform=args.platform,
        username=args.username,
        keyword=args.keyword,
        output=args.output
    )
    
    try:
        fetcher.run()
    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()