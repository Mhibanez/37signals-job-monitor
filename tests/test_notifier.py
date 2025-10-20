import unittest
from unittest.mock import patch, MagicMock

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from notifier import Notifier

class TestNotifier(unittest.TestCase):

    def setUp(self):
        self.config = {
            "notifications": {
                "desktop_enabled": True,
                "email_enabled": True
            },
            "email": {
                "smtp_server": "smtp.test.com",
                "smtp_port": 587,
                "sender_email": "sender@test.com",
                "sender_password": "password",
                "recipient_email": "recipient@test.com"
            }
        }
        self.notifier = Notifier(self.config)
        self.single_job = [
            {
                'title': 'IT Job',
                'url': 'http://example.com/it-job',
                'description': 'An IT job.',
                'posted_date': '2025-10-19'
            }
        ]
        self.multiple_jobs = [
            {
                'title': 'IT Job 1',
                'url': 'http://example.com/it-job-1',
                'description': 'An IT job.',
                'posted_date': '2025-10-19'
            },
            {
                'title': 'IT Job 2',
                'url': 'http://example.com/it-job-2',
                'description': 'Another IT job.',
                'posted_date': '2025-10-19'
            }
        ]

    @patch('src.notifier.notification')
    def test_notify_single_job(self, mock_notification):
        with patch.object(self.notifier, 'send_email_notification', return_value=True) as mock_send_email:
            result = self.notifier.notify(self.single_job)
            self.assertTrue(result['desktop'])
            self.assertTrue(result['email'])
            mock_notification.notify.assert_called_once_with(
                title='New IT/Helpdesk Job',
                message='IT Job',
                app_name='Job Monitor',
                timeout=10
            )
            mock_send_email.assert_called_once_with(self.single_job)

    @patch('src.notifier.notification')
    def test_notify_multiple_jobs(self, mock_notification):
        with patch.object(self.notifier, 'send_email_notification', return_value=True) as mock_send_email:
            result = self.notifier.notify(self.multiple_jobs)
            self.assertTrue(result['desktop'])
            self.assertTrue(result['email'])
            mock_notification.notify.assert_called_once_with(
                title='New IT/Helpdesk Jobs (2)',
                message='IT Job 1 and 1 more...',
                app_name='Job Monitor',
                timeout=10
            )
            mock_send_email.assert_called_once_with(self.multiple_jobs)

    @patch('smtplib.SMTP')
    def test_send_email_notification_success(self, mock_smtp):
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server

        success = self.notifier.send_email_notification(self.single_job)

        self.assertTrue(success)
        mock_server.starttls.assert_called_once()
        mock_server.login.assert_called_once_with("sender@test.com", "password")
        mock_server.send_message.assert_called_once()

if __name__ == '__main__':
    unittest.main()