"""usage_report.py on a synthetic session: turn counting, waiting turns, hand-back split, files read."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import usage_report  # noqa: E402


def assistant(mid, ctx_read, out, tools, model="claude-opus-5-5", new=0):
    content = [{"type": "tool_use", "id": f"{mid}-{i}", "name": name, "input": inp} for i, (name, inp) in enumerate(tools)]
    return {"type": "assistant", "message": {"id": mid, "model": model, "content": content, "usage": {
        "input_tokens": 10, "cache_read_input_tokens": ctx_read, "cache_creation_input_tokens": new, "output_tokens": out}}}


def results(mid, *contents):
    return {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": f"{mid}-{i}", "content": c} for i, c in enumerate(contents)]}}


class UsageReport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.session = root / "abc.jsonl"
        sub = root / "abc" / "subagents"
        sub.mkdir(parents=True)
        main = [{"type": "user", "message": {"content": "make unit 7"}},
                assistant("m1", 1000, 50, [("Agent", {"prompt": "build"})], model="claude-fable-5-2")]
        self.session.write_text("\n".join(json.dumps(x) for x in main))
        a = [{"type": "user", "message": {"content": [{"type": "text", "text": "Goal: build group A"}]}},
             assistant("a1", 100_000, 500, [("Read", {"file_path": "/r/videos/x/shared/README.md"}),
                                            ("Read", {"file_path": "/r/videos/x/sheet.png"})]),
             results("a1", "x" * 4000, [{"type": "image"}]),
             assistant("a1", 100_000, 500, []),  # the same API message logged twice counts once
             assistant("a2", 200_000, 100, [("Bash", {"command": "hfgroup.py render ch07 A"})]),
             results("a2", "started"),
             assistant("a3", 300_000, 20, [("Bash", {"command": "until [ -f done ]; do sleep 20; done"})]),
             results("a3", ""),
             assistant("a4", 300_000, 20, [("Bash", {"command": "echo idle"})]),
             results("a4", "idle"),
             assistant("a5", 400_000, 300, [("SubagentHandback", {"message": "done"})]),
             assistant("a6", 500_000, 300, [("Bash", {"command": "python build.py"})], new=500_000)]
        (sub / "agent-a1b2c3d4e5.jsonl").write_text("\n".join(json.dumps(x) for x in a))

    def tearDown(self):
        self.tmp.cleanup()

    def test_numbers(self):
        rep = usage_report.report(self.session)
        main, a = rep["agents"]
        self.assertEqual((main["name"], main["turns"], a["name"], a["turns"]), ("main", 1, "a1b2c3d4", 6))
        self.assertEqual(a["label"], "Goal: build group A")
        self.assertEqual(a["wait_turns"], 2)
        self.assertEqual(a["wait_context"], 2 * 300_010)
        self.assertEqual(a["later_context"], 1_000_010)  # the turn after the first hand-back
        self.assertEqual((a["renders"], a["images"], a["peak"]), (1, 1, 1_000_010))
        self.assertEqual(dict(a["reads"]), {"/r/videos/x/shared/README.md": 4000})
        self.assertAlmostEqual(a["usd"], (60 * 4 + 1240 * 20 + 1_800_000 * 0.20 + 500_000 * 5) / 1e6)
        text = usage_report.render(rep, top=5)
        self.assertIn("2 turns only waited on a job", text)
        self.assertIn("videos/x/shared/README.md", text)

    def test_unknown_model_has_no_price(self):
        self.assertIsNone(usage_report.usd(dict(model="some-other-model", inp=1, out=1, read=1, write_5m=1, write_1h=0)))


if __name__ == "__main__":
    unittest.main()
