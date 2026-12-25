import subprocess
import sys
import unittest
from seekbench import compare


class SeekTests(unittest.TestCase):
    def test_distances(self):
        rows = compare(40, [70, 10, 50])
        self.assertEqual(rows["FCFS"]["tracks"], 130)
        self.assertEqual(rows["LOOK-left"]["tracks"], 90)
        self.assertEqual(rows["LOOK-right"]["tracks"], 90)

    def test_duplicates(self):
        rows = compare(20, [10, 20, 20, 30])
        self.assertEqual(rows["LOOK-right"]["path"], [20, 20, 20, 30, 10])
        self.assertEqual(rows["LOOK-left"]["path"], [20, 20, 20, 10, 30])

    def test_single_pass_requests(self):
        queue = [10, 20, 20, 30]
        self.assertEqual(compare(20, iter(queue)), compare(20, queue))

    def test_summary_ranks_distances_without_paths(self):
        output = subprocess.check_output(
            [sys.executable, "-m", "seekbench", "40", "70", "10", "50", "--summary"],
            text=True,
        )
        self.assertEqual(
            [line.split() for line in output.splitlines()],
            [["LOOK-left", "90", "tracks"], ["LOOK-right", "90", "tracks"],
             ["FCFS", "130", "tracks"]],
        )

    def test_piped_queue_matches_arguments(self):
        cmd = [sys.executable, "-m", "seekbench", "40"]
        direct = subprocess.check_output(cmd + ["70", "10", "10", "--json"])
        piped = subprocess.check_output(cmd + ["-", "--json"], input=b"70 10\n10\n")
        self.assertEqual(piped, direct)

    def test_invalid_piped_queues(self):
        for queue in (" ", "12 abc", "10 -1"):
            with self.subTest(queue=queue):
                result = subprocess.run(
                    [sys.executable, "-m", "seekbench", "40", "-"],
                    input=queue, text=True, capture_output=True,
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn("error:", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_summary_matches_full_routes(self):
        for queue in ([], [5], [5, 8, 9], [4, 1], [2, 5, 8, 2, 9]):
            with self.subTest(queue=queue):
                full = compare(5, queue)
                expected = {k: {"tracks": v["tracks"]} for k, v in full.items()}
                self.assertEqual(compare(5, iter(queue), summary=True), expected)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            compare(0, [-1])
