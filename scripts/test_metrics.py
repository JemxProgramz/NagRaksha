import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import torch
from PIL import Image
from torch.utils.data import DataLoader

from calibrate_temperature import find_reject_threshold
from compare_outputs import compare_outputs
from evaluate import compute_vch_rate, evaluate_model
from train import SnakeDataset, evaluate


class MetricsTest(unittest.TestCase):
    def test_sparse_holdout_keeps_paths_and_all_seven_classes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pilot").mkdir()
            Image.new("RGB", (8, 8)).save(root / "pilot" / "test.jpg")
            manifest = root / "test.csv"
            manifest.write_text("source,path,group_label,observation_id\npilot,test.jpg,not_a_snake,42\n")
            dataset = SnakeDataset(manifest, root, lambda image: torch.arange(7.0), is_train=False)
            loader = DataLoader(dataset)
            preds, targets, ids, paths = evaluate_model(torch.nn.Identity(), loader, "cpu")
            self.assertEqual((preds, targets, ids), ([6], [6], ["42"]))
            self.assertEqual(Path(paths[0]).name, "test.jpg")
            _, _, metrics = evaluate(torch.nn.Identity(), loader, torch.nn.CrossEntropyLoss(), "cpu")
            self.assertEqual(len(metrics["per_class"]), 7)
            self.assertEqual(len(metrics["confusion_matrix"]), 7)
            self.assertIsNone(metrics["venomous_called_harmless_rate"])

    def test_no_venomous_examples_means_rate_and_interval_are_unknown(self):
        result = compute_vch_rate([6], [6])
        self.assertEqual(result["total"], 0)
        for key in ("rate", "ci_low", "ci_high"):
            self.assertIsNone(result[key])
        self.assertEqual(compute_vch_rate([0, 1, 6], [6, 1, 6])["rate"], 0.5)

    def threshold(self, logits, targets):
        batch = (logits, torch.tensor(targets), ["a", "b"], ["a.jpg", "b.jpg"])
        return find_reject_threshold(torch.nn.Identity(), [batch], "cpu", 1.0)

    def test_threshold_can_reject_a_wrong_answer_but_keep_a_correct_one(self):
        logits = torch.zeros(2, 7)
        logits[0, 6], logits[1, 1] = 2.5, 3.5
        confidence = logits.softmax(1).amax(1)
        threshold = self.threshold(logits, [0, 1])
        self.assertTrue(confidence[0] < threshold <= confidence[1])

    def test_threshold_requires_evidence_and_a_feasible_solution(self):
        logits = torch.zeros(2, 7)
        logits[:, 6] = 100
        for targets in ([0, 1], [6, 6]):
            with self.subTest(targets=targets), self.assertRaisesRegex(ValueError, "(?i)threshold|venomous|vch"):
                self.threshold(logits, targets)

    def test_unavailable_rate_in_reports(self):
        from reporting import format_vch
        self.assertIn("unavailable", format_vch(compute_vch_rate([6], [6])))

    def test_output_comparison_requires_matching_ids_counts_shapes_and_values(self):
        ref = dict(index=0, output=[1.0] + [0.0] * 6, predicted_class=0, confidence=1.0)
        self.assertTrue(compare_outputs([ref], [ref])[0])
        for outputs in ([dict(ref, index=7)], [ref, ref], [dict(ref, output=[1.0])],
                        [dict(ref, output=[100.0] + [0.0] * 6)],
                        [dict(ref, output=[float("nan")] * 7)]):
            with self.subTest(outputs=outputs):
                try:
                    matched, _ = compare_outputs([ref], outputs)
                except ValueError:
                    continue
                self.assertFalse(matched)
