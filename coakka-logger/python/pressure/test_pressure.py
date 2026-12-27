import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

from coakka_logger import CoakkaLoggerStatus, Logger, LoggerStatusError


class PressureTests(unittest.TestCase):
    def test_non_queue_error_stops_the_burst(self) -> None:
        main = runpy.run_path(str(Path(__file__).with_name("main.py")))["main"]
        failure = LoggerStatusError(
            "logger_core_log", CoakkaLoggerStatus.RECORD_TOO_LARGE, "record_too_large"
        )
        with (
            patch.object(Logger, "info", side_effect=failure) as write,
            self.assertRaises(LoggerStatusError) as caught,
        ):
            main()

        self.assertIs(caught.exception, failure)
        write.assert_called_once()


if __name__ == "__main__":
    unittest.main()
