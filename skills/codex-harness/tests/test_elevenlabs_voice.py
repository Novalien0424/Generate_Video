from __future__ import annotations

import base64
import copy
from datetime import date, timedelta
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import urllib.error


SCRIPT = Path(__file__).resolve().parents[1] / "elevenlabs_voice.py"
SPEC = importlib.util.spec_from_file_location("elevenlabs_voice", SCRIPT)
voice = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(voice)


class ElevenLabsVoiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.batch = {
            "voice_id": "VerifiedVoiceExample01", "model_id": "eleven_v4", "language_code": "zh",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
            "items": [{"id": "opening", "text": "保留「幻覺」與<原話>。", "tags": ["curious"]}],
        }

    def plan(self, batch=None):
        return voice.build_plan(batch or self.batch, "0.08", date.today().isoformat(), "https://elevenlabs.io/pricing/api")

    def approval(self, plan):
        return {"plan_sha256": plan["plan_sha256"], "demo_approved": True,
                "user_confirmation": "Synthetic test authorization only", "max_usd": "1.00"}

    def response(self):
        return {"audio_base64": base64.b64encode(b"synthetic-mp3-fixture").decode(),
                "alignment": {"characters": ["測"], "character_start_times_seconds": [0],
                              "character_end_times_seconds": [0.4]}, "normalized_alignment": None}, "request-fixture"

    def test_plan_preserves_text_and_counts_tagged_characters(self):
        with patch.object(voice, "load_key") as key, patch.object(voice, "request_audio") as network:
            plan = self.plan()
        request = plan["requests"][0]
        self.assertEqual(request["clean_text"], self.batch["items"][0]["text"])
        self.assertEqual(request["payload"]["text"], "[curious] " + request["clean_text"])
        self.assertEqual(plan["characters"], len(request["payload"]["text"]))
        key.assert_not_called()
        network.assert_not_called()

    def test_model_and_language_are_explicit(self):
        for field, value in [("model_id", "eleven_v3"), ("language_code", "zh-TW")]:
            with self.subTest(field=field):
                batch = copy.deepcopy(self.batch)
                batch[field] = value
                with self.assertRaises(ValueError):
                    self.plan(batch)

    def test_v4_rejects_legacy_settings_and_nonfinite_values(self):
        for settings in [{"speed": 0.9}, {"style": 0.5}, {"use_speaker_boost": True},
                         {"stability": float("nan")}, {"stability": True}, {"similarity_boost": 1.1}]:
            with self.subTest(settings=settings):
                batch = copy.deepcopy(self.batch)
                batch["voice_settings"] = settings
                with self.assertRaises(ValueError):
                    self.plan(batch)

    def test_quote_rejects_nonpositive_and_nonfinite_prices(self):
        for rate in ["0", "-1", "NaN", "Infinity"]:
            with self.subTest(rate=rate), self.assertRaises(ValueError):
                voice.build_plan(self.batch, rate, date.today().isoformat(), "https://elevenlabs.io/pricing/api")

    def test_tagged_limit_and_ssml(self):
        batch = copy.deepcopy(self.batch)
        batch["items"][0]["text"] = "字" * (100_000 - len("[curious] "))
        self.assertEqual(self.plan(batch)["characters"], 100_000)
        for text in [batch["items"][0]["text"] + "字", '<break time="1s"/>你好']:
            batch = copy.deepcopy(self.batch)
            batch["items"][0]["text"] = text
            with self.assertRaises(ValueError):
                self.plan(batch)

    def test_duplicate_and_path_traversal_ids_rejected(self):
        batch = copy.deepcopy(self.batch)
        batch["items"].append(copy.deepcopy(batch["items"][0]))
        with self.assertRaises(ValueError):
            self.plan(batch)
        batch["items"] = [{"id": "../secret", "text": "測試"}]
        with self.assertRaises(ValueError):
            self.plan(batch)

    def test_env_check_never_discloses_key_or_executes_shell(self):
        token = "synthetic-not-a-real-key"
        (self.root / ".env").write_text(f'ELEVENLABS_API_KEY="{token}" # comment\n')
        (self.root / ".env").chmod(0o600)
        (self.root / ".env.example").write_text("ELEVENLABS_API_KEY=\n")
        with patch.dict(os.environ, {}, clear=True), patch.object(voice.subprocess, "run") as process:
            report = voice.check_env(self.root)
        self.assertNotIn(token, json.dumps(report))
        self.assertEqual(report["files"][".env"]["field"], "value present")
        self.assertTrue(report["files"][".env"]["owner_only"])
        self.assertEqual(report["files"][".env.example"]["field"], "placeholder")
        process.assert_not_called()

    def test_missing_approval_stops_before_key_network_or_output(self):
        with patch.object(voice, "load_key") as key, patch.object(voice, "request_audio") as network:
            with self.assertRaises(ValueError):
                voice.generate(self.plan(), {}, self.root / "takes")
        key.assert_not_called()
        network.assert_not_called()
        self.assertFalse((self.root / "takes").exists())

    def test_explicit_production_authorization_keeps_digest_and_cap_guards(self):
        plan = self.plan()
        approval = self.approval(plan)
        approval.update(demo_approved=False, production_authorized=True,
                        authorization_basis="User explicitly requested paid final production")
        self.assertEqual(voice.validate_approval(plan, approval), voice.Decimal("1.00"))
        for changes in ({"authorization_basis": ""}, {"user_confirmation": ""},
                        {"plan_sha256": "wrong"}, {"max_usd": "0.000001"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                voice.validate_approval(plan, {**approval, **changes})

    def test_changed_plan_and_over_budget_are_blocked(self):
        plan = self.plan()
        approval = self.approval(plan)
        changed = copy.deepcopy(plan)
        changed["requests"][0]["payload"]["text"] += "變更"
        with self.assertRaises(ValueError):
            voice.validate_approval(changed, approval)
        approval["max_usd"] = "0.000001"
        with self.assertRaises(ValueError):
            voice.validate_approval(plan, approval)

    def test_placeholder_voice_and_stale_quote_cannot_generate(self):
        batch = copy.deepcopy(self.batch)
        batch["voice_id"] = "REPLACE_WITH_VERIFIED_VOICE_ID"
        plan = self.plan(batch)
        with self.assertRaises(ValueError):
            voice.validate_approval(plan, self.approval(plan))
        plan = voice.build_plan(self.batch, "0.08", (date.today() - timedelta(days=8)).isoformat(),
                                "https://elevenlabs.io/pricing/api")
        with self.assertRaises(ValueError):
            voice.validate_approval(plan, self.approval(plan))

    def test_complete_resume_makes_no_duplicate_request(self):
        plan = self.plan()
        with patch.object(voice, "load_key", return_value="synthetic-test-key") as key, \
                patch.object(voice, "request_audio", return_value=self.response()) as network:
            first = voice.generate(plan, self.approval(plan), self.root / "takes")
            second = voice.generate(plan, self.approval(plan), self.root / "takes")
        self.assertEqual(first, second)
        self.assertEqual(network.call_count, 1)
        self.assertEqual(key.call_count, 1)
        alignment = json.loads((self.root / "takes/opening.alignment.json").read_text())
        self.assertFalse(alignment["caption_mapping_verified"])
        self.assertEqual(alignment["clean_text"], self.batch["items"][0]["text"])

    def test_timeout_reserves_cost_and_blocks_retry(self):
        plan = self.plan()
        with patch.object(voice, "load_key", return_value="synthetic-test-key"), \
                patch.object(voice, "request_audio", side_effect=TimeoutError("private-response")) as network:
            with self.assertRaises(ValueError) as error:
                voice.generate(plan, self.approval(plan), self.root / "takes")
            self.assertNotIn("private-response", str(error.exception))
            with self.assertRaises(ValueError):
                voice.generate(plan, self.approval(plan), self.root / "takes")
            self.assertEqual(network.call_count, 1)
        ledger = json.loads((self.root / "takes/ledger.json").read_text())
        self.assertEqual(ledger["reserved_usd"], plan["estimated_usd"])
        self.assertEqual(ledger["entries"]["opening"]["status"], "submitted_or_uncertain")

    def test_corrupt_completed_audio_is_not_regenerated(self):
        plan = self.plan()
        with patch.object(voice, "load_key", return_value="synthetic-test-key"), \
                patch.object(voice, "request_audio", return_value=self.response()) as network:
            voice.generate(plan, self.approval(plan), self.root / "takes")
            (self.root / "takes/opening.mp3").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                voice.generate(plan, self.approval(plan), self.root / "takes")
            self.assertEqual(network.call_count, 1)

    def test_bad_response_keeps_request_id_for_recovery(self):
        plan = self.plan()
        with patch.object(voice, "load_key", return_value="synthetic-test-key"), \
                patch.object(voice, "request_audio", return_value=({"audio_base64": "invalid!"}, "recover-me")):
            with self.assertRaises(ValueError):
                voice.generate(plan, self.approval(plan), self.root / "takes")
        ledger = json.loads((self.root / "takes/ledger.json").read_text())
        self.assertEqual(ledger["entries"]["opening"]["request_id"], "recover-me")
        self.assertEqual(ledger["entries"]["opening"]["status"], "submitted_or_uncertain")

    def test_inconsistent_ledger_blocks_new_spending(self):
        plan = self.plan()
        output = self.root / "takes"
        output.mkdir()
        (output / "ledger.json").write_text(json.dumps({
            "plan_sha256": plan["plan_sha256"], "entries": {}, "reserved_usd": "-1"
        }))
        with patch.object(voice, "load_key") as key, patch.object(voice, "request_audio") as network:
            with self.assertRaises(ValueError):
                voice.generate(plan, self.approval(plan), output)
        key.assert_not_called()
        network.assert_not_called()

    def test_symlink_and_concurrent_run_are_rejected(self):
        plan = self.plan()
        (self.root / "link").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            voice.generate(plan, self.approval(plan), self.root / "link/takes")
        output = self.root / "takes"
        output.mkdir()
        with (output / ".lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(BlockingIOError):
                voice.generate(plan, self.approval(plan), output)

    def test_request_uses_v1_timing_route_and_memory_only_header(self):
        plan = self.plan()
        response = Mock()
        response.read.return_value = json.dumps(self.response()[0]).encode()
        response.headers = {"request-id": "test-request"}
        opener = Mock()
        opener.open.return_value.__enter__ = Mock(return_value=response)
        opener.open.return_value.__exit__ = Mock(return_value=False)
        with patch.object(voice.urllib.request, "build_opener", return_value=opener):
            result, request_id = voice.request_audio(plan, plan["requests"][0], "synthetic-test-key")
        request = opener.open.call_args.args[0]
        self.assertIn("/v1/text-to-speech/", request.full_url)
        self.assertIn("/with-timestamps?", request.full_url)
        self.assertNotIn("synthetic-test-key", request.full_url)
        self.assertEqual(json.loads(request.data)["model_id"], "eleven_v4")
        self.assertEqual(request_id, "test-request")

    def test_redirect_is_not_followed(self):
        request = voice.urllib.request.Request(voice.API + "test")
        with self.assertRaises(urllib.error.HTTPError):
            voice.NoRedirect().redirect_request(request, None, 302, "redirect", {}, "https://example.com/")


if __name__ == "__main__":
    unittest.main()
