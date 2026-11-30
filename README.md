![Open-Source AI Cold-Storage Archive Banner](assets/banner.png)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Mode-100%25%20Offline-brightgreen?style=for-the-badge" alt="100% Offline">
  <img src="https://img.shields.io/badge/Models%20Indexed-97-orange?style=for-the-badge" alt="97 Models Indexed">
  <img src="https://img.shields.io/badge/License-MIT-lightgrey?style=for-the-badge" alt="MIT License">
</p>

# Open-Source AI Cold-Storage Archive

An independent, non-commercial initiative dedicated to locally archiving open-source AI models, weights, tokenizers, and configurations onto offline cold storage to ensure long-term accessibility without cloud reliance.

![Offline AI Archiving & Verification Pipeline](assets/workflow.png)

### Key Capabilities
* **Pre-Flight Verification:** Validates metadata, license approvals, byte sizes, and drive capacity before downloading.
* **Self-Contained Snapshots:** Downloads complete model directories with zero symlinks for total offline portability.
* **Strict Offline Verifier:** Enforces offline flags, validates binary headers (`.safetensors`, `.gguf`), and runs local file checks.
* **Offline Inference Validation:** Loads archived snapshots into GPU VRAM or CPU RAM (`verify_inference.py`) to confirm zero runtime corruption.
* **Self-Updating Catalog:** Automatically marks completion checkmarks once models pass offline verification.

---

## Repository Contents

* **`scripts/`**:
  * `offline_ai_model_archive_v4.py` — Archives 72 general and specialized open-source models.
  * `offline_ai_model_archive_gated_v5.py` — Archives 25 gated Hugging Face model families.
  * `verify_inference.py` — Offline GPU/CPU inference verifier for `.gguf` and `.safetensors` snapshots.
* **`docs/`**:
  * `Gated_Hugging_Face_Free_Models_v2.pdf` — Reference guide for gated model approvals and local runtimes.
  * `Open_Source_AI_Models_Consolidated_Directory.pdf` — Consolidated catalog of indexed models.

---

## Quick Start

Requires Python 3.8+ and `huggingface_hub` (plus `llama-cpp-python` or `transformers` + `torch` for inference verification).

```bash
# 1. Archive open-source models
python3 scripts/offline_ai_model_archive_v4.py
python3 scripts/offline_ai_model_archive_gated_v5.py

# 2. Verify archived weights offline (auto-detects CUDA GPU or falls back to CPU)
./scripts/verify_inference.py /path/to/archived/model_folder
```

---

## Hardware Donations & Contact

This non-commercial project relies on repurposed or retired hardware for long-term AI preservation:

* **Cold Storage:** Retired 1TB+ SATA hard drives for air-gapped snapshot archiving.
* **Verification Compute:** Retired GPUs (8GB+ VRAM) to accelerate offline inference validation via `verify_inference.py`.
* **Email:** [hardware.openarchive@gmail.com](mailto:hardware.openarchive@gmail.com)
* **Location:** Greater Noida / Noida / Delhi NCR
