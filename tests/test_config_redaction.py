"""Config logging must never contain credentials."""
import os
import unittest
from unittest import mock

from src.config import Config, _redact


class RedactionTest(unittest.TestCase):
    def test_nested_secrets_redacted(self):
        d = _redact({'hermine': {'username': 'a@b.de', 'password': 'p', 'encryption_key': 'k',
                                 'base_url': 'https://x'},
                     'nextcloud': {'username': 'u', 'password': 'n', 'url': 'https://nc'}})
        self.assertEqual(d['hermine']['password'], '***')
        self.assertEqual(d['hermine']['encryption_key'], '***')
        self.assertEqual(d['hermine']['username'], '***')
        self.assertEqual(d['nextcloud']['password'], '***')
        self.assertEqual(d['hermine']['base_url'], 'https://x')

    def test_to_dict_has_no_secret_values(self):
        env = {'HERMINE_USERNAME': 'user@example.org', 'HERMINE_PASSWORD': 'S3cr3t-pw',
               'HERMINE_ENCRYPTION_KEY': 'EncKey123', 'NEXTCLOUD_PASSWORD': 'NcPw-xyz',
               'NEXTCLOUD_USERNAME': 'ncadmin'}
        with mock.patch.dict(os.environ, env):
            text = str(Config().to_dict())
        for secret in env.values():
            self.assertNotIn(secret, text)


if __name__ == '__main__':
    unittest.main()
