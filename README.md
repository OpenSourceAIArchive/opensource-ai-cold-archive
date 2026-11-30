![Open-Source AI Cold-Storage Archive Banner](assets/banner.png)

<p align="center">
  <img src="https://shields.io" alt="Python 3.8+">
  <img src="https://shields.io" alt="100% Offline">
  <img src="https://shields.io" alt="97 Models Indexed">
  <img src="https://shields.io" alt="MIT License">
</p>

# Open-Source AI Cold-Storage Archive

An independent, non-commercial initiative dedicated to locally archiving open-source AI models, weights, tokenizers, and configurations onto offline cold storage to ensure long-term local accessibility without reliance on cloud infrastructure.

## Project Overview

As open-weight machine learning models evolve, older versions, specialized regional/scientific checkpoints, and gated community releases risk deprecation or restricted access. This project maintains a verified, symlink-free, checksum-validated offline archive stored across SATA hard drives.

### Key Capabilities
* **Pre-Flight Verification:** Queries live repository metadata to verify reachability, gated license approvals, exact byte sizes, and available destination drive capacity before downloading.
* **Self-Contained Physical Snapshots:** Downloads complete model directories (`config.json`, `tokenizer.json`, and all `.safetensors` / `.gguf` shards) with zero symlinks for full offline portability.
* **Strict Offline Dry-Run Verifier:** Enforces `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`, validates binary headers (`.safetensors` and `.gguf`), verifies shard index maps, and runs `local_files_only=True` checks.
* **Self-Updating Catalog Tracking:** Automatically records `[✓]` completion checkmarks inside the scripts once a model passes offline verification.

---

## Repository Contents

### `scripts/`
1. **`offline_ai_model_archive_v4_rMk4SB.py`** — Cross-platform interactive manager covering **72 open-weight and specialized models** organized across three tiers (Mid-Range, High/Flagship, and Specialized/Regional/Science/Legacy).
2. **`offline_ai_model_archive_gated_v5_qQG6fV.py`** — Dedicated manager covering **25 gated free Hugging Face model families** (including Llama, Gemma, MedGemma, FLUX, Stable Diffusion 3.5, Sarvam-1, IndicTrans2, and Pyannote), featuring interactive Hugging Face token login and license gate checks.

### `docs/`
* **`Gated Hugging Face Free Models.pdf`** — Curated reference catalog of gated open-weight models targeted for local preservation.

---

## Quick Start & Usage

### Requirements
* Python 3.8+ (Windows, Linux, macOS, or Android/Termux)
* `huggingface_hub` (automatically installed on first run if missing)
* Optional: `transformers` (enables deep `AutoConfig` and `AutoTokenizer` dry-run verification)

### Running the Archivers
```bash
# 1. Archive general open-weight & specialized models (72 models)
python3 scripts/offline_ai_model_archive_v4_rMk4SB.py

# 2. Archive gated free Hugging Face models (25 model families)
python3 scripts/offline_ai_model_archive_gated_v5_qQG6fV.py
```

Each script provides an interactive terminal menu to select individual model IDs (e.g., `M01 M06` or `G01-G10`), run pre-flight disk space checks, and execute strict offline dry-run tests on existing drives.

---

## Hardware & Storage Donations

Archiving full-precision weights and multi-modal checkpoints requires multi-terabyte cold storage. This project relies on **repurposed, wiped, or retired 1TB+ SATA hard drives** (3.5" or 2.5") sourced through hardware donations and IT Asset Disposition (ITAD) sustainability initiatives.

All donated drives are used strictly for non-commercial open-source preservation and are credited in this repository.

## Contact & Hardware Donations

If your organization has retired or surplus SATA hard drives available for donation (local pickup available in **Greater Noida / Noida / Delhi NCR**), please reach out:

* **Email:** [hardware.openarchive@gmail.com](mailto:hardware.openarchive@gmail.com)
* **Maintainer:** ADMIN
* **GitHub:** Open an issue in the **[Issues](../../issues)** tab
