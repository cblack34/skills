import importlib.util
import json
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "plugins/build-pack/skills/codebase-review/scripts/map_repo.py"
spec = importlib.util.spec_from_file_location("map_repo", SCRIPT)
assert spec and spec.loader
map_repo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(map_repo)


class MapRepoTest(unittest.TestCase):
    def test_splits_oversized_directories_and_separates_tests(self) -> None:
        files = {
            "src/app/a.py": 900,
            "src/app/b.py": 900,
            "src/app/sub/c.py": 300,
            "src/app/sub/d.py": 100,
            "src/top.py": 50,
            "tests/test_a.py": 400,
            "web/x.test.ts": 10,
        }
        groups = map_repo.partition(files, max_lines=1000)
        self.assertIn(["src/app/sub/c.py", "src/app/sub/d.py"], groups)
        self.assertIn(["src/app/a.py"], groups)
        self.assertIn(["src/app/b.py"], groups)
        self.assertIn(["tests/test_a.py", "web/x.test.ts"], groups)
        self.assertEqual(sorted(p for g in groups for p in g), sorted(files))

    def test_ranks_by_lines_times_churn(self) -> None:
        files = {"src/cold/a.py": 1000, "src/hot/b.py": 100}
        ranked = map_repo.summarize(files, Counter({"src/hot/b.py": 50, "src/cold/a.py": 1}), 500)
        self.assertEqual([(g["root"], g["rank_in_kind"]) for g in ranked], [("src/hot", 0), ("src/cold", 1)])

    def test_source_partitions_precede_test_partitions_and_rank_restarts(self) -> None:
        files = {"src/a.py": 10, "tests/test_a.py": 1000}
        ranked = map_repo.summarize(files, Counter({"tests/test_a.py": 99}), 500)
        self.assertEqual([(g["kind"], g["rank_in_kind"]) for g in ranked], [("source", 0), ("test", 0)])

    def test_root_is_common_directory_of_a_group(self) -> None:
        ranked = map_repo.summarize({"pkg/a/x.py": 10, "pkg/z.py": 10}, Counter(), 500)
        self.assertEqual(ranked[0]["root"], "pkg")

    def test_root_of_a_top_level_file_is_dot(self) -> None:
        ranked = map_repo.summarize({"top.py": 10, "pkg/a.py": 10}, Counter(), 500)
        self.assertEqual(ranked[0]["root"], ".")

    def test_cli_handles_odd_filenames_and_subdirectories(self) -> None:
        with tempfile.TemporaryDirectory() as repo:
            git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com"]
            subprocess.run([*git, "init", "-q"], check=True)
            (Path(repo) / "pkg").mkdir()
            (Path(repo) / "pkg" / "a\tb.py").write_text("x = 1\n")
            subprocess.run([*git, "add", "-A"], check=True)
            subprocess.run([*git, "commit", "-qm", "init"], check=True)
            for target, expected in ((repo, "pkg/a\tb.py"), (str(Path(repo) / "pkg"), "a\tb.py")):
                out = subprocess.run(
                    ["python3", str(SCRIPT), target], check=True, capture_output=True, text=True
                ).stdout
                (part,) = json.loads(out)
                self.assertEqual((part["files"], part["score"]), ([expected], 1))

    def test_is_test(self) -> None:
        cases = {
            "tests/conftest.py": True,
            "src/test_x.py": True,
            "src/x_test.py": True,
            "web/x.spec.ts": True,
            "src/contest.py": False,
            "src/testing_utils.py": False,
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(map_repo.is_test(path), expected)


if __name__ == "__main__":
    unittest.main()
