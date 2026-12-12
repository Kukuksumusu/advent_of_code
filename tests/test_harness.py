"""Exercise the harness with temporary day folders and simulated HTTP responses."""

import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

import aoc
from scripts import fetch_day

SYNTHETIC_SOLVER = """from __future__ import annotations
from dataclasses import dataclass

@dataclass
class Answer:
    text: str

def solve(input_data: str, is_test: bool = False) -> str:
    source = "sample" if is_test else "real"
    return Answer(source + ":" + input_data).text.rstrip("\\r\\n")
"""


class HarnessTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = self.enterContext(TemporaryDirectory())
        self.root = Path(directory)
        self.enterContext(patch.object(aoc, "ROOT", self.root))
        self.stdout = self.enterContext(redirect_stdout(io.StringIO()))
        self.stderr = self.enterContext(redirect_stderr(io.StringIO()))

    def test_auth_finds_chrome_session_without_requesting_a_paste(self) -> None:
        account = "AoC User (https://github.com/example)"
        with (
            patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.root), "AOC_SESSION": ""}),
            patch.object(aoc, "chrome_session_token", return_value="chrome-cookie") as retrieve,
            patch.object(aoc, "getpass") as prompt,
            patch.object(aoc, "session_account", return_value=account) as verify,
            patch("builtins.input", return_value="y") as confirm,
        ):
            self.assertEqual(aoc.main(["auth"]), 0)
            self.assertEqual(fetch_day.session_token(), "chrome-cookie")

        retrieve.assert_called_once_with()
        prompt.assert_not_called()
        verify.assert_called_once_with("chrome-cookie")
        confirm.assert_called_once_with(f"Save the session for {account}? [y/N] ")
        self.assertNotIn("chrome-cookie", self.stdout.getvalue() + self.stderr.getvalue())

    def test_auth_saves_verified_session_privately_after_confirmation(self) -> None:
        path = self.root / "aocd" / "token"
        path.parent.mkdir()
        path.write_text("old-cookie\n", encoding="utf-8")
        account = "AoC User (https://github.com/example)"

        with (
            patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.root), "AOC_SESSION": ""}),
            patch.object(aoc, "getpass", return_value="  new-cookie  "),
            patch.object(aoc, "session_account", return_value=account) as verify,
            patch("builtins.input", return_value="yes") as confirm,
        ):
            self.assertEqual(aoc.main(["auth", "--manual"]), 0)
            self.assertEqual(fetch_day.session_token(), "new-cookie")

        verify.assert_called_once_with("new-cookie")
        confirm.assert_called_once_with(f"Save the session for {account}? [y/N] ")
        if os.name != "nt":
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertNotIn("new-cookie", self.stdout.getvalue() + self.stderr.getvalue())

    def test_auth_keeps_existing_session_when_verification_fails_or_user_declines(self) -> None:
        path = self.root / "aocd" / "token"
        path.parent.mkdir()
        path.write_text("old-cookie\n", encoding="utf-8")
        with (
            patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.root)}),
            patch.object(aoc, "getpass", return_value="new-cookie"),
            patch.object(aoc, "session_account") as verify,
            patch("builtins.input", return_value="") as confirm,
        ):
            verify.side_effect = fetch_day.StopFetching("Expired session")
            self.assertEqual(aoc.main(["auth", "--manual"]), 1)
            self.assertEqual(path.read_text(encoding="utf-8"), "old-cookie\n")
            confirm.assert_not_called()

            verify.side_effect = None
            verify.return_value = "AoC User"
            self.assertEqual(aoc.main(["auth", "--manual"]), 0)
            self.assertEqual(path.read_text(encoding="utf-8"), "old-cookie\n")

    def test_init_only_fetches_missing_released_days_and_can_resume(self) -> None:
        cached = aoc.Puzzle(2024, 1)
        missing = aoc.Puzzle(2024, 2)
        other_year = aoc.Puzzle(2025, 1)
        future = aoc.Puzzle(9999, 1)
        for puzzle in (cached, missing, other_year, future):
            aoc.scaffold(puzzle)
        cached.input_path.write_bytes(b"existing\n")
        (self.root / "years" / "2024" / "day03").mkdir()

        with (
            patch.object(aoc, "session_token", return_value="test-token") as session,
            patch.object(aoc, "download_input", return_value=b"  new input  \r\n") as download,
        ):
            self.assertEqual(aoc.main(["init", "2024"]), 0)
            download.assert_called_once_with(2024, 2, "test-token")
            self.assertEqual(aoc.main(["init", "2024"]), 0)
            session.assert_called_once_with()
            self.assertEqual(download.call_count, 1)

        self.assertEqual(cached.input_path.read_bytes(), b"existing\n")
        self.assertEqual(missing.input_path.read_bytes(), b"  new input  \r\n")
        self.assertFalse(other_year.input_path.exists())
        self.assertFalse(future.input_path.exists())
        self.assertFalse(aoc.selection_path().exists())

    def test_init_reports_unavailable_and_stops_on_expired_session(self) -> None:
        for day in (13, 14, 15):
            aoc.scaffold(aoc.Puzzle(2025, day))
        with (
            patch.object(aoc, "session_token", return_value="test-token"),
            patch.object(aoc, "sleep"),
            patch.object(
                aoc, "download_input", side_effect=[None, fetch_day.StopFetching("Expired session")]
            ) as download,
        ):
            self.assertEqual(aoc.main(["init"]), 1)

        self.assertEqual(download.call_args_list, [call(2025, 13, "test-token"), call(2025, 14, "test-token")])
        self.assertIn("1 unavailable, 1 failed, 1 skipped", self.stdout.getvalue())
        self.assertIn("Expired session", self.stderr.getvalue())
        self.assertFalse(aoc.Puzzle(2025, 14).input_path.exists())

    def test_start_before_release_selects_day_and_preserves_edits(self) -> None:
        puzzle = aoc.Puzzle(9999, 8)
        with patch.object(aoc, "session_token") as session:
            self.assertEqual(aoc.main(["start", "9999", "08"]), 0)
            self.assertEqual(aoc.current_selection(), (puzzle, 1))
            self.assertIn(
                "https://adventofcode.com/9999/day/8",
                (puzzle.directory / "README.md").read_text(encoding="utf-8"),
            )
            self.assertFalse(puzzle.input_path.exists())
            sample = puzzle.directory / "examples" / "sample.txt"
            manifest = puzzle.directory / "examples.toml"
            self.assertEqual(sample.read_bytes(), b"")
            self.assertIn('# expected = "answer"', manifest.read_text(encoding="utf-8"))

            sample.unlink()
            self.assertEqual(aoc.main(["start", "9999", "08"]), 0)
            self.assertEqual(sample.read_bytes(), b"")

            sample.write_bytes(b"example input\n")
            answers = '[[part1]]\ninput = "sample.txt"\nexpected = "3"\n'
            manifest.write_text(answers, encoding="utf-8")
            puzzle.solution_path(1).write_text(SYNTHETIC_SOLVER, encoding="utf-8")
            self.assertEqual(aoc.main(["start", "9999", "08"]), 0)
            self.assertEqual(puzzle.solution_path(1).read_text(encoding="utf-8"), SYNTHETIC_SOLVER)
            self.assertEqual(sample.read_bytes(), b"example input\n")
            self.assertEqual(manifest.read_text(encoding="utf-8"), answers)
            self.assertEqual(aoc.main(["part", "2"]), 0)
            self.assertEqual(aoc.current_selection(), (puzzle, 2))
            session.assert_not_called()

    def test_multiple_examples_summarize_an_earlier_failure_after_the_last_result(self) -> None:
        puzzle = aoc.Puzzle(2026, 2)
        aoc.scaffold(puzzle)
        puzzle.solution_path(2).write_text(SYNTHETIC_SOLVER, encoding="utf-8")
        examples = puzzle.directory / "examples"
        for filename in ("sample.txt", "unchecked.txt", "passing.txt"):
            (examples / filename).write_text("example\n", encoding="utf-8")
        (puzzle.directory / "examples.toml").write_text(
            '[[part2]]\ninput = "sample.txt"\nexpected = "wrong"\n'
            '[[part2]]\ninput = "unchecked.txt"\n'
            '[[part2]]\ninput = "passing.txt"\nexpected = "sample:example"\n',
            encoding="utf-8",
        )

        with patch.object(aoc, "perf_counter_ns", side_effect=[0, 25_000, 30_000, 2_530_000, 3_000_000, 1_253_000_000]):
            self.assertEqual(aoc.main(["sample", "2026", "2", "2"]), 1)
        self.assertIn("Expected: wrong", self.stderr.getvalue())
        output = self.stdout.getvalue().splitlines()
        self.assertEqual(
            [line for line in output if line.startswith("Solve time: ")],
            ["Solve time: 25.0 µs", "Solve time: 2.50 ms", "Solve time: 1.250 s"],
        )
        self.assertEqual(
            output[-1],
            "Sample summary: 1 passed, 1 failed, 1 unchecked",
        )

    def test_memory_reports_a_separate_peak_for_each_example(self) -> None:
        puzzle = aoc.Puzzle(2026, 2)
        aoc.scaffold(puzzle)
        puzzle.solution_path(1).write_text(
            "def solve(input_data):\n    return len(bytearray(int(input_data)))\n", encoding="utf-8"
        )
        examples = puzzle.directory / "examples"
        (examples / "sample.txt").write_text("131072\n", encoding="utf-8")
        (examples / "small.txt").write_text("4096\n", encoding="utf-8")
        (puzzle.directory / "examples.toml").write_text(
            '[[part1]]\ninput = "sample.txt"\nexpected = 131072\n[[part1]]\ninput = "small.txt"\nexpected = 4096\n',
            encoding="utf-8",
        )

        self.assertEqual(aoc.main(["sample", "2026", "2", "1", "--memory"]), 0)
        output = self.stdout.getvalue()
        peaks = [
            float(line.removeprefix("Peak traced memory: ").removesuffix(" KiB"))
            for line in output.splitlines()
            if line.startswith("Peak traced memory: ")
        ]
        self.assertEqual(len(peaks), 2)
        self.assertGreaterEqual(peaks[0], 128)
        self.assertGreaterEqual(peaks[1], 4)
        self.assertLess(peaks[1], peaks[0])
        self.assertEqual(output.count("Solve time (with tracing): "), 2)

    def test_sample_picker_retries_and_runs_only_the_chosen_example(self) -> None:
        puzzle = aoc.Puzzle(2026, 2)
        aoc.scaffold(puzzle)
        aoc.select(puzzle, 2)
        puzzle.solution_path(2).write_text(SYNTHETIC_SOLVER, encoding="utf-8")
        (puzzle.directory / "examples" / "second.txt").write_text("chosen\n", encoding="utf-8")
        (puzzle.directory / "examples.toml").write_text(
            '[[part2]]\ninput = "sample.txt"\n[[part2]]\ninput = "second.txt"\nexpected = "sample:chosen"\n',
            encoding="utf-8",
        )

        with patch("builtins.input", side_effect=["wrong", "3", "2"]):
            self.assertEqual(aoc.main(["sample", "--pick"]), 0)
        output = self.stdout.getvalue()
        self.assertIn("1. sample.txt", output)
        self.assertIn("2. second.txt", output)
        self.assertEqual(output.count("Result: "), 1)
        self.assertIn("Result: sample:chosen", output)

    def test_sample_picker_can_cancel_before_loading_the_solution(self) -> None:
        aoc.scaffold(aoc.Puzzle(2026, 2))
        for choice in ("", EOFError, KeyboardInterrupt):
            with (
                self.subTest(choice=choice),
                patch("builtins.input", side_effect=[choice]),
                patch.object(aoc, "load_solver") as load_solver,
            ):
                self.assertEqual(aoc.main(["sample", "2026", "2", "1", "--pick"]), 0)
                load_solver.assert_not_called()

    def test_real_input_bypasses_example_checks(self) -> None:
        puzzle = aoc.Puzzle(2025, 1)
        aoc.scaffold(puzzle)
        puzzle.solution_path(1).write_text(SYNTHETIC_SOLVER, encoding="utf-8")
        puzzle.input_path.write_bytes(b" live\r\n")
        (puzzle.directory / "examples" / "sample.txt").write_text("example\n", encoding="utf-8")
        (puzzle.directory / "examples.toml").write_text(
            '[[part1]]\ninput = "sample.txt"\nexpected = "wrong"\n',
            encoding="utf-8",
        )
        aoc.select(puzzle, 1)

        self.assertEqual(aoc.main(["sample"]), 1)
        self.assertIn("Result: sample:example", self.stdout.getvalue())
        self.assertIn("Expected: wrong", self.stderr.getvalue())
        with patch.object(aoc, "perf_counter_ns", side_effect=[100, 1_050_100]):
            self.assertEqual(aoc.main(["run"]), 0)
        self.assertIn("input.txt · 1 line, 7 chars", self.stdout.getvalue())
        self.assertIn("Result: real: live", self.stdout.getvalue())
        self.assertIn("Solve time: 1.05 ms", self.stdout.getvalue())


