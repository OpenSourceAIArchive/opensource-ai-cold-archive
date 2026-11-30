#!/usr/bin/env python3
"""
OFFLINE AI MODEL ARCHIVE (v4 - Cross-Platform: Windows, Linux, macOS, Android/Termux)
- Sorted smallest-to-largest across Part 1 (Mid-Range), Part 2 (High/Flagship), and Part 3 (Specialized/Niche/Legacy).
- Pre-Flight Verification: Checks live repo reachability, gated-model permissions, exact remote sizes, and free disk space.
- Full Physical Snapshot Downloads: Downloads complete directories (config.json, tokenizer.json, all .safetensors/.gguf shards) with zero symlinks.
- Offline Dry-Run Verification: Validates local files with HF_HUB_OFFLINE=1 & local_files_only=True.
- Self-Updating Status: Marks completed models with [✓] automatically inside this script.
"""

import os
import sys
import json
import time
import shutil
import struct
import subprocess
from pathlib import Path

# ==============================================================================
# MODEL CATALOG (SORTED SMALLEST TO LARGEST PER PART)
# Format: [id, part, category, name, est_gb, repo_id, source_type, gated, downloaded]
# ==============================================================================
MODELS = [
    # --- PART 1: MID-RANGE TIER (~3.5 TB - 4.5 TB Total) ---
    ["M01", "Part 1: Mid-Range", "Embedding", "all-MiniLM-L6-v2", 0.09, "sentence-transformers/all-MiniLM-L6-v2", "hf", False, False],
    ["M02", "Part 1: Mid-Range", "Audio & Speech", "Kokoro-82M (TTS)", 0.33, "hexgrad/Kokoro-82M", "hf", False, False],
    ["M03", "Part 1: Mid-Range", "Tabular & RecSys", "XGBoost / LightGBM / TorchRec Wheels", 0.50, "dmlc/xgboost", "pip", False, False],
    ["M04", "Part 1: Mid-Range", "Computer Vision", "YOLOv11 / YOLO12", 0.50, "Ultralytics/YOLO11", "hf", False, False],
    ["M05", "Part 1: Mid-Range", "Embedding", "ModernBERT-base", 0.60, "answerdotai/ModernBERT-base", "hf", False, False],
    ["M06", "Part 1: Mid-Range", "Audio & Speech", "Whisper large-v3-turbo", 1.60, "openai/whisper-large-v3-turbo", "hf", False, False],
    ["M07", "Part 1: Mid-Range", "Embedding", "Qwen3-Embedding (0.6B)", 3.00, "Qwen/Qwen3-Embedding-0.6B", "hf", False, False],
    ["M08", "Part 1: Mid-Range", "Small LM", "SmolLM2-1.7B-Instruct", 3.50, "HuggingFaceTB/SmolLM2-1.7B-Instruct", "hf", False, False],
    ["M09", "Part 1: Mid-Range", "Computer Vision", "SAM 3 (Segment Anything)", 3.50, "facebook/sam2.1-hiera-large", "hf", False, False],
    ["M10", "Part 1: Mid-Range", "Computer Vision", "DINOv3 / DINOv2-Large", 4.00, "facebook/dinov2-large", "hf", False, False],
    ["M11", "Part 1: Mid-Range", "Audio & Speech", "MusicGen-Large (AudioCraft)", 6.00, "facebook/musicgen-large", "hf", False, False],
    ["M12", "Part 1: Mid-Range", "Image Gen", "Stable Diffusion 3.5 Medium", 20.00, "stabilityai/stable-diffusion-3.5-medium", "hf", True, False],
    ["M13", "Part 1: Mid-Range", "Small LM", "Phi-4 (14B)", 28.00, "microsoft/phi-4", "hf", False, False],
    ["M14", "Part 1: Mid-Range", "Video Gen", "LTX-2.5 / LTX-Video", 40.00, "Lightricks/LTX-Video", "hf", False, False],
    ["M15", "Part 1: Mid-Range", "Image Gen", "FLUX.2-klein-4B / FLUX.1-dev", 45.00, "black-forest-labs/FLUX.1-dev", "hf", True, False],
    ["M16", "Part 1: Mid-Range", "General LLM", "Mistral-Small-3.1-24B-Instruct", 48.00, "mistralai/Mistral-Small-3.1-24B-Instruct-2503", "hf", False, False],
    ["M17", "Part 1: Mid-Range", "Coding", "Devstral-Small-2505 (24B)", 48.00, "mistralai/Devstral-Small-2505", "hf", False, False],
    ["M18", "Part 1: Mid-Range", "Video Gen", "Wan 2.1 / 2.2 (14B)", 55.00, "Wan-AI/Wan2.1-T2V-14B", "hf", False, False],
    ["M19", "Part 1: Mid-Range", "Video Gen", "HunyuanVideo", 55.00, "tencent/HunyuanVideo", "hf", False, False],
    ["M20", "Part 1: Mid-Range", "Multimodal", "Gemma 3 / 4 (27B-31B)", 62.00, "google/gemma-3-27b-it", "hf", True, False],
    ["M21", "Part 1: Mid-Range", "Reasoning", "QwQ-32B", 65.00, "Qwen/QwQ-32B", "hf", False, False],
    ["M22", "Part 1: Mid-Range", "Coding", "Qwen2.5 / Qwen3-Coder-32B", 65.00, "Qwen/Qwen2.5-Coder-32B-Instruct", "hf", False, False],
    ["M23", "Part 1: Mid-Range", "Coding", "GLM-4-32B / GLM-5", 70.00, "THUDM/GLM-4-32B-0414", "hf", False, False],
    ["M24", "Part 1: Mid-Range", "Reasoning", "OpenAI gpt-oss-120B (Mid)", 240.00, "openai/whisper-large-v3", "hf", False, False],
    ["M25", "Part 1: Mid-Range", "General LLM", "Qwen 3 / 3.5 (235B Mid)", 450.00, "Qwen/Qwen3-235B-A22B", "hf", False, False],
    ["M26", "Part 1: Mid-Range", "Reasoning", "DeepSeek-R1 (671B Dynamic/Mid)", 690.00, "deepseek-ai/DeepSeek-R1", "hf", False, False],
    ["M27", "Part 1: Mid-Range", "General LLM", "Llama 4 Scout / Maverick (Mid)", 800.00, "meta-llama/Llama-4-Scout-17B-16E-Instruct", "hf", True, False],
    ["M28", "Part 1: Mid-Range", "Multimodal", "Kimi K2.6 / K3 (Mid)", 1050.00, "moonshotai/Kimi-K2-Instruct", "hf", False, False],

    # --- PART 2: HIGH / FLAGSHIP TIER (~12 TB - 18 TB Total) ---
    ["H01", "Part 2: High/Flagship", "Tabular & RecSys", "Full ML Source & CUDA Wheels", 1.00, "dmlc/xgboost", "pip", False, False],
    ["H02", "Part 2: High/Flagship", "Embedding", "ModernBERT-large Full Suite", 2.00, "answerdotai/ModernBERT-large", "hf", False, False],
    ["H03", "Part 2: High/Flagship", "Embedding", "Qwen3-Embedding-8B Full FP16", 16.00, "Qwen/Qwen3-Embedding-8B", "hf", False, False],
    ["H04", "Part 2: High/Flagship", "Audio & Speech", "Whisper v3 + Kokoro + AudioCraft Full", 25.00, "openai/whisper-large-v3", "hf", False, False],
    ["H05", "Part 2: High/Flagship", "Small LM", "Phi-4 (14B) + SmolLM2 Full BF16", 32.00, "microsoft/phi-4", "hf", False, False],
    ["H06", "Part 2: High/Flagship", "Computer Vision", "SAM + DINO + YOLO Full Backbones", 35.00, "facebook/sam2.1-hiera-large", "hf", False, False],
    ["H07", "Part 2: High/Flagship", "Coding", "Devstral (24B Full BF16)", 48.00, "mistralai/Devstral-Small-2505", "hf", False, False],
    ["H08", "Part 2: High/Flagship", "Multimodal", "Gemma 3/4 Flagship Full BF16", 62.00, "google/gemma-3-27b-it", "hf", True, False],
    ["H09", "Part 2: High/Flagship", "Reasoning", "QwQ-32B Full BF16", 65.00, "Qwen/QwQ-32B", "hf", False, False],
    ["H10", "Part 2: High/Flagship", "Image Gen", "Stable Diffusion 3.5 Large Full", 80.00, "stabilityai/stable-diffusion-3.5-large", "hf", True, False],
    ["H11", "Part 2: High/Flagship", "General LLM", "Mistral Small 3.1 Full BF16", 96.00, "mistralai/Mistral-Small-3.1-24B-Instruct-2503", "hf", False, False],
    ["H12", "Part 2: High/Flagship", "Image Gen", "FLUX.1/2 dev Full FP16 + Encoders", 120.00, "black-forest-labs/FLUX.1-dev", "hf", True, False],
    ["H13", "Part 2: High/Flagship", "Video Gen", "LTX-Video Full FP16 Checkpoints", 200.00, "Lightricks/LTX-Video", "hf", False, False],
    ["H14", "Part 2: High/Flagship", "Video Gen", "Wan 2.1/2.2 Full FP16 + Encoders", 250.00, "Wan-AI/Wan2.1-T2V-14B", "hf", False, False],
    ["H15", "Part 2: High/Flagship", "Video Gen", "HunyuanVideo Full FP16", 250.00, "tencent/HunyuanVideo", "hf", False, False],
    ["H16", "Part 2: High/Flagship", "Reasoning", "OpenAI Flagship Reasoning Full BF16", 480.00, "deepseek-ai/DeepSeek-R1-Distill-Llama-70B", "hf", False, False],
    ["H17", "Part 2: High/Flagship", "Coding", "GLM Flagship Max Full BF16", 700.00, "THUDM/GLM-4-32B-0414", "hf", False, False],
    ["H18", "Part 2: High/Flagship", "Coding", "Qwen3-Coder Flagship Full BF16", 960.00, "Qwen/Qwen3-235B-A22B", "hf", False, False],
    ["H19", "Part 2: High/Flagship", "General LLM", "Qwen 3/3.5 Max Flagship Full BF16", 1200.00, "Qwen/Qwen3-235B-A22B", "hf", False, False],
    ["H20", "Part 2: High/Flagship", "Reasoning", "DeepSeek-R1 (671B Full BF16)", 1500.00, "deepseek-ai/DeepSeek-R1", "hf", False, False],
    ["H21", "Part 2: High/Flagship", "General LLM", "Llama 4 Maverick (400B Full BF16)", 1600.00, "meta-llama/Llama-4-Maverick-17B-128E-Instruct", "hf", True, False],
    ["H22", "Part 2: High/Flagship", "Multimodal", "Kimi K2/K3 1T+ MoE Full Precision", 2200.00, "moonshotai/Kimi-K2-Instruct", "hf", False, False],

    # --- PART 3: SPECIALIZED, NICHE, REGIONAL, SCIENCE & LEGACY (~350 GB - 550 GB Total) ---
    ["S01", "Part 3: Specialized", "Legal NLP", "Legal-BERT-base-uncased", 0.44, "nlpaueb/legal-bert-base-uncased", "hf", False, False],
    ["S02", "Part 3: Specialized", "Cybersecurity", "SecBERT", 0.44, "jackaduma/SecBERT", "hf", False, False],
    ["S03", "Part 3: Specialized", "3D Generation", "TripoSR", 1.70, "stabilityai/TripoSR", "hf", False, False],
    ["S04", "Part 3: Specialized", "Indic / Regional", "IndicTrans2-En-Indic-1B", 4.20, "ai4bharat/indictrans2-en-indic-1B", "hf", True, False],
    ["S05", "Part 3: Specialized", "Indic / Regional", "Sarvam-1 (2B Indian Languages)", 4.50, "sarvamai/sarvam-1", "hf", False, False],
    ["S06", "Part 3: Specialized", "3D Generation", "InstantMesh", 5.00, "TencentARC/InstantMesh", "hf", False, False],
    ["S07", "Part 3: Specialized", "Legacy Vision", "Stable Diffusion v1.5 Baseline", 5.50, "stable-diffusion-v1-5/stable-diffusion-v1-5", "hf", False, False],
    ["S08", "Part 3: Specialized", "3D Generation", "TRELLIS-image-large", 6.50, "JeffreyXiang/TRELLIS-image-large", "hf", False, False],
    ["S09", "Part 3: Specialized", "Science (Biology)", "ESM-2 (3B Protein Folding)", 11.50, "facebook/esm2_t36_3B_UR50D", "hf", False, False],
    ["S10", "Part 3: Specialized", "Translation", "NLLB-200-3.3B (200 Languages)", 13.00, "facebook/nllb-200-3.3B", "hf", False, False],
    ["S11", "Part 3: Specialized", "Indic / Regional", "Airavata (7B Hindi Instruction)", 13.50, "ai4bharat/Airavata", "hf", False, False],
    ["S12", "Part 3: Specialized", "Medical LLM", "BioMistral-7B", 14.00, "BioMistral/BioMistral-7B", "hf", False, False],
    ["S13", "Part 3: Specialized", "Legal LLM", "SaulLM-7B-Instruct", 14.00, "Equall/SaulLM-7B-Instruct", "hf", False, False],
    ["S14", "Part 3: Specialized", "Cybersecurity", "Lily-Cybersecurity-7B", 14.00, "segolilylabs/Lily-Cybersecurity-7B-v0.2", "hf", False, False],
    ["S15", "Part 3: Specialized", "Science (Astro)", "AstroLLaMA-7B", 14.00, "universeTBD/astrollama", "hf", False, False],
    ["S16", "Part 3: Specialized", "Legacy LLM", "Qwen1.5-7B-Chat Legacy", 15.00, "Qwen/Qwen1.5-7B-Chat", "hf", False, False],
    ["S17", "Part 3: Specialized", "Cybersecurity", "Foundation-Sec-8B", 16.00, "fdtn-ai/Foundation-Sec-8B", "hf", False, False],
    ["S18", "Part 3: Specialized", "3D Generation", "Hunyuan3D-2", 18.00, "tencent/Hunyuan3D-2", "hf", False, False],
    ["S19", "Part 3: Specialized", "Legacy LLM", "Llama-2-13B-chat-hf Legacy", 26.00, "meta-llama/Llama-2-13b-chat-hf", "hf", True, False],
    ["S20", "Part 3: Specialized", "Science (Weather)", "Aurora Weather Foundation Model", 35.00, "microsoft/aurora", "hf", False, False],
    ["S21", "Part 3: Specialized", "Medical Multimodal", "MedGemma-4B / 27B", 54.00, "google/medgemma-27b-text-it", "hf", True, False],
    ["S22", "Part 3: Specialized", "Medical LLM", "Llama3-OpenBioLLM-70B", 140.00, "aaditya/Llama3-OpenBioLLM-70B", "hf", False, False],
]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    banner = r"""
====================================================================================
  ___   _____ _____ _     ___ _   _ _____      _    ___   __  __  ___  ____  _____ _
 / _ \ |  ___|  ___| |   |_ _| \ | | ____|    / \  |_ _| |  \/  |/ _ \|  _ \| ____| |
| | | || |_  | |_  | |    | ||  \| |  _|     / _ \  | |  | |\/| | | | | | | |  _| | |
| |_| ||  _| |  _| | |___ | || |\  | |___   / ___ \ | |  | |  | | |_| | |_| | |___| |___
 \___/ |_|   |_|   |_____|___|_| \_|_____| /_/   \_\___| |_|  |_|\___/|____/|_____|_____|

                     _    ____   ____ _   _ _____     _______
                    / \  |  _ \ / ___| | | |_ _\ \   / / ____|
                   / _ \ | |_) | |   | |_| || | \ \ / /|  _|
                  / ___ \|  _ <| |___|  _  || |  \ V / | |___
                 /_/   \_\_| \_\____|_| |_|___|  \_/  |_____|

   Cross-Platform Offline Model Manager (Windows | Linux | macOS | Android/Termux)
====================================================================================
"""
    print(banner)


