# Job Script - Development TODO List

## Phase 1: Project Setup & Structure
- [ ] Create directory structure (src/, tests/, logs/, scheduler_setup/)
- [ ] Create `requirements.txt` with all dependencies
- [ ] Create `config.example.json` with template configuration
- [ ] Create `.gitignore` file (exclude config.json, logs/, *.db, __pycache__, etc.)
- [ ] Create README.md with installation and usage instructions

## Phase 2: Core Module Development

### 2.1 Configuration Module (`src/config.py`)
- [ ] Create ConfigLoader class
- [ ] Implement JSON config file parsing
- [ ] Add validation for required fields (email, credentials, paths)
- [ ] Add method to get config values with defaults
- [ ] Add error handling for missing/malformed config files
- [ ] Add function to create default config from template

### 2.2 Database Module (`src/database.py`)
- [ ] Create JobDatabase class
- [ ] Implement SQLite connection and initialization
- [ ] Create schema with jobs table (columns: job_id PRIMARY KEY, title, url, posted_date, first_seen, notified)
- [ ] Implement `add_job()` method - insert new job record
- [ ] Implement `is_job_seen()` method - check if job exists by URL or unique identifier
- [ ] Implement `mark_notified()` method - update notified flag
- [ ] Implement `get_recent_jobs()` method - retrieve jobs from last N days
- [ ] Add proper connection cleanup and error handling
- [ ] Add database migration support (version tracking)

### 2.3 Job Fetcher Module (`src/job_fetcher.py`)
- [ ] Create JobFetcher class
- [ ] Implement `fetch_feed()` method using requests library
- [ ] Add timeout and retry logic for HTTP requests
- [ ] Parse XML feed using feedparser or xml.etree.ElementTree
- [ ] Extract job fields: title, description, link, posted_date, unique_id
- [ ] Handle missing or malformed fields gracefully
- [ ] Add user-agent header to requests
- [ ] Return structured job data (list of dictionaries)
- [ ] Add comprehensive error handling for network issues

### 2.4 Job Filter Module (`src/job_filter.py`)
- [ ] Create JobFilter class
- [ ] Define IT/Helpdesk include keywords list
- [ ] Define developer/coding exclude keywords list
- [ ] Implement `matches_criteria()` method for single job
- [ ] Check job title and description (case-insensitive)
- [ ] Return True if includes IT keywords AND excludes coding keywords
- [ ] Implement `filter_jobs()` method for list of jobs
- [ ] Add logging for filtered vs. matched jobs
- [ ] Make keywords configurable (load from config if present)

### 2.5 Notification Module (`src/notifier.py`)
- [ ] Create Notifier class with platform detection
- [ ] **Desktop Notifications:**
  - [ ] Implement cross-platform desktop notification using `plyer`
  - [ ] Add fallback for platform-specific issues
  - [ ] Format: "New IT/Helpdesk Job: [Job Title]"
  - [ ] Include job link in notification if supported
  - [ ] Add error handling for notification failures
- [ ] **Email Notifications:**
  - [ ] Implement Gmail SMTP connection (TLS on port 587)
  - [ ] Create email template (HTML format)
  - [ ] Include: job title, description excerpt, link, posted date
  - [ ] Implement `send_email()` method with authentication
  - [ ] Handle SMTP errors (auth failures, connection issues)
  - [ ] Add email sending retry logic (max 3 attempts)
- [ ] Create `send_notifications()` method that calls both desktop and email
- [ ] Log notification success/failure for each method

### 2.6 Main Script (`src/job_monitor.py`)
- [ ] Create main execution function
- [ ] Set up argparse for command line arguments:
  - [ ] `--config` - path to config file (default: ./config.json)
  - [ ] `--test` - test mode (send notifications regardless of new jobs)
  - [ ] `--dry-run` - fetch and filter but don't send notifications
- [ ] Set up logging configuration (file + console)
- [ ] Implement main workflow:
  - [ ] Load configuration
  - [ ] Initialize database
  - [ ] Fetch jobs from feed
  - [ ] Filter for IT/Helpdesk jobs
  - [ ] Check each job against database
  - [ ] Collect list of new jobs
  - [ ] Send notifications for new jobs
  - [ ] Add new jobs to database
  - [ ] Log summary (X jobs found, Y matched filter, Z new)
- [ ] Add try/except blocks for graceful error handling
- [ ] Exit with appropriate status codes (0 = success, 1 = error)

## Phase 3: Scheduler Setup Scripts

### 3.1 Linux/macOS Cron Setup (`scheduler_setup/setup_cron.sh`)
- [ ] Create bash script with cron configuration
- [ ] Detect Python installation path
- [ ] Detect script installation path
- [ ] Generate crontab entries for 6:00 AM and 6:00 PM
- [ ] Instructions to add to user's crontab
- [ ] Verify cron service is running
- [ ] Add logging configuration for cron output

