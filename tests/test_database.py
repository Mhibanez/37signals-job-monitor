
import unittest
import sqlite3
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from database import JobDatabase

class TestJobDatabase(unittest.TestCase):

    def setUp(self):
        # Use an in-memory database for testing
        self.db = JobDatabase(":memory:")

    def tearDown(self):
        self.db.close()

    def test_create_tables(self):
        # The tables should be created in setUp
        # We can check if the tables exist by trying to query them
        try:
            self.db.conn.execute("SELECT * FROM jobs").fetchall()
        except sqlite3.Error as e:
            self.fail(f"Table 'jobs' was not created correctly: {e}")

    def test_add_and_see_job(self):
        self.assertFalse(self.db.is_job_seen("job1"))
        self.assertTrue(self.db.add_job("job1", "Test Job", "http://example.com", "2025-10-19"))
        self.assertTrue(self.db.is_job_seen("job1"))

    def test_add_duplicate_job(self):
        self.assertTrue(self.db.add_job("job1", "Test Job", "http://example.com", "2025-10-19"))
        self.assertFalse(self.db.add_job("job1", "Test Job", "http://example.com", "2025-10-19"))

    def test_mark_notified(self):
        self.db.add_job("job1", "Test Job", "http://example.com", "2025-10-19")
        
        # Check that notified is 0 initially
        cur = self.db.conn.execute("SELECT notified FROM jobs WHERE job_id = ?", ("job1",))
        self.assertEqual(cur.fetchone()[0], 0)

        self.db.mark_notified("job1")

        # Check that notified is 1 after marking
        cur = self.db.conn.execute("SELECT notified FROM jobs WHERE job_id = ?", ("job1",))
        self.assertEqual(cur.fetchone()[0], 1)

if __name__ == '__main__':
    unittest.main()
