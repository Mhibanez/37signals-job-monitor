
import unittest
from unittest.mock import patch, MagicMock
import os

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from job_monitor import main

class TestIntegration(unittest.TestCase):

    def setUp(self):
        # Create a dummy config file
        self.config_path = 'test_config.json'
        with open(self.config_path, 'w') as f:
            f.write('{\n                "database": {"path": ":memory:"},\n                "notifications": {"desktop_enabled": false, "email_enabled": false}\n            }')

        # Mock the job fetcher to return a known set of jobs
        self.mock_fetcher_patch = patch('src.job_monitor.JobFetcher')
        self.mock_fetcher = self.mock_fetcher_patch.start()
        self.mock_fetcher.return_value.fetch_jobs.return_value = [
            {
                'job_id': 'it1',
                'title': 'IT Support',
                'description': 'Helpdesk role'
            },
            {
                'job_id': 'dev1',
                'title': 'Software Developer',
                'description': 'Coding role'
            }
        ]

    def tearDown(self):
        os.remove(self.config_path)
        self.mock_fetcher_patch.stop()

    @patch('src.job_monitor.Notifier')
    @patch('src.job_monitor.JobDatabase')
    def test_full_workflow(self, mock_db, mock_notifier):
        # Mock the database to show no jobs have been seen
        mock_db.return_value.is_job_seen.return_value = False

        # Run the main function
        result = main(config_path=self.config_path)

        # Assert that the correct jobs were filtered and processed
        self.assertEqual(result, 0) # Success exit code
        
        # Check that the notifier was called with the correct job
        mock_notifier.return_value.notify.assert_called_once()
        called_with_jobs = mock_notifier.return_value.notify.call_args[0][0]
        self.assertEqual(len(called_with_jobs), 1)
        self.assertEqual(called_with_jobs[0]['job_id'], 'it1')

        # Check that the job was added to the database
        mock_db.return_value.add_job.assert_called_once_with('it1', 'IT Support', None, None)

if __name__ == '__main__':
    unittest.main()
