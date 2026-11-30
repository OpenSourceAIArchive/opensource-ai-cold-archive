![Open-Source AI Cold-Storage Archive Banner](assets/banner.png)

<p align="center">
  <img src="https://shields.io" alt="Python 3.8+">
  <img src="https://shields.io" alt="100% Offline">
  <img src="https://shields.io" alt="97 Models Indexed">
  <img src="https://shields.io" alt="MIT License">
</p>

# Open-Source AI Cold-Storage Archive

An independent, non-commercial initiative dedicated to locally archiving open-source AI models, weights, tokenizers, and configurations onto offline cold storage to ensure long-term accessibility without cloud reliance.

![Offline AI Archiving & Verification Pipeline](assets/workflow.png)

### Key Capabilities
* **Pre-Flight Verification:** Validates metadata, license approvals, byte sizes, and drive capacity before downloading.
* **Self-Contained Snapshots:** Downloads complete model directories with zero symlinks for total offline portability.
* **Strict Offline Verifier:** Enforces offline flags, validates binary headers (`.safetensors`, `.gguf`), and runs local file checks.
* **Self-Updating Catalog:** Automatically marks completion checkmarks once models pass offline verification.

---

## Repository Contents

* **`scripts/`**: Includes `offline_ai_model_archive_v4_rMk4SB.py` (72 general/specialized open models) and `offline_ai_model_archive_gated_v5_qQG6fV.py` (25 gated Hugging Face model families).
* **`docs/`**: Features reference documentation such as `Gated Hugging Face Free Models.pdf`.

## Quick Start

Requires Python 3.8+ and `huggingface_hub`. Run the archiving scripts via terminal:
```bash
python3 scripts/offline_ai_model_archive_v4_rMk4SB.py
python3 scripts/offline_ai_model_archive_gated_v5_qQG6fV.py
```

## Hardware Donations & Contact

This non-commercial project relies on repurposed or retired SATA hard drives (1TB+) for cold storage. 
* **Email:** [hardware.openarchive@gmail.com](mailto:hardware.openarchive@gmail.com)
* **Location:** Greater Noida / Noida / Delhi NCR
