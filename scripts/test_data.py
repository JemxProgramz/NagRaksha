import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import dedup
import manifest
import quality_gate
import split


class DataTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.photos = self.root / "raw" / "inaturalist_india"
        self.photos.mkdir(parents=True)
        self.photo = self.photos / "single.PNG"
        Image.new("RGB", (32, 32), (10, 20, 30)).save(self.photo)

    def test_single_photo_survives_apply(self):
        result = dedup.find_duplicates(self.photos, dry_run=False, quarantine_dir=self.root / "q")
        self.assertTrue(self.photo.exists())
        self.assertEqual(result, (0, 0, 0))

    def test_preview_and_quarantine_agree(self):
        (self.photos / "copy.png").write_bytes(self.photo.read_bytes())
        Image.new("RGB", (32, 32), (10, 20, 31)).save(self.photos / "near.png")
        with patch.object(dedup, "perceptual_hash", lambda path: "01" if path.name == "near.png" else "00"):
            preview = dedup.find_duplicates(self.photos, hash_threshold=1)
            self.assertEqual(len(list(self.photos.iterdir())), 3)
            actual = dedup.find_duplicates(self.photos, hash_threshold=1, dry_run=False,
                                           quarantine_dir=self.root / "q")
        self.assertEqual(preview, (0, 1, 1))
        self.assertEqual(actual, preview)
        self.assertEqual(len(list(self.photos.iterdir())), 1)

    def test_existing_quarantine_does_not_overwrite_original_files(self):
        (self.photos / "copy.png").write_bytes(self.photo.read_bytes())
        existing = self.root / "q" / "exact_dupes" / self.photo.name
        existing.parent.mkdir(parents=True)
        existing.write_bytes(b"previous")
        with self.assertRaises(FileExistsError):
            dedup.find_duplicates(self.photos, dry_run=False, quarantine_dir=self.root / "q")
        self.assertTrue(self.photo.exists())
        self.assertEqual(existing.read_bytes(), b"previous")

    def test_quality_samples_each_file_once(self):
        result = quality_gate.calibrate_thresholds(self.photos)
        self.assertEqual(result["n_analyzed"], 1)
        self.assertEqual(result["suggested_thresholds"]["blur_min"], result["blur"]["p15"])

    def test_only_unambiguous_labels_are_mapped(self):
        for label in ("  ", "nonvenomous", "cobra or common_krait", "na"):
            with self.subTest(label=label):
                self.assertIsNone(manifest.map_to_group(label))
        self.assertEqual(manifest.map_to_group(" NAJA NAJA "), "cobra_type")

    def test_metadata_uses_relative_paths_and_per_photo_licences(self):
        for folder in ["a", "b"]:
            (self.photos / folder).mkdir()
            (self.photos / folder / "same.png").write_bytes(self.photo.read_bytes())
        (self.photos / "meta.csv").write_text(
            "file_name,class_name,licence,observation_id\n"
            "a/same.png,cobra,CC0,001\n"
            "b/same.png,common_krait,CC-BY,002\n"
        )
        rows = manifest.scan_source("example", {"path": self.photos, "group_field": "class_name",
                                                 "licence": "source-wide"})
        self.assertEqual({Path(r["path"]).as_posix(): (r["group_label"], r["licence"], r["observation_id"])
                          for r in rows},
                         {"a/same.png": ("cobra_type", "CC0", "001"),
                          "b/same.png": ("krait_type", "CC-BY", "002")})
        self.assertEqual(rows[0]["sha256"], hashlib.sha256(self.photo.read_bytes()).hexdigest())

    def test_relative_source_with_missing_metadata(self):
        from contextlib import chdir
        (self.photos / "meta.csv").write_text(
            "file_name,class_name,licence,observation_id\nsingle.PNG,cobra,CC0,\n"
        )
        with chdir(self.root):
            self.assertEqual(manifest.scan_source("example", {
                "path": "raw/inaturalist_india", "group_field": "class_name"
            }), [])

    def test_shared_photo_rejected_even_with_different_observation_ids(self):
        row = {"observation_id": "a", "sha256": "a" * 64}
        other = {"observation_id": "b", "sha256": "b" * 64}
        self.assertFalse(split.verify_splits([row], [other], [dict(row, observation_id="c")]))
        self.assertFalse(split.verify_splits([row], [other], [dict(row, sha256="c" * 64)]))
        self.assertTrue(split.verify_splits([row], [other], [{"observation_id": "c", "sha256": "c" * 64}]))

    def dataset(self):
        from train import SnakeDataset
        csv = self.root / "train.csv"
        csv.write_text("path,source,licence,observation_id,group_label,sha256\n"
                       f"single.PNG,inaturalist_india,CC0,42,cobra_type,{hashlib.sha256(self.photo.read_bytes()).hexdigest()}\n")
        return SnakeDataset(csv, self.root / "raw")

    def test_correct_source_and_batch_shape(self):
        image, target, observation, path = self.dataset()[0]
        self.assertEqual(image.getpixel((0, 0)), (10, 20, 30))
        self.assertEqual((target, observation, Path(path).name), (0, "42", self.photo.name))

    def test_unreadable_photo_never_becomes_a_training_sample(self):
        dataset = self.dataset()
        self.photo.write_bytes(b"corrupt")
        with self.assertRaises((OSError, ValueError)):
            dataset[0]

    def test_licence_summary_comes_from_manifest(self):
        csv = self.root / "manifest.csv"
        csv.write_text("path,source,licence,observation_id,group_label\n"
                       "a.jpg,inaturalist_india,CC0,1,cobra_type\n"
                       "b.jpg,inaturalist_india,CC-BY,2,krait_type\n")
        output = self.root / "data_licences.json"
        subprocess.run([sys.executable, Path(__file__).with_name("collect_licences.py").resolve(),
                        "--manifest", csv, "--output", output], cwd=self.root, check=True)
        sources = json.loads(output.read_text())["sources"]
        self.assertEqual(set(sources), {"inaturalist_india"})
        self.assertEqual(sources["inaturalist_india"]["licences"], {"CC0": 1, "CC-BY": 1})


if __name__ == "__main__":
    unittest.main()
