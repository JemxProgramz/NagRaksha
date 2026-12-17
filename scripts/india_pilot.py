"""Collect a licensed iNaturalist pilot. Run from the repository root."""

import argparse
import csv
import hashlib
import io
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from collections import defaultdict

import requests
from PIL import Image, ImageOps

TAXA = {
    "cobra_type": ("Naja naja", "Naja kaouthia"),
    "krait_type": ("Bungarus",),
    "russells_viper": ("Daboia russelii",),
    "saw_scaled_viper": ("Echis carinatus",),
    "pit_viper": ("Trimeresurus", "Craspedocephalus", "Hypnale hypnale"),
    "other_venomous": ("Hydrophis",),
    "not_a_snake": ("Calotes versicolor", "Hemidactylus"),
}
LICENCES = {
    "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "cc-by": "https://creativecommons.org/licenses/by/4.0/",
    "cc-by-sa": "https://creativecommons.org/licenses/by-sa/4.0/",
}
FIELDS = (
    "path", "source", "licence", "observation_id", "group_label",
    "taxon", "photo_id", "attribution", "observation_url", "photo_url", "sha256",
)


def candidates(taxa):
    for taxon in taxa:
        response = requests.get(
            "https://api.inaturalist.org/v1/observations",
            params={
                "place_id": 6681, "taxon_name": taxon, "quality_grade": "research",
                "photo_license": ",".join(LICENCES), "per_page": 120,
            },
            timeout=30,
        )
        response.raise_for_status()
        results = response.json()
        print(f"{taxon}: {results['total_results']} matching observations", flush=True)
        for item in results["results"]:
            photo = next((p for p in item["photos"] if p["license_code"] in LICENCES
                          and p.get("attribution") and p.get("url")), None)
            if photo:
                yield item, photo
        time.sleep(1.1)


def group_for(name):
    genus = name.split(" ", 1)[0]
    return next((label for label, taxa in TAXA.items() if name in taxa or genus in taxa), None)


def snakeclef_candidates(metadata):
    wanted = defaultdict(dict)
    with metadata.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            label = group_for(row["binomial_name"])
            observation = row["observation_id"]
            photo = Path(row["image_path"]).stem
            if row["code"] == "IN" and label and observation.isdecimal() and photo.isdecimal():
                wanted[int(observation)][int(photo)] = label
    matched = defaultdict(list)
    observations = sorted(wanted)
    for start in range(0, len(observations), 100):
        response = requests.get(
            "https://api.inaturalist.org/v1/observations",
            params={"id": ",".join(map(str, observations[start:start + 100])), "per_page": 100},
            timeout=45,
        )
        response.raise_for_status()
        for item in response.json()["results"]:
            if 6681 not in item["place_ids"] or item["quality_grade"] != "research":
                continue
            current_group = group_for(item["taxon"]["name"])
            for photo in item["photos"]:
                label = wanted[item["id"]].get(photo["id"])
                if label and label == current_group and photo["license_code"] in LICENCES:
                    if photo.get("attribution") and photo.get("url"):
                        matched[label].append((item, photo))
        time.sleep(1.1)
    print(f"Joined {len(observations)} SnakeCLEF observations to their current iNaturalist records.", flush=True)
    return matched


def download(root, entry):
    item, photo = entry
    url = photo["url"].replace("/square.", "/medium.")
    path = root / f"{item['id']}-{photo['id']}.jpg"
    try:
        if path.exists():
            data = path.read_bytes()
        else:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            data = response.content
        with Image.open(io.BytesIO(data)) as image:
            if image.format != "JPEG" or min(image.size) < 100:
                return None
            image.load()
            pixels = ImageOps.grayscale(image).resize((9, 8), Image.Resampling.LANCZOS).tobytes()
    except (OSError, requests.RequestException) as error:
        print(f"Skipped photo {photo['id']}: {error}", flush=True)
        return None
    fingerprint = 0
    for y in range(8):
        for x in range(8):
            idx = y * 9 + x
            fingerprint = (fingerprint << 1) | int(pixels[idx] > pixels[idx + 1])
    row = {
        "path": path.name, "source": root.name, "licence": LICENCES[photo["license_code"]],
        "observation_id": f"inaturalist:{item['id']}", "taxon": item["taxon"]["name"],
        "photo_id": photo["id"], "attribution": photo["attribution"],
        "observation_url": item["uri"], "photo_url": url, "sha256": hashlib.sha256(data).hexdigest(),
    }
    return row, fingerprint, data


def collect(directory, limit, metadata=None):
    root = directory / "raw" / "inaturalist_india"
    root.mkdir(parents=True, exist_ok=True)
    rows = []
    fingerprints = []
    hashes = set()
    observations = set()
    matched = snakeclef_candidates(metadata) if metadata else {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for label, taxa in TAXA.items():
            use_metadata = metadata is not None and label != "not_a_snake"
            if use_metadata:
                entries = sorted(matched.get(label, []), key=lambda entry: entry[1]["id"])
            else:
                # shortcut: one recent page per taxon for pilot and non-snake examples.
                entries = list({item["id"]: (item, photo) for item, photo in candidates(taxa)}.values())
            accepted = 0
            for start in range(0, len(entries), 16):
                batch = entries[start:start + 16]
                for result in pool.map(lambda entry: download(root, entry), batch):
                    if result is None:
                        continue
                    row, fingerprint, data = result
                    if row["sha256"] in hashes or (not use_metadata and row["observation_id"] in observations):
                        continue
                    if any((fingerprint ^ other).bit_count() <= 4 for other in fingerprints):
                        continue
                    (root / row["path"]).write_bytes(data)
                    row["group_label"] = label
                    rows.append(row)
                    hashes.add(row["sha256"])
                    observations.add(row["observation_id"])
                    fingerprints.append(fingerprint)
                    accepted += 1
                    if not use_metadata and accepted == limit:
                        break
                if not use_metadata and accepted == limit:
                    break
            print(f"{label}: {accepted} usable images", flush=True)

    if not rows:
        raise SystemExit("No usable images. No manifest written.")
    manifest = directory / "manifest.csv"
    temp = manifest.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/india-pilot"))
    parser.add_argument("--per-group", type=int, default=60)
    parser.add_argument("--snakeclef", type=Path, help="Optional SnakeCLEF iNaturalist training CSV")
    args = parser.parse_args()
    if args.per_group < 1:
        parser.error("--per-group must be positive")
    collect(args.output, args.per_group, args.snakeclef)
