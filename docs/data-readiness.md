# Week 1–2 data readiness

## SnakeCLEF India filter

The organizer's 2023 metadata uses `code` for country. India is `IN`. The iNaturalist training file has 4,989 India rows across 2,614 observations, the HerpMapper training file has 1,154 rows across 1,067 observations, and validation has 436 rows across 243 observations. These counts describe metadata candidates. The files do not contain a photo licence column. [SnakeCLEF 2023 downloads](https://www.imageclef.org/SnakeCLEF2023)

| File | Total metadata rows | India rows | India observations |
| --- | ---: | ---: | ---: |
| `SnakeCLEF2023-TrainMetadata-iNat.csv` | 154,301 | 4,989 | 2,614 |
| `SnakeCLEF2023-TrainMetadata-HM.csv` | 13,843 | 1,154 | 1,067 |
| `SnakeCLEF2023-ValMetadata.csv` | 14,117 | 436 | 243 |

The files are cached under `data/raw/snake_clef_2023/`. The official archive uses a self-signed certificate. The download used a one-time TLS exception for these public CSVs. India membership and licences were checked independently against iNaturalist for images selected from the metadata. The validation file stays outside training.

## Usability and licences

For the SnakeCLEF subset, match the training row's observation ID and photo ID against the original iNaturalist record. Require research grade, the India place ID, a current taxon matching the provisional group, and a decodable JPEG with a minimum side of 100 pixels. Accept CC0, CC BY and CC BY-SA photos and record attribution, source URLs and hashes in the manifest. Skip exact and close perceptual duplicates during download. Keep all eligible files from the mapped iNaturalist training CSV, and add a capped sample of Indian lizard photos for the non-snake group. HerpMapper images are outside this run because per-photo permissions have not been checked. [iNaturalist media licence guidance](https://help.inaturalist.org/en/support/solutions/articles/151000169918)

The independent iNaturalist pilot takes the same licence and image quality checks and samples one photo per observation. Its per-group cap describes a tooling run. The collected photos and models are local artifacts.

## Results

| Provisional group | SnakeCLEF training metadata rows | Usable images in SnakeCLEF-based set | Train | Validation | Test | Independent pilot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cobra-type | 96 | 17 | 7 | 7 | 3 | 60 |
| Krait-type | 148 | 21 | 14 | 3 | 4 | 60 |
| Russell's viper | 80 | 21 | 13 | 8 | 0 | 60 |
| Saw-scaled viper | 64 | 7 | 2 | 1 | 4 | 60 |
| Pit viper | 437 | 110 | 55 | 41 | 14 | 60 |
| Other venomous | 176 | 7 | 7 | 0 | 0 | 32 |
| Non-snake lizards | 0 | 60 | 44 | 6 | 10 | 60 |
| **Total** | **1,001** | **243** | **142** | **66** | **35** | **392** |

Metadata counts in this table refer to mapped rows from the iNaturalist training CSV. The SnakeCLEF-based set includes 183 matching snake photographs and 60 separate iNaturalist lizard photographs. The 243 images come from 142 observations. The split placed 99 observations in train, 21 in validation and 22 in test. Larger observations explain the difference between the observation and image ratios.

The independent pilot split 392 observations into 274 train, 58 validation and 60 test. Observation IDs and exact image hashes were disjoint across splits within each dataset. The two datasets share 70 observation IDs and 70 exact image hashes. Keep those overlaps together before combining the datasets or using one to evaluate a model trained on the other.

| Set | CC0 | CC BY | CC BY-SA |
| --- | ---: | ---: | ---: |
| SnakeCLEF-based | 18 | 217 | 8 |
| Independent pilot | 51 | 323 | 18 |

## Go or no-go

**Go for development and smoke testing. No-go for all-class evaluation or app deployment.** Other venomous has no validation or test images in the SnakeCLEF-based split. Russell's viper has no test images. Saw-scaled viper has one validation image. The separate pilot includes all groups but has only four test photos for other venomous and five non-snake test photos. Collect more independent observations for those groups and have faculty review class definitions before treating recall estimates as representative.

## Reproduction

Run from the repository root with Python, Requests and Pillow. Start with the official iNaturalist training CSV at the local path below.

```powershell
python -B scripts/india_pilot.py --snakeclef data/raw/snake_clef_2023/SnakeCLEF2023-TrainMetadata-iNat.csv --output data/india-snakeclef
python -B scripts/split.py --manifest data/india-snakeclef/manifest.csv --output-dir data/india-snakeclef/splits
```

The split assigns whole observation IDs to train, validation or test with seed 42. This is an internal split. Independent external evaluation and the faculty-approved class definitions remain separate requirements.