### 3.2 Windows Task Scheduler Setup (`scheduler_setup/setup_windows_task.ps1`)
- [ ] Create PowerShell script for Task Scheduler configuration
- [ ] Create task for 6:00 AM execution
- [ ] Create task for 6:00 PM execution
- [ ] Configure task to run with highest privileges (if needed)
- [ ] Set working directory to script location
- [ ] Configure log output redirection
- [ ] Add error handling for existing tasks

### 3.3 Cross-Platform Setup Documentation
- [ ] Document manual cron setup (Linux/macOS)
- [ ] Document manual Task Scheduler setup (Windows)
- [ ] Add troubleshooting section
- [ ] Add instructions for testing scheduled execution

## Phase 4: Testing

### 4.1 Unit Tests
- [ ] `tests/test_config.py` - test config loading, validation, error handling
- [ ] `tests/test_database.py` - test all database operations with temp database
- [ ] `tests/test_job_fetcher.py` - mock HTTP requests, test parsing
- [ ] `tests/test_job_filter.py` - test filtering logic with sample jobs
- [ ] `tests/test_notifier.py` - mock notifications, test email formatting

### 4.2 Integration Testing
- [ ] Test full workflow with sample XML feed
- [ ] Test with actual 37signals feed (dry-run mode)
- [ ] Test email sending with real SMTP credentials
- [ ] Test desktop notifications on target platforms
- [ ] Test database persistence across multiple runs

### 4.3 Platform Testing
- [ ] Test on Windows 10/11
- [ ] Test on macOS (latest version)
- [ ] Test on Linux (Ubuntu/Debian)
- [ ] Test cron job execution
- [ ] Test Windows Task Scheduler execution

## Phase 5: Documentation

### 5.1 README.md
- [ ] Project description and features
- [ ] Prerequisites (Python version, system requirements)
- [ ] Installation instructions
- [ ] Configuration setup (Gmail app password, config.json)
- [ ] Usage instructions (running manually, testing)
- [ ] Scheduler setup instructions (per platform)
- [ ] Troubleshooting common issues
- [ ] FAQ section

### 5.2 Code Documentation
- [ ] Add docstrings to all classes and methods
- [ ] Add inline comments for complex logic
- [ ] Add type hints (Python 3.7+ annotations)
- [ ] Document expected config.json structure

### 5.3 User Guide
- [ ] How to get Gmail app-specific password
- [ ] How to customize keywords (if implemented)
- [ ] How to view logs
- [ ] How to test notifications
- [ ] How to uninstall/disable

## Phase 6: Polish & Deployment

- [ ] Add informative log messages throughout
- [ ] Ensure all errors are caught and logged
- [ ] Add version number to script
- [ ] Test with empty/invalid XML feeds
- [ ] Test with no internet connection
- [ ] Test with invalid email credentials
- [ ] Verify config.example.json is complete
- [ ] Final code review and cleanup
- [ ] Create release package (zip with all files)

## Quality Checklist

### Code Quality
- [ ] No hardcoded credentials or paths
- [ ] All functions have docstrings
- [ ] Consistent code style (PEP 8)
- [ ] No global variables (except constants)
- [ ] Proper error handling everywhere
- [ ] All user-facing messages are clear and helpful

### Security
- [ ] config.json is in .gitignore
- [ ] No credentials in logs
- [ ] File permissions documented (chmod 600 for config)
- [ ] Input validation for job data
- [ ] Safe HTML email rendering

### Reliability
- [ ] Script can run unattended
- [ ] Handles network failures gracefully
- [ ] Handles database corruption (recreates if needed)
- [ ] Logs all significant events
- [ ] Exit codes are meaningful

### Usability
- [ ] Clear setup instructions
- [ ] Example configuration provided
- [ ] Test mode for verification
- [ ] Helpful error messages
- [ ] Easy to customize keywords

## Notes for Coding Agent

1. **Use Standard Libraries Where Possible**: Minimize external dependencies. SQLite and smtplib are built-in.

2. **Cross-Platform Compatibility**: Test path separators, line endings, and platform-specific features.

3. **Error Messages**: Be specific. Instead of "Email failed", say "Failed to connect to SMTP server: [reason]".

4. **Logging**: Log at INFO level for normal operations, WARNING for issues that don't stop execution, ERROR for failures.

5. **Testing**: Don't skip the --test and --dry-run modes. They're essential for user verification.

6. **Gmail SMTP**: Document that users need "App Passwords" (not regular passwords) if 2FA is enabled.

7. **Keywords**: The IT/Helpdesk filtering is critical. Be generous with include keywords, strict with exclude keywords.

8. **Database Schema**: Keep it simple. The job_id or URL can serve as the primary key for duplicate detection.

9. **Feed Parsing**: The 37signals feed format may change. Build robust parsing that handles missing fields.

10. **Notifications**: Desktop notifications may fail in headless environments. Email should always work if configured correctly.
