
import unittest
from unittest.mock import patch, MagicMock
import requests

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from job_fetcher import JobFetcher

class TestJobFetcher(unittest.TestCase):

    def setUp(self):
        self.fetcher = JobFetcher("http://test.com/feed.xml")
        self.sample_xml = b"""
            <rss version=\"2.0\">
            <channel>
                <item>
                    <title>IT Support Specialist</title>
                    <link>http://example.com/job1</link>
                    <guid>job1</guid>
                    <description>A great IT job.</description>
                    <pubDate>Sun, 19 Oct 2025 10:00:00 Z</pubDate>
                </item>
                <item>
                    <title>Software Developer</title>
                    <link>http://example.com/job2</link>
                    <guid>job2</guid>
                    <description>A great dev job.</description>
                    <pubDate>Sun, 19 Oct 2025 11:00:00 Z</pubDate>
                </item>
            </channel>
            </rss>
        """

    @patch('requests.get')
    def test_fetch_jobs_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = self.sample_xml
        mock_get.return_value = mock_response

        jobs = self.fetcher.fetch_jobs()

        self.assertEqual(len(jobs), 2)
        self.assertEqual(jobs[0]['title'], "IT Support Specialist")
        self.assertEqual(jobs[1]['title'], "Software Developer")

    @patch('requests.get')
    def test_fetch_jobs_timeout(self, mock_get):
        mock_get.side_effect = requests.Timeout

        jobs = self.fetcher.fetch_jobs()

        self.assertEqual(len(jobs), 0)
        self.assertEqual(mock_get.call_count, 2) # Should retry once

    @patch('requests.get')
    def test_fetch_jobs_http_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError
        mock_get.return_value = mock_response

        jobs = self.fetcher.fetch_jobs()

        self.assertEqual(len(jobs), 0)

    def test_parse_feed(self):
        jobs = self.fetcher._parse_feed(self.sample_xml)
        self.assertEqual(len(jobs), 2)
        self.assertEqual(jobs[0]['job_id'], "job1")
        self.assertEqual(jobs[0]['title'], "IT Support Specialist")
        self.assertEqual(jobs[0]['url'], "http://example.com/job1")

if __name__ == '__main__':
    unittest.main()
