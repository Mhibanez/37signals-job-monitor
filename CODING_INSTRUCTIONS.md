# Coding Instructions for Development Agent

## Overview
You are implementing a cross-platform Python job monitoring system. Follow these instructions carefully to ensure quality, maintainability, and reliability.

## General Guidelines

### Code Style
- Follow PEP 8 style guide strictly
- Use 4 spaces for indentation (no tabs)
- Maximum line length: 100 characters
- Use meaningful variable and function names
- Add docstrings to all classes and public methods (Google style)
- Use type hints for function parameters and return values

### Python Version
- Target Python 3.7+ for broad compatibility
- Use f-strings for string formatting
- Avoid deprecated libraries or functions

### Project Structure Enforcement
- Keep all source code in `src/` directory
- Keep all tests in `tests/` directory
- Never put credentials in code files
- Use relative imports within the package

## Module-Specific Instructions

### 1. Config Module (`src/config.py`)

**Purpose**: Load and validate configuration from JSON file

**Requirements**:
```python
class ConfigLoader:
    """Loads and validates configuration from JSON file."""

    def __init__(self, config_path: str):
        """Initialize with path to config file."""
        pass

    def load(self) -> dict:
        """Load and validate configuration. Raise exception if invalid."""
        pass

    def get(self, key: str, default=None):
        """Get config value by dot-notation key (e.g., 'email.smtp_server')."""
        pass
```

**Implementation Notes**:
- Validate that all required keys exist: `email.smtp_server`, `email.smtp_port`, `email.sender_email`, `email.sender_password`, `email.recipient_email`
- Provide helpful error messages: "Missing required config: email.sender_email"
- Support nested key access with dot notation: `config.get('email.smtp_server')`
- Raise `ConfigError` (custom exception) for validation failures
- Don't crash on missing optional keys (like `notifications.desktop_enabled`)

**Error Handling**:
- Catch `FileNotFoundError` and provide clear message
- Catch `json.JSONDecodeError` and show which line is invalid
- Validate email format with regex
- Validate port is integer between 1-65535

---

### 2. Database Module (`src/database.py`)

**Purpose**: Store and query job history using SQLite

**Schema**:
```sql
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    posted_date TEXT,
    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notified INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_job_id ON jobs(job_id);
CREATE INDEX IF NOT EXISTS idx_url ON jobs(url);
```

**Requirements**:
```python
class JobDatabase:
    """Manages SQLite database for job tracking."""

    def __init__(self, db_path: str):
        """Initialize database connection and create tables."""
        pass

    def is_job_seen(self, job_id: str) -> bool:
        """Check if job has been seen before."""
        pass

    def add_job(self, job_id: str, title: str, url: str, posted_date: str = None) -> bool:
        """Add new job to database. Return True if added, False if duplicate."""
        pass

    def mark_notified(self, job_id: str) -> None:
        """Mark job as notified."""
        pass

    def close(self) -> None:
        """Close database connection."""
        pass
```

**Implementation Notes**:
- Use context managers for database connections (`with` statements)
- Use parameterized queries to prevent SQL injection
- Create database file and tables if they don't exist
- Use `job_id` from feed as unique identifier (or generate hash from URL if not available)
- Implement proper connection cleanup in `close()` or `__del__()`
- Add logging for database operations (INFO level)

**Error Handling**:
- Catch `sqlite3.Error` and log detailed error
- If database is corrupted, log error and optionally recreate
- Handle unique constraint violations gracefully
- Return False for add operations that fail due to duplicates

---

### 3. Job Fetcher Module (`src/job_fetcher.py`)

**Purpose**: Fetch and parse XML job feed from 37signals

**Requirements**:
```python
class JobFetcher:
    """Fetches and parses job feed from 37signals."""

    def __init__(self, feed_url: str, timeout: int = 30):
        """Initialize with feed URL and timeout."""
        self.feed_url = feed_url
        self.timeout = timeout

    def fetch_jobs(self) -> list[dict]:
        """Fetch and parse jobs. Return list of job dictionaries."""
        pass
```

