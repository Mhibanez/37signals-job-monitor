
import json
import re

class ConfigError(Exception):
    """Custom exception for configuration errors."""
    pass

class ConfigLoader:
    """Loads and validates configuration from JSON file."""

    def __init__(self, config_path: str):
        """Initialize with path to config file."""
        self.config_path = config_path
        self.config = self.load()

    def load(self) -> dict:
        """Load and validate configuration. Raise exception if invalid."""
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            raise ConfigError(f"Configuration file not found at: {self.config_path}")
        except json.JSONDecodeError as e:
            raise ConfigError(f"Invalid JSON in {self.config_path}: {e}")

        self._validate_config(config)
        return config

    def _validate_config(self, config: dict):
        """Validate the configuration."""
        required_keys = [
            'email.smtp_server',
            'email.smtp_port',
            'email.sender_email',
            'email.sender_password',
            'email.recipient_email'
        ]

        for key in required_keys:
            self.get(key, config=config) # Use get method to check for nested keys

        email = self.get('email.sender_email', config=config)
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            raise ConfigError(f"Invalid email format for sender_email: {email}")

        port = self.get('email.smtp_port', config=config)
        if not isinstance(port, int) or not (1 <= port <= 65535):
            raise ConfigError(f"Invalid SMTP port: {port}. Must be an integer between 1 and 65535.")

    def get(self, key: str, default=None, config=None):
        """Get config value by dot-notation key (e.g., 'email.smtp_server')."""
        if config is None:
            config = self.config

        keys = key.split('.')
        value = config
        for k in keys:
            if not isinstance(value, dict) or k not in value:
                if default is not None:
                    return default
                raise ConfigError(f"Missing required config: {key}")
            value = value[k]
        return value
