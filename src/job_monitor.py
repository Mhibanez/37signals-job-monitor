
import argparse
import logging
import os
from datetime import datetime

from config import ConfigLoader, ConfigError
from database import JobDatabase
from job_fetcher import JobFetcher
from job_filter import JobFilter
from notifier import Notifier

def setup_logging(log_dir: str = './logs') -> None:
    """Configure logging to file and console."""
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

def main(config_path: str, test_mode: bool = False, dry_run: bool = False) -> int:
    """Main execution function. Return exit code."""
    try:
        setup_logging()
        logging.info("Job monitor starting...")

        config_loader = ConfigLoader(config_path)
        config = config_loader.config

        db = JobDatabase(config.get('database', {}).get('path', 'jobs.db'))
        fetcher = JobFetcher(feed_url="https://37signals.com/feed/jobs.xml")
        job_filter = JobFilter(
            include_keywords=config.get('filter', {}).get('include_keywords'),
            exclude_keywords=config.get('filter', {}).get('exclude_keywords')
        )
        notifier = Notifier(config)

        all_jobs = fetcher.fetch_jobs()
        filtered_jobs = job_filter.filter_jobs(all_jobs)

        new_jobs = []
        if not test_mode:
            for job in filtered_jobs:
                if not db.is_job_seen(job['job_id']):
                    new_jobs.append(job)
        else:
            if filtered_jobs:
                new_jobs = filtered_jobs[:1] # In test mode, just use the first job
            else:
                # If no jobs are found in the feed, create a dummy job for testing
                new_jobs = [
                    {
                        'job_id': 'test-job',
                        'title': 'Test Job',
                        'description': 'This is a test job for notifications.',
                        'url': 'http://example.com/test-job',
                        'posted_date': '2025-10-19',
                    }
                ]

        logging.info(f"Found {len(all_jobs)} jobs, {len(filtered_jobs)} matched filter, {len(new_jobs)} are new.")

        if new_jobs:
            if not dry_run:
                notification_status = notifier.notify(new_jobs)
                if all(notification_status.values()):
                    for job in new_jobs:
                        db.add_job(job['job_id'], job['title'], job['url'], job['posted_date'])
                        db.mark_notified(job['job_id'])
                else:
                    logging.error("Failed to send one or more notifications. Jobs will not be marked as notified.")
            else:
                logging.info("Dry run: would have sent notifications for new jobs.")

        logging.info("Job monitor finished.")
        return 0

    except ConfigError as e:
        logging.error(f"Configuration error: {e}")
        return 1
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}", exc_info=True)
        return 1
    finally:
        if 'db' in locals() and db.conn:
            db.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Monitor 37signals for IT/Helpdesk jobs')
    parser.add_argument('--config', default='config.json', help='Path to config file')
    parser.add_argument('--test', action='store_true', help='Test mode: send notifications even if no new jobs')
    parser.add_argument('--dry-run', action='store_true', help='Fetch and filter jobs but don\'t send notifications')

    args = parser.parse_args()

    exit_code = main(args.config, args.test, args.dry_run)
    exit(exit_code)