**Job Dictionary Structure**:
```python
{
    'job_id': 'unique-identifier-or-hash',
    'title': 'IT Support Specialist',
    'description': 'Full job description text...',
    'url': 'https://37signals.com/jobs/12345',
    'posted_date': '2025-10-19',  # or None if not available
}
```

**Implementation Notes**:
- Use `requests` library with timeout: `requests.get(url, timeout=self.timeout)`
- Add User-Agent header: `'User-Agent': 'JobMonitor/1.0 (Python)'`
- Use `feedparser` library to parse XML/RSS: `feedparser.parse(response.content)`
- Extract fields from each entry:
  - `job_id`: Try `entry.id` or `entry.guid`, fallback to hash of URL
  - `title`: `entry.title`
  - `description`: `entry.description` or `entry.summary`
  - `url`: `entry.link`
  - `posted_date`: Try `entry.published` or `entry.updated`, parse to YYYY-MM-DD
- Handle missing fields by setting to None or empty string
- Return empty list on failure (don't crash)

**Error Handling**:
- Catch `requests.RequestException` for network errors
- Catch `requests.Timeout` specifically
- Log all errors at ERROR level with details
- Retry once on timeout
- Return empty list if feed can't be fetched

**Testing Hook**:
- Add method `_parse_feed(content)` to allow testing with local XML files

---

### 4. Job Filter Module (`src/job_filter.py`)

**Purpose**: Filter jobs to find IT/Helpdesk positions

**Requirements**:
```python
class JobFilter:
    """Filters jobs based on keywords."""

    def __init__(self, include_keywords: list[str] = None, exclude_keywords: list[str] = None):
        """Initialize with keyword lists."""
        pass

    def matches_criteria(self, job: dict) -> bool:
        """Check if single job matches IT/Helpdesk criteria."""
        pass

    def filter_jobs(self, jobs: list[dict]) -> list[dict]:
        """Filter list of jobs, return only matches."""
        pass
```

**Default Keywords**:
```python
INCLUDE_KEYWORDS = [
    'it support', 'helpdesk', 'help desk', 'technical support',
    'tech support', 'desktop support', 'systems administrator',
    'sysadmin', 'system administrator', 'it administrator',
    'network administrator', 'infrastructure', 'it specialist',
    'support specialist', 'it technician', 'support technician'
]

EXCLUDE_KEYWORDS = [
    'developer', 'engineer', 'programmer', 'software engineer',
    'full stack', 'frontend', 'front-end', 'backend', 'back-end',
    'devops', 'web developer', 'mobile developer', 'data engineer',
    'machine learning', 'ai engineer', 'coding', 'programming'
]
```

**Implementation Notes**:
- Search in both `title` and `description` fields
- Use case-insensitive matching: `text.lower()`
- A job matches if:
  - At least ONE include keyword is found AND
  - NO exclude keywords are found
- Use word boundaries where possible to avoid partial matches
- Log filtered-out jobs at DEBUG level
- Log matched jobs at INFO level

**Matching Logic**:
```python
def matches_criteria(self, job: dict) -> bool:
    text = f"{job.get('title', '')} {job.get('description', '')}".lower()

    # Check exclude keywords first (faster rejection)
    for keyword in self.exclude_keywords:
        if keyword.lower() in text:
            return False

    # Check include keywords
    for keyword in self.include_keywords:
        if keyword.lower() in text:
            return True

    return False
```

---

### 5. Notification Module (`src/notifier.py`)

**Purpose**: Send desktop and email notifications

**Requirements**:
```python
class Notifier:
    """Sends desktop and email notifications."""

    def __init__(self, config: dict):
        """Initialize with configuration."""
        pass

    def send_desktop_notification(self, title: str, message: str, url: str = None) -> bool:
        """Send desktop notification. Return True if successful."""
        pass

    def send_email_notification(self, jobs: list[dict]) -> bool:
        """Send email with list of new jobs. Return True if successful."""
        pass

    def notify(self, jobs: list[dict]) -> dict:
        """Send all enabled notifications. Return status dict."""
        pass
```

**Desktop Notifications**:
- Use `plyer` library: `from plyer import notification`
- Example:
```python
from plyer import notification
notification.notify(
    title='New IT Job',
    message='IT Support Specialist at 37signals',
    app_name='Job Monitor',
    timeout=10
)
```
- Catch all exceptions (desktop notifications can fail silently)
- Log success at INFO, failure at WARNING
- Return False on failure, don't crash

**Email Notifications**:
- Use `smtplib` and `email.mime` from standard library
- Connect to Gmail SMTP: `smtp.gmail.com:587`
- Use TLS: `server.starttls()`
- Create HTML email with table of jobs
- Include: Job title (linked), description preview (first 200 chars), posted date
- Email subject: "New IT/Helpdesk Jobs - [count] openings found"
- Retry up to 3 times on failure with 2-second delay

**HTML Email Template**:
```html
<html>
<body>
<h2>New IT/Helpdesk Job Openings</h2>
<p>Found {count} new jobs matching your criteria:</p>
<table border="1" cellpadding="10" style="border-collapse: collapse;">
  <tr>
    <th>Job Title</th>
    <th>Posted Date</th>
  </tr>
  <!-- For each job -->
  <tr>
    <td><a href="{url}">{title}</a></td>
    <td>{posted_date}</td>
  </tr>
</table>
<p><small>Sent by Job Monitor</small></p>
</body>
</html>
```

**Error Handling**:
- Catch `smtplib.SMTPException` for email errors
- Catch `smtplib.SMTPAuthenticationError` specifically (bad credentials)
- Log detailed error messages
- Don't let email failure block desktop notification

---

### 6. Main Script (`src/job_monitor.py`)

**Purpose**: Orchestrate all modules and execute main workflow

**Requirements**:
```python
def setup_logging(log_dir: str = './logs') -> None:
    """Configure logging to file and console."""
    pass

def main(config_path: str, test_mode: bool = False, dry_run: bool = False) -> int:
    """Main execution function. Return exit code."""
    pass

if __name__ == '__main__':
    # Parse arguments and call main()
    pass
```

**Command Line Arguments**:
```python
parser = argparse.ArgumentParser(description='Monitor 37signals for IT/Helpdesk jobs')
parser.add_argument('--config', default='./config.json', help='Path to config file')
parser.add_argument('--test', action='store_true', help='Test mode: send notifications even if no new jobs')
parser.add_argument('--dry-run', action='store_true', help='Fetch and filter jobs but don\'t send notifications')
```

**Main Workflow**:
1. Setup logging (file: `logs/job_monitor_YYYY-MM-DD.log`, console: INFO level)
2. Load configuration (exit with code 1 if fails)
3. Initialize database (exit with code 1 if fails)
4. Log script start with timestamp
5. Fetch jobs from feed
6. Filter for IT/Helpdesk jobs
7. For each filtered job:
   - Check if job is new (not in database)
   - If new, add to notification list
8. If new jobs found (or test mode):
   - Send notifications (unless dry-run mode)
   - Add jobs to database
   - Mark as notified
9. Log summary: "Found X jobs, Y matched filter, Z new jobs, notifications sent"
10. Return exit code 0 on success, 1 on error

**Logging Configuration**:
```python
import logging
from datetime import datetime

log_dir = './logs'
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f'job_monitor_{datetime.now():%Y-%m-%d}.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
```

**Error Handling**:
- Wrap entire main() in try/except
- Catch specific exceptions first, then general Exception
- Log all errors with traceback
- Return appropriate exit code
- Ensure database connection is closed in finally block

---

## Testing Instructions

### Unit Test Requirements
Each module must have corresponding test file:
- Use `unittest` or `pytest` framework
- Aim for 80%+ code coverage
- Mock external dependencies (HTTP requests, SMTP, database, file system)

### Test Files to Create

**tests/test_config.py**:
- Test valid config loading
- Test missing required fields
- Test malformed JSON
- Test missing file

**tests/test_database.py**:
- Use in-memory database (`:memory:`)
- Test table creation
- Test adding jobs
- Test duplicate detection
- Test querying jobs

**tests/test_job_fetcher.py**:
- Mock HTTP requests with `responses` or `unittest.mock`
- Test successful fetch and parse
- Test timeout handling
- Test invalid XML
- Use sample XML feed for parsing tests

**tests/test_job_filter.py**:
- Test various job titles (IT support, developer, etc.)
- Test keyword matching
- Test case insensitivity
- Test edge cases (empty description, no title)

**tests/test_notifier.py**:
- Mock SMTP server
- Mock desktop notification library
- Test email formatting
- Test authentication errors
- Test notification success/failure

### Integration Test
Create `tests/test_integration.py`:
- Test full workflow with mock feed
- Verify jobs are added to database
- Verify notifications are called
- Test multiple runs (ensure duplicates aren't notified)

---

## Common Pitfalls to Avoid

1. **Hardcoding Paths**: Always use config for paths, or make relative to script location
2. **Ignoring Timezones**: Be consistent with UTC or local time for job posting dates
3. **Not Closing Resources**: Always close database connections and file handles
4. **Poor Error Messages**: Be specific - "Failed to connect to Gmail SMTP server at smtp.gmail.com:587 - check credentials"
5. **Missing Imports**: Import all standard library modules explicitly
6. **Platform-Specific Code**: Test path separators (`os.path.join`), avoid Windows-only or Unix-only commands
7. **Silent Failures**: Always log errors, even if you handle them gracefully
8. **Credential Exposure**: Never log passwords or tokens
9. **Blocking Operations**: Add timeouts to all network requests
10. **Assuming Feed Format**: Gracefully handle missing/extra fields in XML

---

## File Creation Order (Recommended)

1. Create directory structure first
2. `requirements.txt` - defines dependencies
3. `config.example.json` - template configuration
4. `.gitignore` - protect secrets
5. `src/config.py` - foundational module
6. `src/database.py` - data persistence
7. `src/job_fetcher.py` - external data source
8. `src/job_filter.py` - business logic
9. `src/notifier.py` - user-facing output
10. `src/job_monitor.py` - orchestration
11. Tests for each module (as you create them)
12. Scheduler scripts
13. README.md - user documentation

---

## Quality Gates

Before considering the module complete:
- [ ] All functions have docstrings
- [ ] All errors are caught and logged
- [ ] No print statements (use logging instead)
- [ ] No hardcoded credentials or paths
- [ ] Type hints on all function signatures
- [ ] Unit tests exist and pass
- [ ] Manual testing completed
- [ ] Code follows PEP 8
- [ ] No TODOs or FIXMEs in code

---

## Resources

- Gmail SMTP setup: https://support.google.com/accounts/answer/185833 (App Passwords)
- Cron syntax: https://crontab.guru/
- Windows Task Scheduler: Use `schtasks` command or PowerShell `Register-ScheduledTask`
- feedparser docs: https://feedparser.readthedocs.io/
- plyer docs: https://plyer.readthedocs.io/

---

## Final Notes

This is a production system that will run unattended. Prioritize:
1. **Reliability** - Must not crash, even on errors
2. **Observability** - Comprehensive logging for debugging
3. **Security** - Protect credentials, validate inputs
4. **Maintainability** - Clean code, clear structure
5. **Usability** - Helpful error messages, easy setup

Good luck!
