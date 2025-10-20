# Job Script - Project Plan

## Project Overview
A cross-platform Python script that monitors IT/Helpdesk job postings from 37signals and sends desktop + email notifications at 6am and 6pm daily.

## Requirements
- **Platform Support**: Windows, macOS, Linux
- **Job Source**: https://37signals.com/feed/jobs.xml (RSS/XML feed)
- **Job Filter**: IT and Helpdesk positions only (exclude coding/development jobs)
- **Schedule**: Check twice daily at 6:00 AM and 6:00 PM local time
- **Notifications**:
  - Desktop push notifications
  - Email notifications via Gmail SMTP
- **Duplicate Prevention**: Track previously seen jobs using SQLite database
- **Configuration**: User settings stored in JSON config file
- **Execution**: Use system task scheduler (cron/Task Scheduler)

## Architecture

### Core Components

1. **Job Fetcher Module** (`job_fetcher.py`)
   - Fetch and parse XML feed from 37signals
   - Extract job title, description, location, link, posting date
   - Handle network errors and timeouts gracefully

2. **Job Filter Module** (`job_filter.py`)
   - Keyword-based filtering for IT/Helpdesk positions
   - Include keywords: "IT", "helpdesk", "help desk", "technical support", "systems administrator", "sysadmin", "IT support", "desktop support", "infrastructure"
   - Exclude keywords: "developer", "engineer", "programmer", "coding", "software engineer", "full stack", "frontend", "backend", "devops"
   - Case-insensitive matching
   - Check both job title and description

3. **Database Module** (`database.py`)
   - SQLite database to store job history
   - Schema: jobs table (job_id, title, url, posted_date, first_seen, notified)
   - Functions: check if job is new, mark job as notified
   - Handle database initialization and migrations

4. **Notification Module** (`notifier.py`)
   - **Desktop Notifications**:
     - Windows: Use `plyer` or `win10toast`
     - macOS: Use `pync` or `osascript`
     - Linux: Use `notify-send` via subprocess or `plyer`
   - **Email Notifications**:
     - Gmail SMTP (smtp.gmail.com:587)
     - TLS encryption
     - HTML formatted email with job details
     - Handle authentication with app-specific passwords

5. **Configuration Module** (`config.py`)
   - Load/validate JSON configuration file
   - Configuration structure:
     ```json
     {
       "email": {
         "smtp_server": "smtp.gmail.com",
         "smtp_port": 587,
         "sender_email": "your-email@gmail.com",
         "sender_password": "app-specific-password",
         "recipient_email": "recipient@example.com"
       },
       "database": {
         "path": "./jobs.db"
       },
       "notifications": {
         "desktop_enabled": true,
         "email_enabled": true
       }
     }
     ```
   - Validate required fields on startup
   - Provide clear error messages for missing config

6. **Main Script** (`job_monitor.py`)
   - Entry point that orchestrates all modules
   - Workflow:
     1. Load configuration
     2. Initialize database
     3. Fetch jobs from feed
     4. Filter for IT/Helpdesk positions
     5. Check against database for new jobs
     6. Send notifications for new jobs
     7. Update database
     8. Log results
   - Command line arguments: `--config`, `--test`, `--dry-run`
   - Logging to file and console

7. **Setup/Installation Scripts**
   - `setup.py` or `requirements.txt` for dependencies
   - Platform-specific scheduler setup instructions
   - README with installation and configuration steps

## File Structure
```
Job script/
├── README.md
├── PROJECT_PLAN.md
├── TODO.md
├── requirements.txt
├── config.example.json
├── src/
│   ├── __init__.py
│   ├── job_monitor.py (main entry point)
│   ├── job_fetcher.py
│   ├── job_filter.py
│   ├── database.py
│   ├── notifier.py
│   └── config.py
├── tests/
│   ├── __init__.py
│   ├── test_job_fetcher.py
│   ├── test_job_filter.py
│   ├── test_database.py
│   └── test_notifier.py
├── logs/
│   └── .gitkeep
└── scheduler_setup/
    ├── setup_cron.sh (Linux/macOS)
    └── setup_windows_task.ps1 (Windows)
```

## Dependencies
- `requests` - HTTP requests for fetching XML feed
- `feedparser` - Parse RSS/XML feeds
- `plyer` - Cross-platform desktop notifications
- `python-dotenv` - Optional: for environment variables
- Standard library: `sqlite3`, `smtplib`, `email`, `json`, `logging`, `argparse`, `datetime`

## Scheduler Setup

### Linux/macOS (cron)
```bash
# Run at 6:00 AM and 6:00 PM daily
0 6,18 * * * /usr/bin/python3 /path/to/job_monitor.py --config /path/to/config.json >> /path/to/logs/cron.log 2>&1
```

### Windows (Task Scheduler)
- Create two tasks: one for 6:00 AM, one for 6:00 PM
- Action: Run Python script with config argument
- Trigger: Daily at specified time
- Run whether user is logged in or not (optional)

## Error Handling
- Network failures: Log error, don't crash
- Invalid XML: Log error, skip processing
- Email failures: Log error, still try desktop notification
- Desktop notification failures: Log error, don't block email
- Database errors: Log error, provide fallback or exit gracefully

## Logging Strategy
- Log file: `logs/job_monitor_YYYY-MM-DD.log`
- Log levels: INFO for normal operations, WARNING for recoverable errors, ERROR for failures
- Log entries: timestamp, level, message
- Rotate logs monthly or by size (10MB)

## Testing Strategy
- Unit tests for each module
- Mock external dependencies (HTTP requests, SMTP, system notifications)
- Test XML parsing with sample feed data
- Test filtering logic with various job titles/descriptions
- Test database operations (insert, query, duplicate detection)

## Security Considerations
- Never commit config.json with real credentials
- Use app-specific passwords for Gmail (not main account password)
- Store config file with restricted permissions (chmod 600 on Unix)
- Sanitize job descriptions in notifications (prevent injection)
- Validate URLs before including in notifications

## Future Enhancements (Out of Scope)
- Web dashboard to view job history
- Multiple job sources
- Custom keyword configuration per user
- SMS notifications
- Slack/Discord webhooks
- Machine learning for better job classification
