"""Small negative and positive tests for the source-bound alignment validator."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parent / "validate_chapter.py"
spec = importlib.util.spec_from_file_location("validate_chapter", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ValidateChapterTest(unittest.TestCase):
    def setUp(self):
        self.h = b'<chapter><w xml:id="a" ref="GEN 1:1!1" pos="noun">x</w></chapter>'
        self.f = b'<osis><verse sID="Gen.1.1"/>Mot<note>ignore</note>.<verse eID="Gen.1.1"/></osis>'
        self.d = {"scope": "Gen.1.1–1",
                  "sources": {"macula": {"blob": module.git_blob(self.h)},
                              "lsg": {"expected_current_blob": module.git_blob(self.f),
                                      "chapter_prose_sha256": hashlib.sha256(b"Mot.").hexdigest()}},
                  "relations": [{"kind": "translation", "hebrew": ["a"], "french": [[1, 1, 0, 3]]}],
                  "statistics": {"relations": 1, "hebrew_units": 1, "french_units": 1,
                                 "lexical_content_units": 1, "lexical_content_translation": 1,
                                 "translation": {"relations": 1, "hebrew_units": 1, "french_units": 1, "single_original_relations": 1},
                                 "contextual": {"relations": 0, "hebrew_units": 0, "french_units": 0, "single_original_relations": 0}}}
    def test_valid(self):
        self.assertEqual(module.validate(self.d, self.h, self.f), self.d["statistics"])
    def test_shared_target_boundary(self):
        extra = b'<chapter><w xml:id="b" ref="GEN 2:1!1" pos="noun">y</w></chapter>'
        self.d["sources"]["macula"]["segments"] = [
            {"blob": module.git_blob(self.h), "native_chapter": 1,
             "native_first": 1, "native_last": 1, "lsg_first": 1, "lsg_last": 1},
            {"blob": module.git_blob(extra), "native_chapter": 2,
             "native_first": 1, "native_last": 1, "lsg_first": 1, "lsg_last": 1}]
        self.d["relations"][0]["hebrew"].append("b")
        self.d["statistics"].update(hebrew_units=2, lexical_content_units=2,
                                    lexical_content_translation=2)
        self.d["statistics"]["translation"].update(hebrew_units=2, single_original_relations=0)
        self.assertEqual(module.validate(self.d, self.h, self.f, (extra,)),
                         self.d["statistics"])

    def test_partial_native_segment(self):
        self.h = b'<chapter><w xml:id="a" ref="GEN 1:1!1" pos="noun">x</w><w xml:id="b" ref="GEN 1:1!2" pos="noun">y</w></chapter>'
        self.d["sources"]["macula"]["blob"] = module.git_blob(self.h)
        segment = {"blob": module.git_blob(self.h), "native_chapter": 1,
                   "native_first": 1, "native_last": 1, "lsg_first": 1, "lsg_last": 1,
                   "native_ordinals": [2, 2]}
        self.d["sources"]["macula"]["segments"] = [segment]
        self.d["relations"][0]["hebrew"] = ["b"]
        self.assertEqual(module.validate(self.d, self.h, self.f), self.d["statistics"])
        for bounds in ([0, 2], [2, 3], [2, 1], [True, 2], None):
            bad = copy.deepcopy(self.d)
            bad["sources"]["macula"]["segments"][0]["native_ordinals"] = bounds
            with self.assertRaises(ValueError):
                module.validate(bad, self.h, self.f)
        bad = copy.deepcopy(self.d)
        bad["relations"][0]["hebrew"] = ["a"]
        with self.assertRaisesRegex(ValueError, "Unknown MACULA ID"):
            module.validate(bad, self.h, self.f)

    def test_explicit_target_addition(self):
        self.f = self.f.replace(b"Mot", b"Mot plus")
        self.d["sources"]["lsg"].update(
            expected_current_blob=module.git_blob(self.f),
            chapter_prose_sha256=hashlib.sha256(b"Mot plus.").hexdigest())
        self.d["statistics"]["french_units"] = 2
        entry = {"french": [[1, 2, 4, 8]], "reason": "added_in_target", "note": "Synthetic addition"}
        self.d["additions"] = [entry]
        self.assertEqual(module.validate(self.d, self.h, self.f), self.d["statistics"])
        for bad in ([{**entry, "note": ""}], [{**entry, "french": [[1, 2, 4, 7]]}],
                    [{**entry, "french": [[1, 1, 0, 3]]}], [entry, entry], []):
            self.d["additions"] = bad
            with self.assertRaises(ValueError):
                module.validate(self.d, self.h, self.f)

    def test_target_only_verse(self):
        self.f = self.f.replace(b"</osis>", b'<verse sID="Gen.1.2"/>Ajout.<verse eID="Gen.1.2"/></osis>')
        self.d["scope"] = "Gen.1.1–2"
        self.d["sources"]["lsg"].update(
            expected_current_blob=module.git_blob(self.f),
            chapter_prose_sha256=hashlib.sha256(b"Mot.\nAjout.").hexdigest())
        self.d["sources"]["macula"]["segments"] = [
            {"blob": module.git_blob(self.h), "native_chapter": 1,
             "native_first": 1, "native_last": 1, "lsg_first": 1, "lsg_last": 1}]
        self.d["target_only_verses"] = {"2": "Synthetic gap"}
        self.d["additions"] = [{"french": [[2, 1, 0, 5]], "reason": "added_in_target",
                                "note": "Synthetic gap"}]
        self.d["statistics"]["french_units"] = 2
        self.assertEqual(module.validate(self.d, self.h, self.f), self.d["statistics"])
        for declaration in ({}, {"1": "overlap", "2": "Synthetic gap"},
                            {"2": ""}, {"2": "different evidence"}, {"3": "outside"}):
            bad = copy.deepcopy(self.d)
            bad["target_only_verses"] = declaration
            with self.assertRaises(ValueError):
                module.validate(bad, self.h, self.f)
        bad = copy.deepcopy(self.d)
        bad["additions"] = []
        bad["relations"][0]["french"].append([2, 1, 0, 5])
        with self.assertRaisesRegex(ValueError, "target-only"):
            module.validate(bad, self.h, self.f)
        bad = copy.deepcopy(self.d)
        bad["additions"] = []
        with self.assertRaisesRegex(ValueError, "target-only"):
            module.validate(bad, self.h, self.f)

    def test_bad_offset(self):
        self.d["relations"][0]["french"][0][3] = 2
        with self.assertRaisesRegex(ValueError, "offset"):
            module.validate(self.d, self.h, self.f)
    def test_wrong_source(self):
        with self.assertRaisesRegex(ValueError, "blob mismatch"):
            module.validate(self.d, self.h, self.f + b" ")
    def test_wrong_id(self):
        self.d["relations"][0]["hebrew"] = ["b"]
        with self.assertRaisesRegex(ValueError, "Unknown MACULA ID"):
            module.validate(self.d, self.h, self.f)
    def test_missing_coverage(self):
        self.d["relations"].clear()
        with self.assertRaisesRegex(ValueError, "coverage"):
            module.validate(self.d, self.h, self.f)
    def test_duplicate(self):
        self.d["relations"].append(copy.deepcopy(self.d["relations"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate relation"):
            module.validate(self.d, self.h, self.f)

if __name__ == "__main__":
    unittest.main()
