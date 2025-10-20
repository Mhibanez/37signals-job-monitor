import logging
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from plyer import notification

class Notifier:
    """Sends desktop and email notifications."""

    def __init__(self, config: dict):
        """Initialize with configuration."""
        self.config = config

    def send_desktop_notification(self, title: str, message: str, url: str = None) -> bool:
        """Send desktop notification. Return True if successful."""
        if not self.config.get('notifications', {}).get('desktop_enabled', False):
            logging.info("Desktop notifications are disabled in the configuration.")
            return True # Not an error

        try:
            notification.notify(
                title=title,
                message=message,
                app_name='Job Monitor',
                timeout=10
            )
            logging.info(f"Sent desktop notification: {title}")
            return True
        except Exception as e:
            logging.warning(f"Failed to send desktop notification: {e}")
            return False

    def send_email_notification(self, jobs: list[dict]) -> bool:
        """Send email with list of new jobs. Return True if successful."""
        if not self.config.get('notifications', {}).get('email_enabled', False):
            logging.info("Email notifications are disabled in the configuration.")
            return True # Not an error

        email_config = self.config.get('email', {})
        subject = f"New IT/Helpdesk Jobs - {len(jobs)} openings found"
        html_content = self._create_html_email(jobs)

        msg = MIMEMultipart()
        msg['From'] = email_config.get('sender_email')
        msg['To'] = email_config.get('recipient_email')
        msg['Subject'] = subject
        msg.attach(MIMEText(html_content, 'html'))

        for attempt in range(3):
            try:
                with smtplib.SMTP(email_config.get('smtp_server'), email_config.get('smtp_port')) as server:
                    server.starttls()
                    server.login(email_config.get('sender_email'), email_config.get('sender_password'))
                    server.send_message(msg)
                    logging.info(f"Sent email notification to {email_config.get('recipient_email')}")
                    return True
            except smtplib.SMTPAuthenticationError as e:
                logging.error(f"SMTP authentication error: {e}. Check your email credentials.")
                return False # Don't retry on auth errors
            except smtplib.SMTPException as e:
                logging.warning(f"Failed to send email (attempt {attempt + 1}/3): {e}")
                time.sleep(2)
        
        logging.error("Failed to send email after 3 attempts.")
        return False

    def _create_html_email(self, jobs: list[dict]) -> str:
        """Create an HTML email body with a table of jobs."""
        job_rows = ""
        for job in jobs:
            description_preview = job.get('description', '')[:200] + '...'
            job_rows += f'''
                <tr>
                    <td><a href="{job.get('url')}">{job.get('title')}</a></td>
                    <td>{job.get('posted_date', 'N/A')}</td>
                    <td>{description_preview}</td>
                </tr>
            '''

        return f'''
<html>
<body>
<h2>New IT/Helpdesk Job Openings</h2>
<p>Found {len(jobs)} new jobs matching your criteria:</p>
<table border="1" cellpadding="10" style="border-collapse: collapse;">
  <tr>
    <th>Job Title</th>
    <th>Posted Date</th>
    <th>Description Preview</th>
  </tr>
  {job_rows}
</table>
<p><small>Sent by Job Monitor</small></p>
</body>
</html>
'''

    def notify(self, jobs: list[dict]) -> dict:
        """Send all enabled notifications. Return status dict."""
        if not jobs:
            return {'desktop': True, 'email': True} # Nothing to notify

        desktop_success = True
        if self.config.get('notifications', {}).get('desktop_enabled', False):
            # Send ONE summary notification instead of one per job to avoid loop detection
            job_count = len(jobs)
            if job_count == 1:
                title = f"New IT/Helpdesk Job"
                message = jobs[0].get('title')
            else:
                title = f"New IT/Helpdesk Jobs ({job_count})"
                first_job = jobs[0].get('title')
                message = f"{first_job} and {job_count - 1} more..."

            desktop_success = self.send_desktop_notification(title, message)

        email_success = self.send_email_notification(jobs)

        return {'desktop': desktop_success, 'email': email_success}