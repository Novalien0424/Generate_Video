"""Exercise the small-player review on real decoded frames, including a one-frame error."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont


SCRIPT = Path(__file__).resolve().parents[1] / "screen_reads.py"


class ContrastTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import screen_reads
        cls.reader = screen_reads

    def test_retry_preserves_source_and_both_polarities(self):
        for ink in ("white", "black"):
            with self.subTest(ink=ink):
                pic = Image.new("RGB", (60, 24), "#2785fe")
                ImageDraw.Draw(pic).rectangle((24, 3, 34, 18), fill=ink)
                original = pic.tobytes()
                with patch.object(self.reader, "read_line", side_effect=["", "go"]) as read:
                    self.assertEqual(self.reader.recognize(pic, "eng"), ("go", True))
                    enhanced = read.call_args.args[0]
                    self.assertEqual(enhanced.getpixel((0, 0)), 255)
                    self.assertEqual(enhanced.getpixel((28, 12)), 0)
                self.assertEqual(pic.tobytes(), original)

    def test_retain_the_first_read_and_skip_nearly_blank_images(self):
        for reply, mark in [("an error", 255), ("", 134), ("", 122)]:
            pic = Image.new("L", (60, 24), 122)
            pic.putpixel((30, 12), mark)
            with patch.object(self.reader, "read_line", return_value=reply) as read:
                self.assertEqual(self.reader.recognize(pic, "eng"), (reply, False))
                self.assertEqual(read.call_count, 1)


class ReadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.video = cls.root / "fixture.mp4"
        for i in range(2):
            im = Image.new("RGB", (640, 360), "white")
            draw = ImageDraw.Draw(im)
            draw.text((320, 180), "BLUE" if i else "RED", fill="black",
                      font=ImageFont.load_default(size=80), anchor="mm")
            im.save(cls.root / f"{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-framerate", "2", "-i", str(cls.root / "%d.png"),
                        "-vf", "fps=10", "-pix_fmt", "yuv420p", "-c:v", "mpeg4", str(cls.video)],
                       check=True, timeout=10)

    def run_read(self, rows, *args):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps(rows))
        dest = self.root / (self._testMethodName + ".png")
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.video), str(plan), str(dest), *args],
                           capture_output=True, text=True, timeout=15)
        self.assertEqual(r.stderr, "")
        return r.returncode, json.loads(r.stdout), dest

    def test_displayed_start_exclusive_end_and_output_protection(self):
        plan = [dict(start_s=.015, end_s=.5, text="RED", box=[.1, .2, .9, .8])]
        code, report, sheet = self.run_read(plan)
        self.assertEqual(code, 0)
        self.assertEqual([x["frame"] for x in report["reads"][0]["samples"]], [0, 2, 4])
        self.assertNotIn("all_samples_match", report)
        original = sheet.read_bytes()
        self.assertEqual(self.run_read(plan)[0], 2)
        self.assertEqual(sheet.read_bytes(), original)

    def test_bad_boxes_and_intervals(self):
        row = dict(start_s=0, end_s=1, text="BLUE", box=[0, .15, 1, .85])
        for change in (dict(box=[0, 0, 1, 1.01]), dict(box=[0, .4, 1, .4]),
                       dict(box=[0, 0, .00001, 1]), dict(text=""), dict(end_s=1.01),
                       dict(start_s=-.01), dict(start_s=1), dict(extra=1)):
            with self.subTest(change=change):
                code, detail, target = self.run_read([row | change])
                self.assertEqual(code, 2, detail)
                self.assertFalse(target.exists())

    @unittest.skipUnless(shutil.which("tesseract"), "local Tesseract not installed")
    def test_ocr_flags_one_frame_late(self):
        langs = subprocess.run(["tesseract", "--list-langs"], text=True, capture_output=True, check=True)
        if "eng" not in langs.stdout.splitlines():
            self.skipTest("no English trained data")
        row = dict(start_s=.4, end_s=1, text="BLUE", box=[.18, .26, .82, .74])
        code, report, _ = self.run_read([row, row | {"start_s": .5}], "--ocr", "eng")
        self.assertEqual(code, 1, report)
        self.assertFalse(report["all_samples_match"])
        self.assertEqual([x["match"] for x in report["reads"][0]["samples"]], [False, True, True])
        self.assertTrue(all(x["match"] for x in report["reads"][1]["samples"]))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class SlotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.video = cls.make_video("wide", (640, 360))
        cls.portrait = cls.make_video("portrait", (360, 640))
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import screen_reads
        cls.reader = screen_reads

    @classmethod
    def make_video(cls, name, size):
        image = Image.new("RGB", size, "blue")
        width, height = size
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, width // 8 - 1, height - 1), fill="red")
        draw.rectangle((width // 8, 0, width // 4 - 1, height - 1), fill="lime")
        source = cls.root / f"{name}.png"
        image.save(source)
        video = cls.root / f"{name}.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-loop", "1", "-framerate", "10", "-i", str(source),
                        "-t", "1", "-c:v", "ffv1", str(video)], check=True, timeout=10)
        return video

    def read_command(self, boxes, *flags, video=None):
        plan = self.root / "slot_plan.json"
        plan.write_text(json.dumps([dict(start_s=0, end_s=1, text="edge", box=box) for box in boxes]))
        dest = self.root / f"{self._testMethodName}.png"
        command = [sys.executable, str(SCRIPT), str(video or self.video), str(plan), str(dest), *flags]
        return command, plan, dest

    def read_slot(self, boxes, *flags, video=None):
        command, _, dest = self.read_command(boxes, *flags, video=video)
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout), dest

    def test_cover_maps_boxes_clips_edges_and_keeps_actual_pixels(self):
        code, report, sheet = self.read_slot([[.25, .25, .75, .75], [0, .25, .25, .75], [0, 0, .1, 1]],
                                             "--slot", "240x180")
        self.assertEqual(code, 1, report)
        self.assertEqual(report["slot"]["fit"], "cover")
        self.assertEqual(report["slot"]["picture_box_px"], [-40, 0, 280, 180])
        self.assertFalse(report["all_reads_visible"])
        self.assertNotIn("all_samples_match", report)
        full, partial, outside = report["reads"]
        self.assertEqual([r["visibility"] for r in report["reads"]], ["full", "partial", "outside"])
        self.assertEqual(full["visible_slot_box_px"], [40, 45, 200, 135])
        self.assertEqual(partial["planned_slot_box_px"], [-40, 45, 40, 135])
        self.assertEqual(partial["visible_slot_box_px"], [0, 45, 40, 135])
        self.assertIsNone(outside["visible_slot_box_px"])
        self.assertTrue(all(sample["box_px"] is None for sample in outside["samples"]))
        with Image.open(sheet) as picture:
            self.assertEqual(picture.getpixel((25, 55)), (0, 0, 255))
            self.assertEqual(picture.getpixel((25, 170)), (0, 255, 0))
            self.assertNotIn(picture.getpixel((25, 285)), ((255, 0, 0), (0, 255, 0), (0, 0, 255)))

    def test_contain_keeps_edges_and_excludes_letterbox_from_crops(self):
        code, report, sheet = self.read_slot([[0, 0, 1, 1]], "--slot", "240x180", "--fit", "contain")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["slot"]["picture_box_px"], [0, 22.5, 240, 157.5])
        self.assertEqual(report["slot"]["raster_picture_box_px"], [0, 22, 240, 157])
        self.assertTrue(report["all_reads_visible"])
        self.assertEqual(report["reads"][0]["visible_slot_box_px"], [0, 22, 240, 157])
        with Image.open(sheet) as picture:
            self.assertEqual(picture.getpixel((10, 20)), (255, 0, 0))
            self.assertEqual(picture.getpixel((10, 154)), (255, 0, 0))

    def test_portrait_source_cover_clips_top_and_bottom(self):
        code, report, _ = self.read_slot([[.25, 0, .75, .2], [.25, .4, .75, .6]],
                                         "--slot", "240x180", "--fit", "cover", video=self.portrait)
        self.assertEqual(code, 1, report)
        self.assertLess(report["slot"]["picture_box_px"][1], 0)
        self.assertEqual([r["visibility"] for r in report["reads"]], ["outside", "full"])

    def test_portrait_slot_cover_and_full_read(self):
        code, report, _ = self.read_slot([[.45, .25, .55, .75]], "--slot", "180x320")
        self.assertEqual(code, 0, report)
        self.assertLess(report["slot"]["picture_box_px"][0], 0)
        self.assertEqual(report["reads"][0]["visibility"], "full")

    def test_nonsquare_source_pixels_map_to_square_display(self):
        squeezed = self.root / "squeezed.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.video), "-vf", "scale=480:360,setsar=4/3",
                        "-c:v", "ffv1", str(squeezed)], check=True, timeout=10)
        code, report, sheet = self.read_slot([[0, .25, .25, .75]], "--slot", "240x180", video=squeezed)
        self.assertEqual(code, 1, report)
        self.assertEqual(report["slot"]["picture_box_px"], [-40, 0, 280, 180])
        self.assertEqual(report["reads"][0]["visible_slot_box_px"], [0, 45, 40, 135])
        with Image.open(sheet) as picture:
            self.assertEqual(picture.getpixel((25, 65)), (0, 255, 0))

    def test_ocr_gets_only_visible_pixels_and_skips_outside(self):
        _, plan, sheet = self.read_command([[0, .25, .25, .75], [0, 0, .1, 1]])
        args = argparse.Namespace(video=self.video, plan=plan, sheet=sheet, size=None,
                                  slot=(240, 180), fit="cover", ocr="eng")
        with patch.object(self.reader, "recognize", return_value=("edge", False)) as read:
            report = self.reader.check(args)
        self.assertEqual(read.call_count, 3)
        for sample in read.call_args_list:
            image = sample.args[0]
            self.assertEqual(image.size, (40, 90))
            self.assertEqual(image.getpixel((20, 45)), (0, 255, 0))
        self.assertFalse(report["all_reads_visible"])
        self.assertTrue(all(sample["match"] for sample in report["reads"][0]["samples"]))
        self.assertTrue(all(sample["ocr_skipped"] == "no visible pixels" for sample in report["reads"][1]["samples"]))

    def test_bad_slot_flags(self):
        for flags in (("--slot", "240"), ("--slot", "0x180"), ("--slot", "119x100"),
                      ("--slot", "1921x180"), ("--slot", "200x180", "--size", "384"),
                      ("--fit", "cover"), ("--slot", "240x180", "--fit", "stretch")):
            with self.subTest(flags=flags):
                command, _, dest = self.read_command([[0, 0, 1, 1]], *flags)
                result = subprocess.run(command, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertFalse(dest.exists())
