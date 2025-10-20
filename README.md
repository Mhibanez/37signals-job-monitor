# Job Monitor - Automated IT/Helpdesk Job Notifications

A cross-platform Python script that automatically monitors 37signals job postings for IT and Helpdesk positions and sends desktop + email notifications.

## Features

- ✅ **Cross-Platform**: Works on Windows, macOS, and Linux
- ✅ **Automated Monitoring**: Runs twice daily at 6:00 AM and 6:00 PM via system scheduler
- ✅ **Smart Filtering**: Focuses on IT/Helpdesk jobs, excludes developer/coding positions
- ✅ **Dual Notifications**: Desktop push notifications AND email alerts
- ✅ **No Duplicates**: SQLite database tracks job history to prevent repeat notifications
- ✅ **Reliable**: Comprehensive error handling and logging

## Prerequisites

- **Python 3.7+** (check with `python3 --version`)
- **Gmail account** with App Password enabled (for email notifications)
- **pip** (Python package manager)

## Quick Start

### 1. Install Dependencies

```bash
cd "/home/rmaadmin/Projects/Job script"
pip install -r requirements.txt
```

### 2. Configure Email Settings

```bash
# Copy the example config
cp config.example.json config.json

# Edit with your settings
nano config.json  # or use your preferred editor
```

**Important**: You need a Gmail **App Password**, not your regular password:
1. Go to your Google Account settings
2. Enable 2-Factor Authentication if not already enabled
3. Go to Security → App Passwords
4. Generate an app password for "Mail"
5. Use this 16-character password in `config.json`

**config.json example:**
```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "youremail@gmail.com",
    "sender_password": "your-16-char-app-password",
    "recipient_email": "youremail@gmail.com"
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

### 3. Test the Script

```bash
# Test mode - sends notification regardless of new jobs
python src/job_monitor.py --test

# Dry run - fetches jobs but doesn't send notifications
python src/job_monitor.py --dry-run
```

If you see a desktop notification and receive an email, you're all set! ✅

### 4. Set Up Automated Scheduling

#### **Linux/macOS (cron)**

```bash
# Open crontab editor
crontab -e

# Add this line (replace paths with your actual paths):
0 6,18 * * * /usr/bin/python3 /home/rmaadmin/Projects/Job\ script/src/job_monitor.py --config /home/rmaadmin/Projects/Job\ script/config.json >> /home/rmaadmin/Projects/Job\ script/logs/cron.log 2>&1
```

Or use the helper script:
```bash
bash scheduler_setup/setup_cron.sh
```

#### **Windows (Task Scheduler)**

Run PowerShell as Administrator:
```powershell
cd "C:\path\to\Job script"
.\scheduler_setup\setup_windows_task.ps1
```

Or manually:
1. Open Task Scheduler
2. Create Basic Task → "Job Monitor AM"
3. Trigger: Daily at 6:00 AM
4. Action: Start a program
   - Program: `C:\Python\python.exe` (your Python path)
   - Arguments: `C:\path\to\Job script\src\job_monitor.py --config C:\path\to\config.json`
5. Repeat for 6:00 PM task

## Usage

### Command Line Options

```bash
# Normal run (checks for new jobs, sends notifications)
python src/job_monitor.py

# Use custom config file
python src/job_monitor.py --config /path/to/config.json

# Test mode - sends notifications even if no new jobs
python src/job_monitor.py --test

# Dry run - fetch and filter but don't send notifications
python src/job_monitor.py --dry-run
```

### Viewing Logs

```bash
# View today's log
cat logs/job_monitor_2025-10-19.log

# Watch logs in real-time
tail -f logs/job_monitor_*.log

# View cron execution log (Linux/macOS)
cat logs/cron.log
```

### Database Management

The job history is stored in `jobs.db` (SQLite database).

```bash
# View database
sqlite3 jobs.db "SELECT * FROM jobs ORDER BY first_seen DESC LIMIT 10;"

