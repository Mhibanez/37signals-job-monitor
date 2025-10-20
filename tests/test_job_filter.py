
import unittest
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from job_filter import JobFilter

class TestJobFilter(unittest.TestCase):

    def setUp(self):
        self.job_filter = JobFilter()
        self.it_job = {
            'title': 'IT Support Specialist',
            'description': 'We need a helpdesk technician.'
        }
        self.dev_job = {
            'title': 'Senior Software Engineer',
            'description': 'Come write code for us.'
        }
        self.mixed_job = {
            'title': 'IT Support Engineer',
            'description': 'A mix of support and development.'
        }

    def test_it_job_matches(self):
        self.assertTrue(self.job_filter.matches_criteria(self.it_job))

    def test_dev_job_does_not_match(self):
        self.assertFalse(self.job_filter.matches_criteria(self.dev_job))

    def test_mixed_job_does_not_match(self):
        # It has an exclude keyword, so it should not match
        self.assertFalse(self.job_filter.matches_criteria(self.mixed_job))

    def test_filter_jobs(self):
        jobs = [self.it_job, self.dev_job, self.mixed_job]
        filtered_jobs = self.job_filter.filter_jobs(jobs)
        self.assertEqual(len(filtered_jobs), 1)
        self.assertEqual(filtered_jobs[0]['title'], 'IT Support Specialist')

if __name__ == '__main__':
    unittest.main()