class DownloadTests(unittest.TestCase):
    def test_chrome_reader_uses_only_the_live_advent_of_code_session(self) -> None:
        live = SimpleNamespace(domain=".adventofcode.com", name="session", path="/", value="live-cookie")
        live.is_expired = lambda: False
        expired = SimpleNamespace(**(vars(live) | {"value": "expired-cookie", "is_expired": lambda: True}))
        unrelated = SimpleNamespace(**(vars(live) | {"domain": "other-adventofcode.com", "value": "other-cookie"}))
        browser = SimpleNamespace(BrowserCookieError=RuntimeError, chrome=Mock(return_value=[expired, unrelated, live]))
        with patch.dict(sys.modules, {"browser_cookie3": browser}):
            self.assertEqual(fetch_day.chrome_session_token(), "live-cookie")
            browser.chrome.assert_called_once_with(domain_name="adventofcode.com")

            browser.chrome.return_value = [expired, unrelated]
            with self.assertRaisesRegex(fetch_day.StopFetching, "No Advent of Code session"):
                fetch_day.chrome_session_token()

    def test_session_account_reads_settings_and_rejects_a_redirect(self) -> None:
        with patch.object(fetch_day, "HTTPSConnection") as https:
            connection = https.return_value
            response = connection.getresponse.return_value
            response.status = 200
            response.headers.get_content_type.return_value = "text/html"
            response.read.return_value = (
                b'<header><div class="user">A &amp; B <span class="star-count">24*</span></div></header>'
                b"<main><span>Link to https://github.com/example</span></main>"
            )
            self.assertEqual(fetch_day.session_account("test-token"), "A & B (https://github.com/example)")
            self.assertEqual(connection.request.call_args.args, ("GET", "/settings"))

            response.status = 303
            with self.assertRaises(fetch_day.StopFetching):
                fetch_day.session_account("test-token")

    def test_download_keeps_original_bytes(self) -> None:
        with patch.object(fetch_day, "HTTPSConnection") as https:
            connection = https.return_value
            response = connection.getresponse.return_value
            response.status = 200
            response.headers.get_content_type.return_value = "text/plain"
            response.read.return_value = b"  input\r\n"

            self.assertEqual(fetch_day.download_input(2025, 8, "test-token"), b"  input\r\n")
            https.assert_called_once_with("adventofcode.com", timeout=15)
            connection.request.assert_called_once_with(
                "GET",
                "/2025/day/8/input",
                headers={"Cookie": "session=test-token", "User-Agent": fetch_day.USER_AGENT},
            )
            connection.close.assert_called_once_with()

    def test_never_treats_login_responses_as_input(self) -> None:
        with patch.object(fetch_day, "HTTPSConnection") as https:
            response = https.return_value.getresponse.return_value
            for status in (302, 400, 429):
                with self.subTest(status=status):
                    response.status = status
                    with self.assertRaises(fetch_day.StopFetching):
                        fetch_day.download_input(2025, 8, "test-token")
            response.status = 200
            response.headers.get_content_type.return_value = "text/html"
            with self.assertRaises(fetch_day.FetchError):
                fetch_day.download_input(2025, 8, "test-token")
            response.read.assert_not_called()