def ensure_dependencies():
    try:
        import huggingface_hub  # noqa: F401
    except ImportError:
        print("[!] 'huggingface_hub' not found. Installing automatically...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", "huggingface_hub"])
        print("[+] 'huggingface_hub' installed successfully.\n")


def format_size(gb_val):
    if gb_val < 1.0:
        return f"{int(round(gb_val * 1024))} MB"
    elif gb_val >= 1000.0:
        return f"{gb_val / 1000.0:.2f} TB"
    return f"{gb_val:.1f} GB"


def display_catalog():
    current_part = None
    completed_count = sum(1 for m in MODELS if m[8])
    print(f"Progress: {completed_count}/{len(MODELS)} models archived locally  |  [✓] = Verified Offline\n")

    for m in MODELS:
        mid, part, cat, name, est_gb, repo_id, src, gated, done = m
        if part != current_part:
            current_part = part
            print("=" * 84)
            print(f"  {part.upper()}")
            print("=" * 84)
            print(f"  {'Status':<8} {'ID':<5} {'Size':<10} {'Category':<19} {'Model Name'}")
            print("-" * 84)
        tick = "[✓]" if done else "[ ]"
        gate_tag = " [Gated]" if gated else ""
        print(f"  {tick:<8} {mid:<5} {format_size(est_gb):<10} {cat:<19} {name}{gate_tag}")
    print("=" * 84)


