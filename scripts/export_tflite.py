"""Create FP32 and optional FP16 TFLite artifacts and verify logits on validation photos."""
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
import torch
from torch.utils.data import DataLoader
from torchvision.transforms.functional import to_pil_image

from compare_outputs import compare_outputs, prediction
from train import GROUP_LABELS, SnakeDataset, get_transforms, load_model
from split import identities


@torch.no_grad()
def save_reference_io(model, output_dir, loader, n_samples=20):
    if n_samples < 1:
        raise ValueError("Need at least one reference")
    model.eval()
    device = next(model.parameters()).device
    references = []
    for images, _, _, paths in loader:
        for image, path in zip(images, paths):
            logits = model(image.unsqueeze(0).to(device))[0].cpu().numpy()
            rgb = (image * torch.tensor([.229, .224, .225])[:, None, None]
                   + torch.tensor([.485, .456, .406])[:, None, None])
            png = io.BytesIO()
            to_pil_image((rgb * 255).round().clamp(0, 255).byte()).save(png, format="PNG")
            references.append(dict(prediction(len(references), logits), path=path,
                                   png=base64.b64encode(png.getvalue()).decode("ascii")))
            if len(references) == n_samples:
                break
        if len(references) == n_samples:
            break
    if not references:
        raise ValueError("No reference photos")
    (output_dir / "reference_io.json").write_text(json.dumps(references), encoding="utf8")
    return references


def verify_model_equivalence(tflite_path, references, tolerance):
    from ai_edge_litert.interpreter import Interpreter
    interpreter = Interpreter(model_content=tflite_path.read_bytes())
    interpreter.allocate_tensors()
    inp, = interpreter.get_input_details()
    out, = interpreter.get_output_details()
    if (list(inp["shape"]) != [1, 224, 224, 3] or list(out["shape"]) != [1, 7]
            or inp["dtype"] != np.float32 or out["dtype"] != np.float32):
        raise ValueError("Unexpected TFLite I/O shape or dtype")
    transform = get_transforms(False)
    actual = []
    for ref in references:
        with Image.open(io.BytesIO(base64.b64decode(ref["png"]))) as image:
            tensor = transform(image).permute(1, 2, 0).unsqueeze(0).contiguous().numpy()
        interpreter.set_tensor(inp["index"], tensor)
        interpreter.invoke()
        actual.append(prediction(ref["index"], interpreter.get_tensor(out["index"])[0]))
    if not compare_outputs(references, actual, tolerance)[0]:
        raise ValueError(f"Equivalence failed for {tflite_path.name}")


def compress_weights(fp32, target):
    """Store large constants as half precision while retaining Android float32 kernels and I/O."""
    import copy
    import flatbuffers
    from ai_edge_litert import schema_py_generated as schema

    model = schema.ModelT.InitFromObj(schema.Model.GetRootAsModel(fp32.read_bytes()))
    graph, = model.subgraphs
    code = schema.OperatorCodeT()
    code.builtinCode = code.deprecatedBuiltinCode = schema.BuiltinOperator.DEQUANTIZE
    code.version = 2
    model.operatorCodes.append(code)
    unpack = []
    for index, tensor in enumerate(list(graph.tensors)):
        data = model.buffers[tensor.buffer].data
        if tensor.type != schema.TensorType.FLOAT32 or data is None or len(data) < 4096:
            continue
        half = copy.copy(tensor)
        half.type = schema.TensorType.FLOAT16
        half.name += b"_fp16"
        model.buffers[half.buffer].data = np.frombuffer(data, "<f4").astype("<f2").view(np.uint8)
        tensor.buffer = 0
        op = schema.OperatorT()
        op.opcodeIndex = len(model.operatorCodes) - 1
        op.inputs, op.outputs = [len(graph.tensors)], [index]
        graph.tensors.append(half)
        unpack.append(op)
    if not unpack:
        raise ValueError("No compressible weights")
    graph.operators = unpack + graph.operators
    builder = flatbuffers.Builder(0)
    builder.Finish(model.Pack(builder), file_identifier=b"TFL3")
    target.write_bytes(builder.Output())


def export_tflite(model, output_dir, references, fp16=False, calibration=None):
    from onnx2tf import convert
    with TemporaryDirectory(dir=output_dir) as tmp:
        work = Path(tmp)
        onnx = work / "model.onnx"
        torch.onnx.export(model.cpu().eval(), torch.zeros(1, 3, 224, 224), onnx,
                          opset_version=18, external_data=False, input_names=["image"],
                          output_names=["logits"])
        convert(input_onnx_file_path=str(onnx), output_folder_path=str(work),
                tflite_backend="flatbuffer_direct", non_verbose=True)
        artifacts = {"model.onnx": onnx}
        for bits in ([32, 16] if fp16 else [32]):
            model_file = work / f"model_float{bits}.tflite"
            if bits == 16:
                compress_weights(artifacts["model_fp32.tflite"], model_file)
            verify_model_equivalence(model_file, references, 1e-4 if bits == 32 else .01)
            artifacts[f"model_fp{bits}.tflite"] = model_file
        hashes = {name: hashlib.sha256(file.read_bytes()).hexdigest() for name, file in artifacts.items()}
        card = {"input_shape": [1, 224, 224, 3], "output_classes": GROUP_LABELS,
                "preprocessing": "RGB/255, ImageNet mean and std", "output": "logits",
                "sha256": hashes, "reference_count": len(references), "calibration": calibration}
        for name, file in artifacts.items():
            file.replace(output_dir / name)
        (output_dir / "model_card.json").write_text(json.dumps(card, indent=2), encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--val-manifest", type=Path, default=Path("data/splits/val.csv"))
    parser.add_argument("--images-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--calibration", type=Path)
    parser.add_argument("--fp16", action="store_true")
    parser.add_argument("--ref-samples", type=int, default=20)
    args = parser.parse_args()
    model, checkpoint = load_model(args.checkpoint, "cpu")
    dataset = SnakeDataset(args.val_manifest, args.images_root, get_transforms(False), is_train=False)
    if identities(dataset.samples) != checkpoint.get("val_ids"):
        parser.error("Use the original validation set for export references")
    calibration = None
    if args.calibration:
        calibration = json.loads(args.calibration.read_text())
        if (calibration["group_labels"] != GROUP_LABELS or not 0 <= calibration["reject_threshold"] <= 1
                or not 0 < calibration["temperature"] < math.inf
                or calibration["checkpoint_sha256"] != hashlib.sha256(args.checkpoint.read_bytes()).hexdigest()):
            parser.error("Invalid or mismatched calibration")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    refs = save_reference_io(model, args.output_dir, DataLoader(dataset), args.ref_samples)
    export_tflite(model, args.output_dir, refs, args.fp16, calibration)
    print(f"Verified TFLite export in {args.output_dir}")


if __name__ == "__main__":
    main()