# Clear all history (fresh start)
rm jobs.db
```

## How It Works

1. **Fetches** jobs from https://37signals.com/feed/jobs.xml
2. **Filters** for IT/Helpdesk keywords (excludes developer/coding jobs)
3. **Checks** against database to identify new jobs
4. **Notifies** via desktop notification and email
5. **Logs** all activity for troubleshooting

### Keywords Used for Filtering

**Include** (must contain at least one):
- IT support, helpdesk, help desk, technical support
- Desktop support, systems administrator, sysadmin
- IT specialist, support technician, infrastructure

**Exclude** (must not contain any):
- Developer, engineer, programmer, software engineer
- Full stack, frontend, backend, DevOps, coding

## Troubleshooting

### No notifications received

1. **Check config.json** - Ensure email/password are correct
2. **Test manually** - Run `python src/job_monitor.py --test`
3. **Check logs** - Look in `logs/job_monitor_*.log` for errors
4. **Verify Gmail App Password** - Regular password won't work with 2FA

### Desktop notifications not appearing

- **Linux**: Install `libnotify` - `sudo apt install libnotify-bin`
- **macOS**: Ensure Terminal has notification permissions in System Preferences
- **Windows**: Ensure notifications are enabled in Windows settings

### "Configuration file not found" error

```bash
# Make sure config.json exists
ls -la config.json

# If not, copy from example
cp config.example.json config.json
```

### SMTP Authentication Error

- Use an **App Password**, not your regular Gmail password
- Enable 2-Factor Authentication in Google Account
- Check that sender_email matches the account you generated the App Password for

### Cron job not running

```bash
# Verify cron entry
crontab -l | grep job_monitor

# Check cron service is running
sudo systemctl status cron  # Ubuntu/Debian
sudo systemctl status crond  # CentOS/RHEL

# Check cron logs
cat logs/cron.log
```

### Multiple notifications for same job

This shouldn't happen due to database tracking. If it does:
```bash
# Check database for duplicates
sqlite3 jobs.db "SELECT job_id, COUNT(*) FROM jobs GROUP BY job_id HAVING COUNT(*) > 1;"

# Reset database if corrupted
rm jobs.db
python src/job_monitor.py --dry-run  # Will recreate database
```

## Project Structure

```
Job script/
├── src/                      # Source code
│   ├── job_monitor.py        # Main script (entry point)
│   ├── config.py             # Configuration management
│   ├── database.py           # SQLite job tracking
│   ├── job_fetcher.py        # Fetch/parse XML feed
│   ├── job_filter.py         # Filter IT/Helpdesk jobs
│   └── notifier.py           # Desktop + email notifications
├── tests/                    # Unit tests
├── scheduler_setup/          # Automation scripts
│   ├── setup_cron.sh         # Linux/macOS scheduler
│   └── setup_windows_task.ps1 # Windows scheduler
├── logs/                     # Log files
├── config.example.json       # Template configuration
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Security Notes

- **Never commit config.json** - It contains your email password
- **Use App Passwords** - More secure than regular passwords
- **Restrict config.json permissions** - `chmod 600 config.json` on Linux/macOS
- **Review logs regularly** - Check for unauthorized access attempts

## Customization

### Change Monitoring Schedule

Edit the cron schedule or Task Scheduler triggers. Examples:

```bash
# Every 4 hours
0 */4 * * * /path/to/script

# Only weekdays at 9am and 5pm
0 9,17 * * 1-5 /path/to/script

# Every hour during business hours (9am-5pm, Mon-Fri)
0 9-17 * * 1-5 /path/to/script
```

### Customize Filter Keywords

Edit `src/job_filter.py` or add to `config.json`:

```json
{
  "filter": {
    "include_keywords": ["your", "custom", "keywords"],
    "exclude_keywords": ["unwanted", "terms"]
  }
}
```

### Disable Notifications

Edit `config.json`:

```json
{
  "notifications": {
    "desktop_enabled": false,  // Disable desktop
    "email_enabled": true       // Keep email only
  }
}
```

## Uninstalling

```bash
# Remove cron job (Linux/macOS)
crontab -e
# Delete the job_monitor line

# Remove Windows scheduled tasks
schtasks /delete /tn "Job Monitor AM"
schtasks /delete /tn "Job Monitor PM"

# Delete project folder
rm -rf "/home/rmaadmin/Projects/Job script"
```

## Support

For issues, check:
1. **Logs** - `logs/job_monitor_*.log`
2. **Configuration** - Verify `config.json` settings
3. **Dependencies** - Ensure all packages installed: `pip list`

## License

This project is for personal use. 37signals job feed is publicly accessible but respect their terms of service.

---

**Built with Python** | Cross-platform job monitoring made simple
