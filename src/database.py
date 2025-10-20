
import sqlite3
import logging
from datetime import datetime

class JobDatabase:
    """Manages SQLite database for job tracking."""

    def __init__(self, db_path: str):
        """Initialize database connection and create tables."""
        self.db_path = db_path
        self.conn = None
        try:
            self.conn = sqlite3.connect(db_path)
            self.conn.row_factory = sqlite3.Row
            self._create_tables()
        except sqlite3.Error as e:
            logging.error(f"Database connection error: {e}")
            raise

    def _create_tables(self):
        """Create database tables if they don't exist."""
        try:
            with self.conn:
                self.conn.execute("""
                    CREATE TABLE IF NOT EXISTS jobs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        job_id TEXT UNIQUE NOT NULL,
                        title TEXT NOT NULL,
                        url TEXT NOT NULL,
                        posted_date TEXT,
                        first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        notified INTEGER DEFAULT 0
                    );
                """)
                self.conn.execute("CREATE INDEX IF NOT EXISTS idx_job_id ON jobs(job_id);")
                self.conn.execute("CREATE INDEX IF NOT EXISTS idx_url ON jobs(url);")
        except sqlite3.Error as e:
            logging.error(f"Error creating tables: {e}")
            raise

    def is_job_seen(self, job_id: str) -> bool:
        """Check if job has been seen before."""
        try:
            with self.conn:
                cur = self.conn.execute("SELECT 1 FROM jobs WHERE job_id = ?", (job_id,))
                return cur.fetchone() is not None
        except sqlite3.Error as e:
            logging.error(f"Error checking if job is seen: {e}")
            return False # Assume not seen on error

    def add_job(self, job_id: str, title: str, url: str, posted_date: str = None) -> bool:
        """Add new job to database. Return True if added, False if duplicate."""
        try:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO jobs (job_id, title, url, posted_date, first_seen) VALUES (?, ?, ?, ?, ?)",
                    (job_id, title, url, posted_date, datetime.now())
                )
            logging.info(f"Added new job: {title}")
            return True
        except sqlite3.IntegrityError:
            logging.debug(f"Job already exists: {title}")
            return False
        except sqlite3.Error as e:
            logging.error(f"Error adding job: {e}")
            return False

    def mark_notified(self, job_id: str) -> None:
        """Mark job as notified."""
        try:
            with self.conn:
                self.conn.execute("UPDATE jobs SET notified = 1 WHERE job_id = ?", (job_id,))
            logging.info(f"Marked job as notified: {job_id}")
        except sqlite3.Error as e:
            logging.error(f"Error marking job as notified: {e}")

    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logging.info("Database connection closed.")
