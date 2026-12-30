import unittest
from unittest.mock import Mock, patch

import requests

from scripts.collect import open_spreadsheet_with_retry


class OpenSpreadsheetTests(unittest.TestCase):
    @patch("scripts.collect.time.sleep")
    def test_recovery(self, sleep):
        client = Mock()
        client.open_by_key.side_effect = [
            requests.ConnectionError("reset"), requests.Timeout(), "opened"
        ]
        self.assertEqual(open_spreadsheet_with_retry(client, "id"), "opened")
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [10, 20])

    @patch("scripts.collect.time.sleep")
    def test_retry_limit(self, sleep):
        client = Mock()
        client.open_by_key.side_effect = requests.ConnectionError()
        with self.assertRaises(requests.ConnectionError):
            open_spreadsheet_with_retry(client, "id")
        self.assertEqual(client.open_by_key.call_count, 5)
        self.assertEqual(sleep.call_count, 4)

    @patch("scripts.collect.time.sleep")
    def test_ssl_error_is_not_retried(self, sleep):
        client = Mock()
        client.open_by_key.side_effect = requests.exceptions.SSLError()
        with self.assertRaises(requests.exceptions.SSLError):
            open_spreadsheet_with_retry(client, "id")
        sleep.assert_not_called()