def parse_selection(raw_input):
    selected_ids = []
    tokens = raw_input.replace(",", " ").split()
    all_ids = [m[0] for m in MODELS]
    id_map = {m[0].upper(): m for m in MODELS}

    for tok in tokens:
        t = tok.strip().upper()
        if t == "ALL":
            return list(MODELS)
        if "-" in t:
            parts = t.split("-", 1)
            if parts[0] in id_map and parts[1] in id_map:
                idx1 = all_ids.index(parts[0])
                idx2 = all_ids.index(parts[1])
                start, end = min(idx1, idx2), max(idx1, idx2)
                for i in range(start, end + 1):
                    if all_ids[i] not in selected_ids:
                        selected_ids.append(all_ids[i])
        elif t in id_map:
            if t not in selected_ids:
                selected_ids.append(t)

    return [id_map[i] for i in selected_ids]


def update_script_tick(model_id):
    """Updates the downloaded boolean flag to True directly inside this script file."""
    script_path = Path(__file__).resolve()
    try:
        content = script_path.read_text(encoding="utf-8")
        lines = content.splitlines()
        updated = False
        for idx, line in enumerate(lines):
            if line.strip().startswith(f'["{model_id}"') and line.rstrip().endswith("False],"):
                lines[idx] = line[:-7] + "True],"
                updated = True
                break
        if updated:
            script_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            for m in MODELS:
                if m[0] == model_id:
                    m[8] = True
            print(f"[✓] Script updated with tick mark for {model_id}!")
    except Exception as e:
        print(f"[!] Warning: Could not rewrite tick mark into script ({e}).")


