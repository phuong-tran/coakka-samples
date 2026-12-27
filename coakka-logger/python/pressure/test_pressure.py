import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

from coakka_logger import CoakkaLoggerStatus, Logger, LoggerStatusError


class PressureTests(unittest.TestCase):
    def test_non_queue_error_stops_the_burst(self) -> None:
        main = runpy.run_path(str(Path(__file__).with_name("main.py")))["main"]
        size_refusal = LoggerStatusError(
            "logger_core_log", CoakkaLoggerStatus.RECORD_TOO_LARGE, "record_too_large"
        )
        failure = LoggerStatusError(
            "logger_core_log", CoakkaLoggerStatus.RECORD_TOO_LARGE, "record_too_large"
        )
        with (
            patch.object(Logger, "info", side_effect=[size_refusal, failure]) as write,
            self.assertRaises(LoggerStatusError) as caught,
        ):
            main()

        self.assertIs(caught.exception, failure)
        self.assertEqual(write.call_count, 2)
        self.assertEqual(write.call_args_list[0].args[1], "x" * 257)
        self.assertEqual(
            write.call_args_list[1].args[1], '{"event":"pressure","index":0}'
        )


if __name__ == "__main__":
    unittest.main()
