# 🚀 Social Media Post Fetcher

A powerful Python command-line tool that fetches and filters posts from X (Twitter), Medium, and LinkedIn based on keywords.

## ✨ Features

- **Multi-platform support**: X (Twitter), Medium, LinkedIn
- **Keyword filtering**: Case-insensitive search through post content
- **Pretty terminal output**: Rich formatting with tables and colors
- **JSON export**: Save results in structured JSON format
- **Robust error handling**: Graceful handling of network issues and missing data

## 🛠️ Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager
- **Note**: For X (Twitter) functionality, Python 3.11 or 3.12 is recommended due to snscrape compatibility issues with Python 3.13+

### Install Dependencies

```bash
# Clone or download the project
cd social_fetcher

# Install required packages
pip install -r requirements.txt

# For Playwright (LinkedIn scraping), install browser dependencies
playwright install chromium
```

## 📋 Usage

### Basic Syntax
```bash
python social_fetcher.py --platform <PLATFORM> --username <USERNAME> --keyword <KEYWORD> [--output <FILE>]
```

### CLI Arguments

| Argument | Required | Type | Description |
|----------|----------|------|-------------|
| `--platform` | ✅ | string | Platform to fetch from: `x`, `medium`, or `linkedin` |
| `--username` | ✅ | string | Username/profile handle (without @) |
| `--keyword` | ✅ | string | Keyword to search in posts (case-insensitive) |
| `--output` | ❌ | string | Output JSON file name (default: `results.json`) |
| `--verbose` / `-v` | ❌ | flag | Enable verbose logging |

### Examples

**Fetch X (Twitter) posts:**
```bash
python social_fetcher.py --platform x --username elonmusk --keyword "AI"
```

**Fetch Medium articles:**
```bash
python social_fetcher.py --platform medium --username towardsdatascience --keyword "python"
```

**Fetch LinkedIn posts:**
```bash
# First, find the LinkedIn username from profile URL:
# https://www.linkedin.com/in/williamhgates/ → username: williamhgates
python social_fetcher.py --platform linkedin --username "williamhgates" --keyword "technology"

# Use the validator helper:
python validate_linkedin.py "https://www.linkedin.com/in/satya-nadella-3145136/"
```

**Enable verbose logging:**
```bash
python social_fetcher.py --platform x --username nasa --keyword "space" --verbose
```

## 📊 Output Format

### Terminal Output
The tool displays results in a beautiful table format (when `rich` is installed) or plain text:

```
🔎 Found 3 matching posts for 'AI' in @elonmusk's profile
Results saved to results.json

┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Date       ┃ Content                             ┃ URL                                       ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 2024-09-21 │ Just learned about AI in web apps! │ https://x.com/elonmusk/status/1234567890  │
│ 2024-07-13 │ AI researchers should get rewarded  │ https://x.com/elonmusk/status/1234567891  │
└────────────┴─────────────────────────────────────┴───────────────────────────────────────────┘
```

### JSON Output
Results are saved to a JSON file with this structure:

```json
{
  "platform": "x",
  "username": "elonmusk",
  "keyword": "AI",
  "fetch_time": "2024-09-21T19:18:19.123456",
  "results": [
    {
      "content": "Just learned about AI in web apps!",
      "date": "2024-09-21",
      "url": "https://x.com/elonmusk/status/1234567890"
    },
    {
      "content": "AI researchers should get rewarded for bug reports.",
      "date": "2024-07-13", 
      "url": "https://x.com/elonmusk/status/1234567891"
    }
  ]
}
```

## 🔧 Platform-Specific Notes

### X (Twitter)
- Uses `snscrape` library for data fetching
- Fetches up to 100 recent tweets
- Searches in tweet content/text
- No authentication required
- **Username format**: Just the handle (e.g., `elonmusk`)

### Medium
- Uses RSS feeds (`https://medium.com/feed/@USERNAME`)
- Searches in article titles and summaries
- Works with both individual users and publications
- No rate limits
- **Username format**: Medium handle (e.g., `towardsdatascience`)

### LinkedIn
- Uses Playwright for headless browser scraping
- **Note**: LinkedIn has strong anti-bot measures
- May require adjustments based on LinkedIn's changing structure
- Content is trimmed to 200 characters
- Success rate may vary
- **Username format**: Extract from profile URL

#### 🔍 Finding LinkedIn Username:
```
Profile URL: https://www.linkedin.com/in/williamhgates/
Username: williamhgates

Profile URL: https://www.linkedin.com/in/satya-nadella-3145136/
Username: satya-nadella-3145136
```

**Helper tool:**
```bash
python validate_linkedin.py "https://www.linkedin.com/in/username/"
```

## 🛡️ Error Handling

The tool includes comprehensive error handling for:
- Missing dependencies (graceful degradation)
- Network connectivity issues
- Invalid usernames/profiles
- Rate limiting
- Malformed data

If a required package is missing, the tool will warn you and disable that platform's functionality.

## 📦 Dependencies

| Package | Purpose | Required For |
|---------|---------|--------------|
| `snscrape` | X (Twitter) data fetching | X platform |
| `feedparser` | RSS feed parsing | Medium platform |
| `playwright` | Web scraping | LinkedIn platform |
| `rich` | Pretty terminal output | Enhanced display |

## 🚨 Troubleshooting

### Common Issues

**1. "snscrape not installed" error:**
```bash
pip install snscrape
```

**2. "playwright not installed" error:**
```bash
pip install playwright
playwright install chromium
```

**3. LinkedIn scraping not working:**
- LinkedIn frequently changes their DOM structure
- Anti-bot measures may block requests
- Try using a VPN or different network
- Consider using LinkedIn's official API for production use

**4. Empty results:**
- Check if the username exists on the platform
- Try a more common keyword
- Use `--verbose` flag to see detailed logs

**5. "snscrape is incompatible with Python 3.13+" warning:**
- This is a known issue with snscrape and Python 3.13+
- Solutions:
  - Use Python 3.11 or 3.12 for full X (Twitter) support
  - Or focus on Medium and LinkedIn platforms which work with all Python versions
  - Or wait for snscrape to be updated for Python 3.13+ compatibility

### Rate Limiting
- X: No explicit rate limits with snscrape
- Medium: RSS feeds are generally unrestricted
- LinkedIn: May have stricter limits; use reasonable delays

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is open source. Use responsibly and respect platform Terms of Service.

## ⚠️ Disclaimer

This tool is for educational and research purposes. Always respect:
- Platform Terms of Service
- Rate limits and usage policies  
- Privacy and data protection laws
- Ethical scraping practices

The tool maintainers are not responsible for misuse or violations of platform policies.