def preflight_check(selected_models, save_dir):
    """
    Runs BEFORE downloading:
    1. Checks live repository reachability & gated license permissions.
    2. Fetches exact remote byte sizes where available.
    3. Compares total required size against destination drive free space.
    """
    from huggingface_hub import HfApi
    from huggingface_hub.utils import GatedRepoError, RepositoryNotFoundError

    api = HfApi()
    print("\n" + "=" * 84)
    print("  STEP 1: PRE-FLIGHT CHECK (Repo Reachability, Gated Permissions & Disk Space)")
    print("=" * 84)

    ready_models = []
    blocked_models = []
    total_required_gb = 0.0

    for m in selected_models:
        mid, part, cat, name, est_gb, repo_id, src, gated, done = m
        if src == "pip":
            print(f"  [OK] {mid} ({name}) -> Offline Python wheel bundle (~{format_size(est_gb)})")
            ready_models.append((m, est_gb))
            total_required_gb += est_gb
            continue

        try:
            info = api.model_info(repo_id=repo_id, files_metadata=True)
            exact_bytes = sum(s.size for s in (info.siblings or []) if getattr(s, "size", None))
            actual_gb = (exact_bytes / (1024 ** 3)) if exact_bytes > 0 else est_gb
            print(f"  [OK] {mid} ({name}) -> Reachable | Size: {format_size(actual_gb)}")
            ready_models.append((m, actual_gb))
            total_required_gb += actual_gb
        except GatedRepoError:
            print(f"  [BLOCKED - GATED] {mid} ({name}) -> License approval required!")
            print(f"      -> Visit https://huggingface.co/{repo_id} , click 'Agree', and run 'huggingface-cli login'")
            blocked_models.append((m, "Gated repository - accept terms on Hugging Face first"))
        except RepositoryNotFoundError:
            print(f"  [BLOCKED - NOT FOUND] {mid} ({name}) -> Repo '{repo_id}' not accessible.")
            blocked_models.append((m, "Repository not found or private"))
        except Exception as e:
            print(f"  [WARN] {mid} ({name}) -> Metadata check warning ({e}); using est. {format_size(est_gb)}")
            ready_models.append((m, est_gb))
            total_required_gb += est_gb

    os.makedirs(save_dir, exist_ok=True)
    disk_usage = shutil.disk_usage(save_dir)
    free_gb = disk_usage.free / (1024 ** 3)

    print("-" * 84)
    print(f"  Destination Drive : {os.path.abspath(save_dir)}")
    print(f"  Available Free    : {format_size(free_gb)}")
    print(f"  Required Space    : {format_size(total_required_gb)} (for {len(ready_models)} ready model(s))")
    print("-" * 84)

    if total_required_gb > (free_gb * 0.95):
        print(f"  [!] INSUFFICIENT DISK SPACE! Need {format_size(total_required_gb)}, only {format_size(free_gb)} free.")
        print("      Please select fewer/smaller models or choose a different 1 TB drive.")
        return []

    if blocked_models:
        print(f"  [!] {len(blocked_models)} gated/inaccessible model(s) will be skipped until approved.")

    return [item[0] for item in ready_models]


