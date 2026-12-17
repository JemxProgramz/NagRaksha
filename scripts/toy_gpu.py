"""Run a CUDA training smoke test on two synthetic image classes."""

import argparse
import json
from pathlib import Path

import torch
from torch import nn


def sample(seed):
    generator = torch.Generator().manual_seed(seed)
    images = 0.12 * torch.randn(64, 1, 16, 16, generator=generator)
    images[:32, :, :, 6:10] += 1
    images[32:, :, 6:10, :] += 1
    labels = torch.arange(64) // 32
    return images.cuda(), labels.cuda()


def main(output):
    if not torch.cuda.is_available():
        raise SystemExit("CUDA is unavailable in this Python environment.")
    torch.manual_seed(42)
    model = nn.Sequential(
        nn.Conv2d(1, 8, 3),
        nn.ReLU(),
        nn.Flatten(),
        nn.Linear(8 * 14 * 14, 2),
    ).cuda()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    inputs, labels = sample(1)
    losses = []
    for _ in range(20):
        optimizer.zero_grad()
        loss = nn.functional.cross_entropy(model(inputs), labels)
        loss.backward()
        optimizer.step()
        losses.append(loss.item())

    with torch.inference_mode():
        test_inputs, test_labels = sample(2)
        accuracy = (model(test_inputs).argmax(dim=1) == test_labels).float().mean().item()
    if losses[-1] >= losses[0] or accuracy < 0.95:
        raise SystemExit("The toy model failed its CUDA training check.")
    report = {
        "device": torch.cuda.get_device_name(),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "training_images": len(labels),
        "test_images": len(test_labels),
        "steps": len(losses),
        "initial_loss": losses[0],
        "final_loss": losses[-1],
        "test_accuracy": accuracy,
    }
    output.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), output / "toy_model.pt")
    (output / "metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("models/toy-gpu"))
    main(parser.parse_args().output)
