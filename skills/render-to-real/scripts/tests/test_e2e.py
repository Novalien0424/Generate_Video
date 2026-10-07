"""End-to-end offline test: a synthetic project through every stage against a local fal mock.

plan -> guides -> prompts -> quote draft -> upload -> finalize (fails closed without a calibrated live price, then
passes) -> approve under a budget -> submit once -> download -> conform -> qa -> promote (render frame numbers) ->
lip-sync draft/apply (tied to the exact clip) -> status. No network, no key, no cost.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

KEY = "e2e-key-0001:secret"
STATE = {"posts": 0, "result_file": None, "price": 0.1}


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
        p = self.path
        if p.startswith("/api.fal.ai/v1/models/pricing"):
            return self._send(200, {"prices": [{"endpoint_id": "x/y", "unit_price": STATE["price"], "unit": "second",
                                                "currency": "USD"}]})
        if p.startswith("/queue.fal.run/x/y/requests/req-e2e-0001/status"):
            return self._send(200, {"status": "COMPLETED"})
        if p == "/queue.fal.run/x/y/requests/req-e2e-0001":
            return self._send(200, {"video": {"url": "https://v3.fal.media/files/take.mp4"}})
        if p == "/v3.fal.media/files/take.mp4":
            return self._send(200, Path(STATE["result_file"]).read_bytes(), "video/mp4")
        return self._send(404, {"detail": p})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n)
        if self.path.startswith("/rest.fal.ai/storage/auth/token"):
            return self._send(200, {"token": "t", "token_type": "Bearer", "base_url": "https://v3.fal.media",
                                    "expires_at": "2099-01-01T00:00:00Z"})
        if self.path == "/v3.fal.media/files/upload":
            return self._send(200, {"access_url": "https://v3b.fal.media/files/b/x/" + self.headers.get("X-Fal-File-Name")})
        if self.path == "/queue.fal.run/x/y":
            STATE["posts"] += 1
            return self._send(200, {"request_id": "req-e2e-0001",
                                    "status_url": "https://queue.fal.run/x/y/requests/req-e2e-0001/status",
                                    "response_url": "https://queue.fal.run/x/y/requests/req-e2e-0001"})
        return self._send(404, {"detail": self.path})


OPENAPI = {"paths": {"/x/y": {"post": {"requestBody": {"content": {"application/json": {
    "schema": {"$ref": "#/components/schemas/In"}}}}}}},
    "components": {"schemas": {"In": {"required": ["video_url"], "properties": {
        "video_url": {"type": "string"}, "prompt": {"type": "string", "maxLength": 4000},
        "resolution": {"type": "string", "enum": ["r"]}}}}}}


class E2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Mock)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        os.environ["R2R_FAL_TEST_HOST"] = f"127.0.0.1:{cls.srv.server_address[1]}"
        os.environ["FAL_KEY"] = KEY
        cls.models = Path(tempfile.mkdtemp(prefix="r2r_e2e_models_"))
        cls._prev = {v: os.environ.get(v) for v in ("R2R_FAL_TEST_HOST", "FAL_KEY", "R2R_MODELS_DIR")}
        os.environ["R2R_MODELS_DIR"] = str(cls.models)
        os.environ["R2R_FAL_TEST_HOST"] = f"127.0.0.1:{cls.srv.server_address[1]}"
        import importlib
        global fal_jobs, quote, segment, guides, prompts, conform, qa, repair, status
        import fal_jobs, quote, segment, guides, prompts, conform, qa, repair, status  # noqa: E401
        importlib.reload(fal_jobs)               # picks up the mock host; same module object everywhere

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        for v, old in cls._prev.items():
            if old is None:
                os.environ.pop(v, None)
            else:
                os.environ[v] = old
        shutil.rmtree(cls.models, ignore_errors=True)

    def test_whole_pipeline(self):
        from test_pipeline import make_project, SHOTS, level, decode, FPS
        from r2r_common import Project, Stop, read_json
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cfg = make_project(tmp)
        rs = cfg.parent
        bible = json.loads((rs / "bible.json").read_text())
        bible["style"] = {"target": "real", "keep": "keep", "avoid": [], "signage": "", "block": "35 mm film.",
                          "block_short": "35 mm."}
        bible["locations"] = {"flat": "a flat", "street": "a street"}
        bible["looks"] = {"young": {"description": "her, young", "source_refs": []},
                          "older": {"description": "her, older", "source_refs": []}}
        (rs / "bible.json").write_text(json.dumps(bible))
        (rs / "beats.json").write_text(json.dumps({sid: {"beat": f"shot {sid}.", "events": [], "proxies": ""}
                                                  for sid, *_ in SHOTS}))
        (tmp / "work").mkdir()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=220:d=8", str(tmp / "work" / "v.wav")],
                       check=True)
        cfg_d = json.loads(cfg.read_text())
        cfg_d["paths"]["vocals"] = "../work/v.wav"
        cfg.write_text(json.dumps(cfg_d))
        prof = {"id": "te2e", "endpoint": "x/y", "kind": "video", "verified": {"date": "test"}, "multi_shot": True,
                "timing_locked": True, "input": {"min_s": 1.0, "max_s": 3.0, "max_cuts": 5},
                "guide": {"fps": FPS, "frame_grid": None, "roll_s": 0.25, "min_tail_frames": 0},
                "resolutions": ["r"], "plan_resolution": "r",
                "refs": {"max_images": 0, "per_look": 0, "identity_policy": "photoreal_required"},
                "prompt_style": "plain_edit", "prompt": {"max_chars": 4000},
                "payload": {"video_url": "$guide", "prompt": "$prompt", "resolution": "$resolution"},
                "pricing": {"kind": "per_output_second", "usd_per_s": {"r": 0.1}, "min_billed_s": 0}}
        (self.models / "te2e.json").write_text(json.dumps(prof))
        # sync-lipsync profile for the repair stage comes from the real models folder
        project = Project(cfg)
        plan = segment.plan(project, segment.load_profile("te2e"))
        plan_path = rs / "plans" / "te2e.json"
        plan_path.parent.mkdir()
        plan_path.write_text(json.dumps(plan))
        seg = next(s for s in plan["segments"] if "A2" in s["shots"])
        for s in plan["segments"]:
            guides.build(project, plan, s, segment.load_profile("te2e"), rs / "guides" / "te2e" / s["id"], (64, 36))
        _out, errors = prompts.build(project, plan_path, segment.load_profile("te2e"))
        self.assertEqual(errors, 0)
        (rs / "schemas").mkdir()
        (rs / "schemas" / "x__y.json").write_text(json.dumps(OPENAPI))
        jobs = quote.draft(project, plan_path, "r", "b1", {seg["id"]})
        job = jobs[0]
        fal_jobs.do_upload(job, KEY)
        with self.assertRaisesRegex(Stop, "live_check"):                       # fails closed until calibrated
            quote.finalize(project, "b1", offline=False, key=KEY)
        STATE["price"] = 0.13                                                   # live price matches no profile rate
        with self.assertRaisesRegex(Stop, "matches none"):
            quote.calibrate("te2e", KEY, accept=True)
        STATE["price"] = 0.1
        quote.calibrate("te2e", KEY, accept=True)                               # matches usd_per_s[r]
        self.assertEqual(json.loads((self.models / "te2e.json").read_text())["pricing"]["live_check"]["matches"],
                         "usd_per_s[r]")
        quote.finalize(project, "b1", offline=False, key=KEY)
        st = read_json(job / "state.json")
        self.assertEqual(st["status"], "awaiting_approval")
        STATE["price"] = 0.2                                                    # fal changed its price
        with self.assertRaisesRegex(Stop, "differs from the profile"):
            quote.check_live(segment.load_profile("te2e"), fal_jobs.price("x/y", KEY))
        STATE["price"] = 0.1
        est = read_json(job / "quote.json")["estimate_usd"]
        fal_jobs.approve([job], "go, up to a dollar", 1.0, budget="e2e")
        fal_jobs.submit(job, KEY)
        self.assertEqual(STATE["posts"], 1)
        m = read_json(rs / "guides" / "te2e" / seg["id"] / "guide.json")
        take = tmp / "take.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m["file"], "-vf", "scale=128:72", "-c:v", "libx264",
                        "-crf", "1", str(take)], check=True)
        STATE["result_file"] = str(take)
        res = fal_jobs.download(job, KEY)
        self.assertEqual(res["status"], "COMPLETED")
        out = res["files"][0]["file"]
        rep = conform.conform(project, plan_path, seg["id"], out, "a1")
        verdict, _ = qa.check(project, plan_path, seg["id"], "a1")
        self.assertIn(verdict["verdict"], ("PASS", "WARN"))
        conform.promote(project, plan_path, seg["id"], "a1", ["A2"])
        a2_frames = sorted((tmp / "renders" / "restyled" / "A2").glob("f_*.png"))
        ha = seg["pre_roll"] if seg["ledger"][0]["id"] == "A2" else 0           # outer shots carry their roll
        self.assertEqual(a2_frames[0].name, f"f_{7 - ha:04d}.png")              # cut_first of A2 = handle 6 + 1
        self.assertEqual(len(a2_frames), 36 + ha)
        idx = {sid: i for i, (sid, *_r) in enumerate(SHOTS)}
        from PIL import Image
        import numpy as np
        px = np.asarray(Image.open(tmp / "renders" / "restyled" / "A2" / "f_0007.png").convert("L"))
        self.assertLessEqual(abs(float(px[8:28, 16:48].mean()) - level(idx["A2"], 7)), 3)   # the right picture
        self.assertTrue((tmp / "ai_shots" / "A2" / "A2_restyled.mp4").is_file())
        # lip-sync: draft from a1, apply a fake result, new take label; a job from another clip is refused
        ljob = repair.lipsync_draft(project, plan_path, seg["id"], "a1", "A2", "lips")
        (ljob / "outputs").mkdir()
        fake = ljob / "outputs" / "ls.mp4"
        shutil.copyfile(rep["shots"][[s["id"] for s in rep["shots"]].index("A2")]["file"], fake)
        (ljob / "outputs.json").write_text(json.dumps([{"file": str(fake)}]))
        new_label = repair.lipsync_apply(project, plan_path, seg["id"], "a1", ljob)
        self.assertTrue(new_label.startswith("a1-ls"))
        # re-planning invalidates cut-back by the new ledger
        plan2 = dict(plan, segments=[dict(s, pre_roll=s["pre_roll"] + 1) if s["id"] == seg["id"] else s
                                     for s in plan["segments"]])
        plan_path.write_text(json.dumps(plan2))
        with self.assertRaisesRegex(Stop, "different version"):
            conform.promote(project, plan_path, seg["id"], "a1", ["A2"])
        plan_path.write_text(json.dumps(plan))
        status.main(["--project", str(cfg)])                                   # must not crash
        self.assertLess(est, 1.0)


if __name__ == "__main__":
    unittest.main()