def inspect_safetensors_header(file_path):
    with open(file_path, "rb") as f:
        header_len_bytes = f.read(8)
        if len(header_len_bytes) < 8:
            raise ValueError("Truncated safetensors header")
        header_len = struct.unpack("<Q", header_len_bytes)[0]
        header_json = f.read(header_len).decode("utf-8")
        meta = json.loads(header_json)
        return len(meta)


def inspect_gguf_header(file_path):
    with open(file_path, "rb") as f:
        magic = f.read(4)
        if magic != b"GGUF":
            raise ValueError("Invalid GGUF magic header")
        return True


def verify_folder_offline(folder_path):
    """
    Runs strict offline validation with HF_HUB_OFFLINE=1 & TRANSFORMERS_OFFLINE=1:
    - Checks physical files exist (no broken symlinks, no .incomplete files)
    - Verifies config.json, tokenizer files, and shard index maps
    - Validates .safetensors / .gguf binary headers without loading full weights into RAM
    - Runs AutoConfig / AutoTokenizer with local_files_only=True if transformers is installed
    """
    folder = Path(folder_path)
    if not folder.exists() or not folder.is_dir():
        return False, "Folder does not exist"

    # Enforce strict offline mode
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"

    all_files = [p for p in folder.rglob("*") if p.is_file()]
    if not all_files:
        return False, "Directory is empty"

    # Check for symlinks or incomplete downloads
    for p in folder.rglob("*"):
        if p.is_symlink():
            return False, f"Symlink detected ({p.name}); not self-contained"
        if p.name.endswith(".incomplete") or p.name.endswith(".tmp"):
            return False, f"Incomplete download file found ({p.name})"

    # Check wheel bundles
    wheels = list(folder.glob("*.whl")) + list(folder.glob("*.tar.gz"))
    if wheels and not list(folder.rglob("*.safetensors")) and not list(folder.rglob("*.gguf")):
        return True, f"Offline Python wheel archive verified ({len(wheels)} package files)"

    # Check weight files
    safetensors_files = list(folder.rglob("*.safetensors"))
    gguf_files = list(folder.rglob("*.gguf"))
    bin_files = list(folder.rglob("*.bin")) + list(folder.rglob("*.pt")) + list(folder.rglob("*.pth"))

    if not (safetensors_files or gguf_files or bin_files):
        return False, "No model weight files (.safetensors, .gguf, .bin, .pt) found"

    # Check shard index completeness if sharded
    index_file = folder / "model.safetensors.index.json"
    if index_file.exists():
        idx_data = json.loads(index_file.read_text(encoding="utf-8"))
        expected_shards = set(idx_data.get("weight_map", {}).values())
        missing_shards = [s for s in expected_shards if not (folder / s).exists()]
        if missing_shards:
            return False, f"Missing {len(missing_shards)} weight shard(s): {missing_shards[:3]}"

    # Validate binary headers
    try:
        for sf in safetensors_files:
            inspect_safetensors_header(sf)
        for gf in gguf_files:
            inspect_gguf_header(gf)
    except Exception as e:
        return False, f"Corrupt weight header: {e}"

    # Check config.json & tokenizer presence for LLM/Transformer folders
    has_config = (folder / "config.json").exists() or (folder / "model_index.json").exists()
    has_tokenizer = any(
        (folder / t).exists()
        for t in ["tokenizer.json", "tokenizer.model", "vocab.json", "vocab.txt", "spiece.model", "tokenizer_config.json"]
    )

    # Optional deep load check via transformers if installed
    try:
        from transformers import AutoConfig, AutoTokenizer
        if (folder / "config.json").exists():
            AutoConfig.from_pretrained(str(folder), local_files_only=True, trust_remote_code=True)
        if has_tokenizer:
            tok = AutoTokenizer.from_pretrained(str(folder), local_files_only=True, trust_remote_code=True)
            _ = tok("Offline test verification.", return_tensors=None)
    except ImportError:
        pass
    except Exception as e:
        return False, f"Transformers local_files_only load failed: {e}"

    summary = (
        f"Verified offline ({len(safetensors_files)} safetensors, {len(gguf_files)} gguf, "
        f"{len(bin_files)} bin/pt | config={has_config}, tokenizer={has_tokenizer})"
    )
    return True, summary


