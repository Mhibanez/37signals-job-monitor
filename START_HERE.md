# 🚀 START HERE - Coding Agent Kickoff Prompt

## Your Mission

You are tasked with building a **cross-platform Python job monitoring system** that automatically checks for IT/Helpdesk job postings and sends notifications. This is a production system that will run unattended on a user's machine.

## Project Location

Working directory: `/home/rmaadmin/Projects/Job script`

## What You Need to Do

Build a complete, production-ready Python application following the specifications in this folder. The user wants a **hands-off solution** - they will configure it once and let it run automatically.

## Your Roadmap

### 1. **READ THE DOCUMENTATION FIRST** (5 minutes)
   - Read `PROJECT_PLAN.md` - understand the architecture and requirements
   - Read `TODO.md` - this is your development checklist
   - Read `CODING_INSTRUCTIONS.md` - detailed implementation instructions

### 2. **SETUP PROJECT STRUCTURE** (10 minutes)
   Start with Phase 1 from TODO.md:
   - Create directory structure: `src/`, `tests/`, `logs/`, `scheduler_setup/`
   - Create `requirements.txt` with all dependencies
   - Create `config.example.json` with template configuration
   - Create `.gitignore` file
   - Create basic README.md

### 3. **BUILD CORE MODULES** (2-3 hours)
   Follow Phase 2 from TODO.md in this order:
   1. `src/config.py` - Configuration management
   2. `src/database.py` - SQLite job history tracking
   3. `src/job_fetcher.py` - Fetch and parse XML feed
   4. `src/job_filter.py` - Filter for IT/Helpdesk jobs
   5. `src/notifier.py` - Desktop + email notifications
   6. `src/job_monitor.py` - Main orchestration script

   **IMPORTANT**: Follow the exact specifications in `CODING_INSTRUCTIONS.md` for each module.

### 4. **CREATE SCHEDULER SCRIPTS** (30 minutes)
   Phase 3 from TODO.md:
   - `scheduler_setup/setup_cron.sh` - Linux/macOS automation
   - `scheduler_setup/setup_windows_task.ps1` - Windows automation

### 5. **WRITE TESTS** (1 hour)
   Phase 4 from TODO.md:
   - Unit tests for each module
   - Integration test for full workflow
   - Use mocking for external dependencies

### 6. **DOCUMENTATION** (30 minutes)
   Phase 5 from TODO.md:
   - Complete README.md with setup instructions
   - Add docstrings to all code
   - Document Gmail app password setup

### 7. **TESTING & POLISH** (1 hour)
   Phase 6 from TODO.md:
   - Test manually with `--test` and `--dry-run` flags
   - Verify error handling
   - Check all quality gates

## Critical Requirements

### Must-Haves:
- ✅ Works on Windows, macOS, and Linux
- ✅ Fetches from: https://37signals.com/feed/jobs.xml
- ✅ Filters for IT/Helpdesk (excludes developer/coding jobs)
- ✅ Sends desktop notifications AND emails
- ✅ Prevents duplicate notifications using SQLite
- ✅ Runs via system scheduler (cron/Task Scheduler) at 6am and 6pm
- ✅ Configuration via `config.json` (email settings, etc.)
- ✅ Comprehensive error handling and logging
- ✅ Never crashes - handles all errors gracefully

### Code Quality Standards:
- PEP 8 compliant
- Type hints on all functions
- Docstrings on all classes and methods
- No hardcoded credentials or paths
- All errors logged with detail
- Exit codes: 0 = success, 1 = error

## Key Technical Details

### Keywords for Filtering:
**Include**: "IT support", "helpdesk", "help desk", "technical support", "desktop support", "sysadmin", "systems administrator", "IT specialist", "support technician"

**Exclude**: "developer", "engineer", "programmer", "software engineer", "full stack", "frontend", "backend", "devops", "coding"

### Dependencies:
- `requests` - HTTP requests
- `feedparser` - Parse RSS/XML
- `plyer` - Cross-platform desktop notifications
- Built-in: `sqlite3`, `smtplib`, `email`, `json`, `logging`, `argparse`

### Gmail Setup:
- SMTP: smtp.gmail.com:587 with TLS
- Requires app-specific password (not regular password)
- Document this clearly in README

### Database Schema:
```sql
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    posted_date TEXT,
    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notified INTEGER DEFAULT 0
);
```

## Testing Instructions

Once you've built the system, the user should be able to:

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Copy and configure**:
   ```bash
   cp config.example.json config.json
   # Edit config.json with email settings
   ```

3. **Test run**:
   ```bash
   python src/job_monitor.py --test
   ```

4. **Set up scheduler**:
   ```bash
   # Linux/macOS
   ./scheduler_setup/setup_cron.sh

   # Windows
   powershell ./scheduler_setup/setup_windows_task.ps1
   ```

## Success Criteria

Your implementation is complete when:
- ✅ All checkboxes in TODO.md are completed
- ✅ All quality gates in CODING_INSTRUCTIONS.md pass
- ✅ Script runs successfully with `--test` flag
- ✅ Desktop notification appears
- ✅ Email is received
- ✅ Database is created and populated
- ✅ Logs show detailed execution info
- ✅ README has clear setup instructions
- ✅ Unit tests pass
- ✅ Code follows all style guidelines

## Project Management Notes

- **Use the TODO.md checklist** - check off items as you complete them
- **Follow the implementation order** - dependencies matter
- **Test each module** as you build it - don't wait until the end
- **Ask questions** if requirements are unclear
- **Log everything** - the user needs visibility when running unattended

## Common Pitfalls to Avoid

1. ❌ Don't skip error handling - network and email failures WILL happen
2. ❌ Don't use print() - use logging instead
3. ❌ Don't hardcode paths - use config or relative paths
4. ❌ Don't commit config.json - only config.example.json
5. ❌ Don't assume the XML feed format - handle missing fields
6. ❌ Don't let one notification failure block the other
7. ❌ Don't skip the --test and --dry-run modes
8. ❌ Don't forget platform differences (paths, notifications)

## Getting Started Command

Begin by creating the project structure:

```bash
cd "/home/rmaadmin/Projects/Job script"

# Create directories
mkdir -p src tests logs scheduler_setup

# Create __init__.py files
touch src/__init__.py tests/__init__.py

# Start with requirements.txt
# Then config.example.json
# Then .gitignore
# Then begin coding modules in order
```

## Questions?

If anything is unclear:
1. Check CODING_INSTRUCTIONS.md for detailed implementation guidance
2. Check PROJECT_PLAN.md for architecture decisions
3. Ask the project manager (user) for clarification

---

## 🎯 Your First Task

**Create the project structure and requirements.txt file.** Follow Phase 1 from TODO.md.

Start now! The user is waiting for a working job monitoring system. Good luck! 🚀
