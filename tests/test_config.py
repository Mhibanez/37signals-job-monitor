
import unittest
import json
import os
from unittest.mock import patch, mock_open

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from config import ConfigLoader, ConfigError

class TestConfigLoader(unittest.TestCase):

    def setUp(self):
        self.valid_config = {
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "test@example.com",
                "sender_password": "password",
                "recipient_email": "recipient@example.com"
            }
        }

    def test_valid_config_loading(self):
        with patch('builtins.open', mock_open(read_data=json.dumps(self.valid_config))):
            loader = ConfigLoader('dummy_path')
            self.assertEqual(loader.config, self.valid_config)

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            ConfigLoader('non_existent_path.json')

    def test_malformed_json(self):
        with patch('builtins.open', mock_open(read_data='{"key": "value"}')):
            with self.assertRaises(ConfigError):
                ConfigLoader('dummy_path')

    def test_missing_required_key(self):
        invalid_config = self.valid_config.copy()
        del invalid_config['email']['smtp_server']
        with patch('builtins.open', mock_open(read_data=json.dumps(invalid_config))):
            with self.assertRaises(ConfigError):
                ConfigLoader('dummy_path')

    def test_get_value(self):
        with patch('builtins.open', mock_open(read_data=json.dumps(self.valid_config))):
            loader = ConfigLoader('dummy_path')
            self.assertEqual(loader.get('email.smtp_server'), "smtp.gmail.com")

    def test_get_nested_value(self):
        with patch('builtins.open', mock_open(read_data=json.dumps(self.valid_config))):
            loader = ConfigLoader('dummy_path')
            self.assertEqual(loader.get('email.smtp_port'), 587)

    def test_get_non_existent_key(self):
        with patch('builtins.open', mock_open(read_data=json.dumps(self.valid_config))):
            loader = ConfigLoader('dummy_path')
            with self.assertRaises(ConfigError):
                loader.get('email.non_existent')

    def test_get_default_value(self):
        with patch('builtins.open', mock_open(read_data=json.dumps(self.valid_config))):
            loader = ConfigLoader('dummy_path')
            self.assertEqual(loader.get('notifications.desktop_enabled', default=True), True)

if __name__ == '__main__':
    unittest.main()