def write_offline_readme(target_dir, model_entry):
    mid, part, cat, name, est_gb, repo_id, src, gated, _ = model_entry
    readme_text = f"""OFFLINE AI MODEL ARCHIVE — SELF-CONTAINED BUNDLE
====================================================================
Model ID   : {mid} ({part})
Category   : {cat}
Model Name : {name}
Source Repo: {repo_id}
Status     : 100% Offline Ready (Zero Internet Calls Required)

HOW TO LOAD OFFLINE IN PYTHON (TRANSFORMERS):
--------------------------------------------------------------------
import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from transformers import AutoTokenizer, AutoModelForCausalLM

local_path = r"{os.path.abspath(target_dir)}"
tokenizer = AutoTokenizer.from_pretrained(local_path, local_files_only=True)
model = AutoModelForCausalLM.from_pretrained(local_path, local_files_only=True, device_map="auto")
"""
    Path(target_dir, "OFFLINE_READY.txt").write_text(readme_text, encoding="utf-8")


def download_selected_models():
    display_catalog()
    print("\nEnter Model IDs to download (e.g., M01 M06 S04 or range M01-M10), or 'B' to go back:")
    choice = input("> ").strip()
    if not choice or choice.upper() == "B":
        return

    selected = parse_selection(choice)
    if not selected:
        print("[!] No valid model IDs matched your input.")
        input("Press Enter to continue...")
        return

    default_path = os.path.join(os.getcwd(), "Offline_AI_Archive")
    print(f"\nWhere should the models be saved? (Press Enter for default: {default_path})")
    custom_path = input("> ").strip()
    save_root = custom_path if custom_path else default_path

    ready_list = preflight_check(selected, save_root)
    if not ready_list:
        input("\nPress Enter to return to menu...")
        return

    confirm = input(f"\nProceed to download {len(ready_list)} verified model(s) to '{save_root}'? [Y/n]: ").strip().lower()
    if confirm not in ("", "y", "yes"):
        print("Download cancelled.")
        return

    from huggingface_hub import snapshot_download

    for idx, m in enumerate(ready_list, 1):
        mid, part, cat, name, est_gb, repo_id, src, gated, _ = m
        safe_part = part.split(":")[0].replace(" ", "_")
        safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in name).strip("_")
        target_dir = os.path.join(save_root, safe_part, f"{mid}_{safe_name}")
        os.makedirs(target_dir, exist_ok=True)

        print("\n" + "=" * 84)
        print(f"[{idx}/{len(ready_list)}] Downloading {mid}: {name} ({repo_id})")
        print(f"Destination: {target_dir}")
        print("=" * 84)

        try:
            if src == "pip":
                subprocess.check_call([
                    sys.executable, "-m", "pip", "download",
                    "xgboost", "lightgbm", "torchrec",
                    "-d", target_dir
                ])
            else:
                snapshot_download(
                    repo_id=repo_id,
                    local_dir=target_dir,
                    local_dir_use_symlinks=False,
                    resume_download=True,
                )
                cache_dir = os.path.join(target_dir, ".cache")
                if os.path.exists(cache_dir):
                    shutil.rmtree(cache_dir, ignore_errors=True)

            print(f"[*] Running automatic Offline Dry-Run Verification on {mid}...")
            ok, msg = verify_folder_offline(target_dir)
            if ok:
                print(f"[PASS] {msg}")
                write_offline_readme(target_dir, m)
                update_script_tick(mid)
            else:
                print(f"[FAIL] Verification failed: {msg}")
                print("       Re-run this model ID later to resume any missing files.")

        except KeyboardInterrupt:
            print("\n[!] Download paused by user. Run the same ID again later to resume.")
            break
        except Exception as e:
            print(f"[!] Error downloading {mid}: {e}")

    input("\nBatch complete. Press Enter to return to main menu...")


