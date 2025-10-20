
import requests
import feedparser
import logging
import hashlib

class JobFetcher:
    """Fetches and parses job feed from 37signals."""

    def __init__(self, feed_url: str, timeout: int = 30):
        """Initialize with feed URL and timeout."""
        self.feed_url = feed_url
        self.timeout = timeout
        self.user_agent = 'JobMonitor/1.0 (Python)'

    def fetch_jobs(self) -> list[dict]:
        """Fetch and parse jobs. Return list of job dictionaries."""
        try:
            response = requests.get(self.feed_url, timeout=self.timeout, headers={'User-Agent': self.user_agent})
            response.raise_for_status()
        except requests.Timeout:
            logging.error("Request timed out.")
            # Retry once on timeout
            try:
                response = requests.get(self.feed_url, timeout=self.timeout, headers={'User-Agent': self.user_agent})
                response.raise_for_status()
            except requests.RequestException as e:
                logging.error(f"Failed to fetch jobs after retry: {e}")
                return []
        except requests.RequestException as e:
            logging.error(f"Failed to fetch jobs: {e}")
            return []

        return self._parse_feed(response.content)

    def _parse_feed(self, content: bytes) -> list[dict]:
        """Parse the XML feed content."""
        feed = feedparser.parse(content)
        if feed.bozo:
            logging.warning(f"Feed is not well-formed: {feed.bozo_exception}")

        jobs = []
        for entry in feed.entries:
            job_id = entry.get('id') or entry.get('guid')
            if not job_id:
                # Fallback to a hash of the URL if no ID is present
                job_id = hashlib.sha256(entry.link.encode()).hexdigest()

            job = {
                'job_id': job_id,
                'title': entry.get('title', 'No Title'),
                'description': entry.get('summary') or entry.get('description', ''),
                'url': entry.get('link'),
                'posted_date': entry.get('published') or entry.get('updated'),
            }
            jobs.append(job)

        logging.info(f"Fetched {len(jobs)} jobs from feed.")
        return jobs
