"""Offline tests for fal_jobs.py against a local mock of fal's hosts. No network, no key, no cost.

Run: python3 -m unittest discover -s skills/render-to-real/scripts/tests -v
"""
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

KEY = "test-key-123:abcdef"
LOG = []          # (method, path, auth header) for every request the mock saw
STATE = {"post_delay": 0, "posts": 0}
PROFILE = "wan-2.7-edit"                       # a real per-second profile, copied and calibrated in setUpClass
ENDPOINT = "acme/restyle-max/3d-to-video"      # the endpoint the mock server answers for


class Mock(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        LOG.append(("GET", self.path, self.headers.get("Authorization")))
        p = self.path
        if p.startswith("/api.fal.ai/v1/models/pricing"):
            return self._send(200, {"prices": [{"endpoint_id": "acme/restyle-max/3d-to-video", "unit_price": 0.08,
                                                "unit": "second", "currency": "USD"}]})
        if p.startswith("/queue.fal.run/acme/restyle-max/requests/req-00000001/status"):
            return self._send(200, {"status": "COMPLETED"})
        if p == "/queue.fal.run/acme/restyle-max/requests/req-00000001":
            return self._send(200, {"video": {"url": "https://v3.fal.media/files/out.mp4",
                                              "content_type": "video/mp4"}})
        if p.startswith("/api.fal.ai/v1/models/requests/by-endpoint"):
            return self._send(200, {"items": [{"request_id": "req-00000001", "json_input": STATE.get("history_input")},
                                              {"request_id": "req-other-0002", "json_input": {"prompt": "x"}}]})
        if p == "/v3.fal.media/files/out.mp4":
            return self._send(200, b"\x00\x00\x00\x18ftypmp42fake-video", "video/mp4")
        return self._send(404, {"detail": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n)
        body = json.loads(raw or b"{}") if "json" in (self.headers.get("Content-Type") or "") else {}
        LOG.append(("POST", self.path, self.headers.get("Authorization")))
        if self.path.startswith("/rest.fal.ai/storage/auth/token"):
            return self._send(200, {"token": "storage-tok", "token_type": "Bearer", "base_url": "https://v3.fal.media",
                                    "expires_at": "2099-01-01T00:00:00Z"})
        if self.path == "/v3.fal.media/files/upload":
            if STATE.get("cdn_down"):
                return self._send(503, {"detail": "down"})
            name = self.headers.get("X-Fal-File-Name")
            return self._send(200, {"access_url": f"https://v3b.fal.media/files/b/x/up_{name}"})
        if self.path.startswith("/rest.fal.ai/storage/upload/initiate"):
            name = body["file_name"]
            return self._send(200, {"upload_url": f"https://storage.example/put/{name}",
                                    "file_url": f"https://v3.fal.media/files/up_{name}"})
        if self.path == "/queue.fal.run/acme/restyle-max/3d-to-video":
            STATE["posts"] += 1
            if STATE.get("post_status"):
                return self._send(STATE["post_status"], b"<html>bad gateway</html>", "text/html")
            if STATE["post_delay"]:
                time.sleep(STATE["post_delay"])
            return self._send(200, {"request_id": "req-00000001",
                                    "cancel_url": "https://queue.fal.run/acme/restyle-max/requests/req-00000001/cancel",
                                    "status_url": "https://queue.fal.run/acme/restyle-max/requests/req-00000001/status",
                                    "response_url": "https://queue.fal.run/acme/restyle-max/requests/req-00000001"})
        return self._send(404, {"detail": "no"})

    def do_PUT(self):
        n = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(n)
        LOG.append(("PUT", self.path, self.headers.get("Authorization")))
        if self.path.endswith("/cancel"):
            return self._send(202, {"status": "CANCELLATION_REQUESTED"})
        return self._send(200, {})


class FalJobsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Mock)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        os.environ["R2R_FAL_TEST_HOST"] = f"127.0.0.1:{cls.srv.server_address[1]}"
        os.environ["FAL_KEY"] = KEY
        cls.models = tempfile.mkdtemp(prefix="r2r_fj_models_")          # calibrated copy of a per-second profile,
        prof = json.loads((HERE.parent.parent / "models" / (PROFILE + ".json")).read_text())   # on the mock's endpoint
        prof["endpoint"] = ENDPOINT
        prof["pricing"]["live_check"] = {"unit_price": 0.05, "unit": "second"}
        Path(cls.models, PROFILE + ".json").write_text(json.dumps(prof))
        cls._prev_models = os.environ.get("R2R_MODELS_DIR")
        os.environ["R2R_MODELS_DIR"] = cls.models
        import importlib
        import fal_jobs
        cls.fj = importlib.reload(fal_jobs)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        os.environ.pop("R2R_FAL_TEST_HOST", None)
        os.environ.pop("FAL_KEY", None)
        if cls._prev_models is None:
            os.environ.pop("R2R_MODELS_DIR", None)
        else:
            os.environ["R2R_MODELS_DIR"] = cls._prev_models

    def setUp(self):
        LOG.clear()
        STATE.update(post_delay=0, posts=0)
        self.fj._TOKEN.clear()
        self.tmp = Path(tempfile.mkdtemp())
        self.guide = self.tmp / "guide.mp4"
        self.guide.write_bytes(b"fake guide bytes")

    CTX = {"model": PROFILE, "resolution": "720p", "frames": 120, "n_refs": 0, "images": 1, "shots": ["X"]}
    LIVE = {"data": {"prices": [{"endpoint_id": "acme/restyle-max/3d-to-video", "unit_price": 0.05, "unit": "second"}]}}

    def _estimate(self):
        import pricing
        from r2r_common import load_profile
        return round(pricing.segment_usd({"frames": 120, "images": 1}, load_profile(PROFILE), "720p", n_images=0), 4)

    def _job(self, name="G01"):
        fj = self.fj
        job = self.tmp / "jobs" / name
        fj.draft(job, {"endpoint": "acme/restyle-max/3d-to-video",
                       "input": {"video_url": {"$file": str(self.guide)}, "prompt": "Photoreal.",
                                 "resolution": "480P"}})
        (job / "context.json").write_text(json.dumps(self.CTX))
        fj.do_upload(job, KEY)
        spec = json.loads((job / "ready.json").read_text())
        E = self._estimate()
        quote = {"endpoint": spec["endpoint"], "input": spec["input"], "estimate_usd": E, "offline": False,
                 "live_price": self.LIVE, "line_items": [{"label": "output", "usd": E}]}
        fj.prepare(job, quote)
        return job

    def test_full_path_and_key_hygiene(self):
        fj = self.fj
        job = self._job()
        ready = json.loads((job / "ready.json").read_text())
        self.assertTrue(ready["input"]["video_url"].startswith("https://v3b.fal.media/files/b/x/up_"))
        msg = self.tmp / "approval.txt"
        msg.write_text("go ahead, up to $1")
        fj.approve([job], msg.read_text(), 2 * self._estimate())
        fj.submit(job, KEY)
        self.assertEqual(STATE["posts"], 1)
        r = fj.download(job, KEY)
        self.assertEqual(r["status"], "COMPLETED")
        self.assertTrue(Path(r["files"][0]["file"]).read_bytes().startswith(b"\x00\x00\x00\x18ftyp"))
        fj.backup(job, self.tmp / "backup")
        self.assertEqual(json.loads((job / "state.json").read_text())["status"], "complete")
        # the key only ever went to fal API hosts, never to storage PUTs or the CDN
        for method, path, auth in LOG:
            host = path.split("/")[1]
            if host == "v3.fal.media" and path.endswith("/files/upload"):
                self.assertEqual(auth, "Bearer storage-tok")     # storage token, never the API key
            elif host in ("storage.example", "v3.fal.media"):
                self.assertIsNone(auth, f"key leaked to {host}")
            else:
                self.assertEqual(auth, "Key " + KEY)
        for f in job.rglob("*.json"):
            self.assertNotIn(KEY, f.read_text(), f"key written to {f.name}")

    def test_submit_requires_approval_and_never_repeats(self):
        fj = self.fj
        job = self._job("G02")
        with self.assertRaises(fj.Stop):
            fj.submit(job, KEY)                      # not approved
        fj.approve([job], "yes", 2 * self._estimate())
        fj.submit(job, KEY)
        with self.assertRaises(fj.Stop):
            fj.submit(job, KEY)                      # second POST refused
        self.assertEqual(STATE["posts"], 1)

    def test_cap_and_quote_tamper(self):
        fj = self.fj
        job = self._job("G03")
        with self.assertRaises(fj.Stop):
            fj.approve([job], "yes", self._estimate() / 2)   # over the cap
        q = json.loads((job / "quote.json").read_text())
        q["input"]["resolution"] = "1080P"
        (job / "quote.json").write_text(json.dumps(q))
        with self.assertRaises(fj.Stop):
            fj.approve([job], "yes", 50.0)           # quote edited after pricing

    def test_timeout_leaves_unknown_and_blocks_resubmit(self):
        fj = self.fj
        job = self._job("G04")
        fj.approve([job], "yes", 2 * self._estimate())
        STATE["post_delay"] = 3
        orig = fj.api

        def short(url, key, payload=None, method=None, timeout=60):
            return orig(url, key, payload, method, timeout=1)
        fj.api = short
        try:
            with self.assertRaises(fj.Stop):
                fj.submit(job, KEY)
        finally:
            fj.api = orig
        st = json.loads((job / "state.json").read_text())
        self.assertEqual(st["status"], "submission_unknown")
        STATE["post_delay"] = 0
        with self.assertRaises(fj.Stop):
            fj.submit(job, KEY)                      # unknown outcome: never POST again
        fj.recover(job, KEY, "req-00000001")                # adopt the id seen in the dashboard
        self.assertEqual(fj.download(job, KEY)["status"], "COMPLETED")

    def test_upload_falls_back_to_initiate_flow(self):
        STATE["cdn_down"] = True
        self.fj._TOKEN.clear()
        try:
            r = self.fj.upload(self.guide, KEY)
        finally:
            STATE["cdn_down"] = False
        self.assertEqual(r["flow"], "initiate-put")
        self.assertTrue(r["url"].startswith("https://v3.fal.media/files/up_"))

    def test_history_search_adopts_exact_match_and_cancel(self):
        fj = self.fj
        job = self._job("G05")
        fj.approve([job], "yes", 2 * self._estimate())
        st = json.loads((job / "state.json").read_text())
        st["status"] = "submission_unknown"                 # as if the POST had timed out
        (job / "state.json").write_text(json.dumps(st))
        STATE["history_input"] = json.loads((job / "quote.json").read_text())["input"]
        fj.recover(job, KEY, search=True)
        self.assertEqual(json.loads((job / "state.json").read_text())["request_id"], "req-00000001")
        STATE["history_input"] = {"prompt": "something else"}
        job2 = self._job("G06")
        fj.approve([job2], "yes", 2 * self._estimate())
        st = json.loads((job2 / "state.json").read_text())
        st["status"] = "submission_unknown"
        (job2 / "state.json").write_text(json.dumps(st))
        with self.assertRaises(fj.Stop):
            fj.recover(job2, KEY, search=True)              # no exact match: report, never resubmit
        fj.approve  # noqa
        job3 = self._job("G07")
        fj.approve([job3], "yes", 2 * self._estimate())
        fj.submit(job3, KEY)
        self.assertEqual(fj.cancel(job3, KEY)["status"], "CANCELLATION_REQUESTED")

    def test_budget_spans_batches_and_abandon_releases(self):
        fj = self.fj
        a, b = self._job("B1"), self._job("B2")
        cap = 1.6 * self._estimate()                       # room for one job, not two
        fj.approve([a], "plate and video for the climax", cap, budget="climax")
        with self.assertRaises(fj.Stop):
            fj.approve([b], "plate and video for the climax", cap, budget="climax")
        with self.assertRaises(fj.Stop):
            fj.approve([b], "more", 2.00, budget="climax")  # can't silently raise an existing budget's cap
        st = json.loads((a / "state.json").read_text())
        st["status"] = "submission_unknown"
        (a / "state.json").write_text(json.dumps(st))
        with self.assertRaises(fj.Stop):
            fj.abandon(a, "timed out")                      # no search yet
        STATE["history_input"] = {"prompt": "unrelated"}
        with self.assertRaises(fj.Stop):
            fj.recover(a, KEY, search=True)                 # no match found
        fj.abandon(a, "no request in fal history")
        fj.approve([b], "plate and video for the climax", cap, budget="climax")   # released -> fits
        self.assertEqual(json.loads((b / "state.json").read_text())["status"], "approved")

    def test_prepare_rejects_untrusted_quotes(self):
        fj = self.fj
        job = self.tmp / "jobs" / "Q1"
        fj.draft(job, {"endpoint": "acme/restyle-max/3d-to-video",
                       "input": {"video_url": {"$file": str(self.guide)}, "resolution": "480P"}})
        (job / "context.json").write_text(json.dumps(self.CTX))
        fj.do_upload(job, KEY)
        spec = json.loads((job / "ready.json").read_text())
        E = self._estimate()
        base = {"endpoint": spec["endpoint"], "input": spec["input"], "line_items": [{"usd": E}]}
        for bad in (dict(base, estimate_usd=E, offline=True, live_price=None),         # offline quote
                    dict(base, estimate_usd=E, offline=False, live_price={"x": 1}),     # forged live price
                    dict(base, estimate_usd=0.01, offline=False, live_price=self.LIVE), # hand-lowered estimate
                    dict(base, estimate_usd=E, offline=False, live_price=self.LIVE,
                         input=dict(spec["input"], resolution="1080P"))):              # input differs from upload
            with self.assertRaises(fj.Stop):
                fj.prepare(job, bad)
        (job / "context.json").write_text(json.dumps(dict(self.CTX, dry_run=True)))
        with self.assertRaises(fj.Stop):
            fj.prepare(job, dict(base, estimate_usd=E, offline=False, live_price=self.LIVE))   # dry-run job

    def test_gateway_error_on_submit_is_unknown_not_rejected(self):
        fj = self.fj
        job = self._job("U1")
        fj.approve([job], "yes", 2 * self._estimate())
        STATE["post_status"] = 502
        try:
            with self.assertRaises(fj.Stop):
                fj.submit(job, KEY)
        finally:
            STATE["post_status"] = None
        self.assertEqual(json.loads((job / "state.json").read_text())["status"], "submission_unknown")
        with self.assertRaises(fj.Stop):
            fj.submit(job, KEY)                             # claim lock + status: never a second POST
        with self.assertRaises(fj.Stop):
            fj.abandon(job, "looks failed")                 # not without a clean history search
        self.assertEqual(STATE["posts"], 1)

    def test_claimed_but_unsent_job_can_be_closed(self):
        fj = self.fj
        job = self._job("K1")
        fj.approve([job], "yes", 2 * self._estimate())
        os.close(os.open(job / "claim.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY))   # crash right after the lock
        with self.assertRaises(fj.Stop):
            fj.submit(job, KEY)                             # lock held: never POSTs
        fj.abandon(job, "crashed before the POST")
        self.assertEqual(json.loads((job / "state.json").read_text())["status"], "abandoned")
        self.assertEqual(STATE["posts"], 0)

    def test_models_override_needs_test_mode(self):
        from r2r_common import load_profile
        real_path = HERE.parent.parent / "models" / (PROFILE + ".json")
        override_path = Path(self.models) / (PROFILE + ".json")
        host = os.environ.pop("R2R_FAL_TEST_HOST")
        try:
            # A real profile may already be calibrated. Check the selected source,
            # not the incidental presence of calibration data in its pricing.
            profile = load_profile(PROFILE)
            self.assertEqual(Path(profile["_path"]).resolve(), real_path.resolve())
            self.assertEqual(profile["pricing"], json.loads(real_path.read_text())["pricing"])
        finally:
            os.environ["R2R_FAL_TEST_HOST"] = host
        self.assertEqual(Path(load_profile(PROFILE)["_path"]).resolve(), override_path.resolve())

    def test_env_file_reading(self):
        fj = self.fj
        d = self.tmp / "proj" / "restyle"
        (d / "jobs" / "b" / "G01").mkdir(parents=True)
        (d / "restyle.json").write_text(json.dumps({"credential": {"env_file": ".env"}}))
        env = d / ".env"
        env.write_text("# comment\nFAL_KEY=\n")
        os.chmod(env, 0o600)
        self.assertIsNone(fj.key_from_env_file(env))                         # unfilled placeholder
        self.assertEqual(fj.env_file_for([d / "jobs" / "b" / "G01"]).resolve(), env.resolve())   # found from a job folder
        for text, want in (("FAL_KEY=abc:def\n", "abc:def"), ('export FAL_KEY="abc:def"\n', "abc:def"),
                           ("FAL_KEY=abc:def  # mine\n", "abc:def"), ("OTHER=x\nFAL_API_KEY='abc:def'\n", "abc:def")):
            env.write_text(text)
            self.assertEqual(fj.key_from_env_file(env), want)
        env.write_text("FAL_KEY=a\nFAL_API_KEY=b\n")
        with self.assertRaises(fj.Stop):
            fj.key_from_env_file(env)                                       # two different keys
        env.write_text("FAL_KEY=abc:def\n")
        os.chmod(env, 0o644)
        with self.assertRaisesRegex(fj.Stop, "chmod 600"):
            fj.key_from_env_file(env)                                       # readable by others
        os.chmod(env, 0o600)
        saved = os.environ.pop("FAL_KEY")
        try:
            self.assertEqual(fj.fal_key(env_file=env), "abc:def")            # .env used when nothing is exported
            env.write_text("FAL_KEY=\n")
            with self.assertRaisesRegex(fj.Stop, "Keychain"):
                fj.fal_key(env_file=env)                                    # empty: test mode never reads Keychain
        finally:
            os.environ["FAL_KEY"] = saved

    def test_refuses_foreign_hosts(self):
        with self.assertRaises(self.fj.Stop):
            self.fj.api("https://evil.example/x", KEY)

    def test_schema_validation(self):
        openapi = {"paths": {"/x": {"post": {"requestBody": {"content": {"application/json": {
            "schema": {"$ref": "#/components/schemas/In"}}}}}}},
            "components": {"schemas": {"In": {"required": ["video_url"], "properties": {
                "video_url": {"type": "string"}, "resolution": {"enum": ["480P", "768P"], "type": "string"},
                "reference_image_urls": {"type": "array", "maxItems": 2}}}}}}
        ok = self.fj.validate_input({"video_url": "https://a", "resolution": "480P"}, openapi)
        self.assertEqual(ok, [])
        bad = self.fj.validate_input({"resolution": "720p", "seed": 1, "reference_image_urls": [1, 2, 3]}, openapi)
        self.assertEqual(len(bad), 4)                # missing video_url, bad enum, unknown seed, too many refs


if __name__ == "__main__":
    unittest.main()