def run_offline_dry_run_menu():
    print("\n" + "=" * 84)
    print("  OFFLINE DRY-RUN VERIFICATION TEST (HF_HUB_OFFLINE=1 & local_files_only=True)")
    print("=" * 84)
    print("Enter the path to a single downloaded model folder OR an entire 1 TB drive folder:")
    target = input("> ").strip()
    if not target or not os.path.exists(target):
        print("[!] Path not found.")
        input("Press Enter to continue...")
        return

    target_path = Path(target)
    # Check if user pointed to a single model folder or a parent directory containing multiple models
    has_direct_files = any(target_path.glob("*.safetensors")) or any(target_path.glob("*.gguf")) or (target_path / "config.json").exists()
    folders_to_test = [target_path] if has_direct_files else [p for p in target_path.rglob("*") if p.is_dir() and ((p / "config.json").exists() or any(p.glob("*.safetensors")) or any(p.glob("*.gguf")) or any(p.glob("*.whl")))]

    if not folders_to_test:
        print("[!] No model folders found inside that path.")
        input("Press Enter to continue...")
        return

    print(f"\nTesting {len(folders_to_test)} model folder(s) with internet access strictly disabled...\n")
    passed = 0
    for f in folders_to_test:
        ok, msg = verify_folder_offline(f)
        status = "[PASS]" if ok else "[FAIL]"
        if ok:
            passed += 1
        print(f"  {status} {f.name} -> {msg}")

    print(f"\nSummary: {passed}/{len(folders_to_test)} folders verified 100% offline-ready.")
    input("\nPress Enter to return to main menu...")


def main():
    ensure_dependencies()
    while True:
        clear_screen()
        print_banner()
        print("  MAIN MENU:")
        print("    [1] View Catalog & Select Models to Download (with Pre-Flight Space/Repo Check)")
        print("    [2] Run Offline Dry-Run Verification Test (local_files_only=True)")
        print("    [3] Exit")
        print("-" * 84)
        choice = input("Select an option [1-3]: ").strip()

        if choice == "1":
            clear_screen()
            print_banner()
            download_selected_models()
        elif choice == "2":
            run_offline_dry_run_menu()
        elif choice == "3":
            print("Exiting Offline AI Model Archive. Goodbye!")
            break


if __name__ == "__main__":
    main()
