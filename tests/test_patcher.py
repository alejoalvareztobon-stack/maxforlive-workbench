import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from patcher import Patch, STARTERS, load, validate  # noqa: E402


class StarterTests(unittest.TestCase):
    def test_default_metadata_is_max_9(self):
        self.assertEqual(Patch().patcher["appversion"]["major"], 9)
        for make in STARTERS.values():
            self.assertEqual(make().patcher["appversion"]["major"], 9)
        self.assertEqual(Patch(9, max_minor=1, max_revision=5).patcher["appversion"]["revision"], 5)

    def test_each_starter_validates_for_both_versions(self):
        for kind, make in STARTERS.items():
            for version in (8, 9):
                with self.subTest(kind=kind, version=version):
                    doc = make(version).document()
                    self.assertEqual(doc["patcher"]["appversion"]["major"], version)
                    self.assertEqual(validate(doc, kind), ([], []))
                    self.assertEqual(doc, json.loads(json.dumps(doc, allow_nan=False)))

    def test_packaged_starters_match_generator(self):
        names = {"audio-effect": "StereoTrim", "midi-effect": "MidiThrough", "instrument": "SinePluck"}
        for kind, name in names.items():
            with self.subTest(kind=kind):
                supplied = ROOT / "assets" / "starters" / f"{name}.maxpat"
                self.assertEqual(load(supplied), STARTERS[kind]().document())

    def test_legacy_and_modern_starter_graphs_match(self):
        for kind, make in STARTERS.items():
            with self.subTest(kind=kind):
                old, new = make(8).patcher, make(9).patcher
                old.pop("appversion")
                new.pop("appversion")
                self.assertEqual(old, new)

    def test_audio_trim_paths_and_initial_value(self):
        graph = STARTERS["audio-effect"]().patcher
        cords = {(tuple(x["patchline"]["source"]), tuple(x["patchline"]["destination"])) for x in graph["lines"]}
        for source, outlet, dest, inlet in [(2, 0, 7, 0), (2, 1, 8, 0), (7, 0, 9, 0),
                                           (8, 0, 9, 1), (6, 0, 7, 1), (6, 0, 8, 1),
                                           (4, 0, 3, 0), (3, 0, 5, 0), (5, 0, 6, 0)]:
            self.assertIn(((f"obj-{source}", outlet), (f"obj-{dest}", inlet)), cords)
        dial = next(x["box"] for x in graph["boxes"] if x["box"]["maxclass"] == "live.dial")
        self.assertEqual(dial["saved_attribute_attributes"]["valueof"]["parameter_initial"], [0.5])
        self.assertIn(dial["id"], graph["parameters"])

    def test_midi_through_raw_path(self):
        graph = STARTERS["midi-effect"]().patcher
        self.assertEqual(graph["lines"], [{"patchline": {"source": ["obj-3", 0], "destination": ["obj-4", 0]}}])

    def test_pluck_velocity_and_trigger(self):
        graph = STARTERS["instrument"]().patcher
        by_id = {x["box"]["id"]: x["box"] for x in graph["boxes"]}
        self.assertEqual(by_id["obj-5"]["text"], "t b i")
        self.assertEqual(by_id["obj-8"]["text"], "/ 635.")
        self.assertEqual(by_id["obj-10"]["text"], "$1 5 0. 180")


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.doc = STARTERS["midi-effect"]().document()

    def errors(self):
        return "\n".join(validate(self.doc)[0])

    def test_duplicate_ids(self):
        self.doc["patcher"]["boxes"].append(copy.deepcopy(self.doc["patcher"]["boxes"][0]))
        self.assertIn("duplicate object id", self.errors())

    def test_invalid_endpoint(self):
        self.doc["patcher"]["lines"][0]["patchline"]["destination"] = ["obj-4", 1]
        self.assertIn("outside", self.errors())

    def test_dangling_endpoint(self):
        self.doc["patcher"]["lines"][0]["patchline"]["source"] = ["obj-404", 0]
        self.assertIn("does not exist", self.errors())

    def test_boolean_port_rejected(self):
        self.doc["patcher"]["lines"][0]["patchline"]["source"][1] = True
        self.assertIn("invalid source", self.errors())

    def test_nested_scope(self):
        p = Patch()
        p.box(1, "newobj", [10, 10, 100, 22], 0, [], text="p nested", patcher=self.doc["patcher"])
        self.assertEqual(validate(p.document()), ([], []))
        self.doc["patcher"]["lines"][0]["patchline"]["source"] = ["obj-1", 0]
        self.assertIn("patcher/obj-1/lines[0]", validate(p.document())[0][0])

    def test_warnings_for_duplicate_connections(self):
        self.doc["patcher"]["lines"].append(self.doc["patcher"]["lines"][0])
        self.assertIn("duplicate patchline", validate(self.doc)[1][0])

    def test_missing_host_markers(self):
        errors, _ = validate(self.doc, "audio-effect")
        self.assertEqual(len(errors), 2)

    def test_malformed_box_does_not_crash(self):
        self.doc["patcher"]["boxes"][0]["box"]["maxclass"] = []
        self.assertIn("missing maxclass", validate(self.doc, "midi-effect")[0][0])

    def test_unresolved_parameter_metadata(self):
        self.doc["patcher"]["parameters"] = {"obj-999": ["Missing", "Missing", 0]}
        self.assertIn("missing object obj-999", validate(self.doc)[1][0])

    def test_ambiguous_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "bad.maxpat"
            for body in ('{"patcher":{},"patcher":{}}', '{"patcher":{"rect":[NaN,0,1,1]}}'):
                file.write_text(body, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load(file)


class CLITests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "patcher.py"), *args],
                              text=True, capture_output=True)

    def test_create_validate_protect_overwrite_and_reject_amxd(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "a device.maxpat"
            result = self.call("new", "audio-effect", str(file))
            self.assertEqual(result.returncode, 0, result.stderr)
            original = file.read_bytes()
            self.assertEqual(self.call("validate", str(file), "--kind", "audio-effect", "--strict").returncode, 0)
            self.assertNotEqual(self.call("new", "midi-effect", str(file)).returncode, 0)
            self.assertEqual(file.read_bytes(), original)
            self.assertEqual(self.call("new", "midi-effect", str(file), "--force").returncode, 0)
            self.assertNotEqual(self.call("validate", str(file), "--kind", "audio-effect").returncode, 0)
            native = file.with_suffix(".amxd")
            self.assertNotEqual(self.call("new", "audio-effect", str(native)).returncode, 0)
            self.assertFalse(native.exists())

    def test_strict_warnings_multiple_files(self):
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one.maxpat", Path(temp) / "two.maxpat"
            doc = STARTERS["midi-effect"]().document()
            doc["patcher"]["lines"].append(doc["patcher"]["lines"][0])
            one.write_text(json.dumps(doc), encoding="utf-8")
            two.write_text(json.dumps(STARTERS["audio-effect"]().document()), encoding="utf-8")
            self.assertEqual(self.call("validate", str(one), str(two)).returncode, 0)
            result = self.call("validate", str(one), str(two), "--strict")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("two.maxpat: 0 error(s), 0 warning(s)", result.stdout)

    def test_explicit_version_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "target.maxpat"
            for options, expected in (([], (9, 0, 0)), (["--max-major", "8"], (8, 0, 0)),
                                      (["--max-version", "8.6.2"], (8, 6, 2)),
                                      (["--max-version", "9.1.5"], (9, 1, 5)),
                                      (["--max-version", "9.2.2"], (9, 2, 2))):
                with self.subTest(options=options):
                    result = self.call("new", "audio-effect", str(path), "--force", *options)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    version = load(path)["patcher"]["appversion"]
                    self.assertEqual(tuple(version[key] for key in ("major", "minor", "revision")), expected)
            for options in (["--max-version", "9.1"], ["--max-version", "10.0.0"],
                            ["--max-major", "8", "--max-version", "9.1.5"]):
                self.assertNotEqual(self.call("new", "audio-effect", str(path), "--force", *options).returncode, 0)


if __name__ == "__main__":
    unittest.main()
