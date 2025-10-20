
import logging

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

class JobFilter:
    """Filters jobs based on keywords."""

    def __init__(self, include_keywords: list[str] = None, exclude_keywords: list[str] = None):
        """Initialize with keyword lists."""
        self.include_keywords = include_keywords or INCLUDE_KEYWORDS
        self.exclude_keywords = exclude_keywords or EXCLUDE_KEYWORDS

    def matches_criteria(self, job: dict) -> bool:
        """Check if single job matches IT/Helpdesk criteria."""
        text = f"{job.get('title', '')} {job.get('description', '')}".lower()

        # Check exclude keywords first (faster rejection)
        for keyword in self.exclude_keywords:
            if keyword.lower() in text:
                logging.debug(f"Excluding job due to keyword '{keyword}': {job.get('title')}")
                return False

        # Check include keywords
        for keyword in self.include_keywords:
            if keyword.lower() in text:
                logging.info(f"Matched job with keyword '{keyword}': {job.get('title')}")
                return True

        logging.debug(f"No matching keywords for job: {job.get('title')}")
        return False

    def filter_jobs(self, jobs: list[dict]) -> list[dict]:
        """Filter list of jobs, return only matches."""
        filtered_jobs = [job for job in jobs if self.matches_criteria(job)]
        logging.info(f"Filtered {len(jobs)} jobs down to {len(filtered_jobs)} matching jobs.")
        return filtered_jobs
