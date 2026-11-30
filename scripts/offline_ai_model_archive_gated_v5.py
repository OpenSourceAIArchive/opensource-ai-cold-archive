#!/usr/bin/env python3
"""
================================================================================
   OFFLINE AI MODEL ARCHIVE — GATED FREE MODELS EDITION (v5)
   Cross-Platform Interactive Downloader & Offline Verifier
   Covers all 25 Gated Free Hugging Face Model Families (Archive + Bonus)
   Supports Windows, Linux, macOS, and Android (Termux)
================================================================================
"""

import os
import sys
import json
import shutil
import struct
import subprocess
from pathlib import Path

# ------------------------------------------------------------------------------
# GATED FREE MODELS CATALOG (Sorted Smallest -> Largest per Section)
# Each entry: [ID, Section, Name, Repo_ID, Size_GB, Size_Label, License, Downloaded]
# ------------------------------------------------------------------------------
MODELS = [
    # PART 1: Gated Free Models from Consolidated AI Archive (13 Families)
    ["G01", "Part1_Archive_Gated", "Pyannote_Segmentation_3.0", "pyannote/segmentation-3.0", 0.05, "~50 MB", "MIT (Gated)", False],
    ["G02", "Part1_Archive_Gated", "SAM_2.1_Hiera_Large", "facebook/sam2.1-hiera-large", 0.9, "~900 MB", "Apache 2.0", False],
    ["G03", "Part1_Archive_Gated", "DINOv2_Giant_Backbone", "facebook/dinov2-giant", 4.5, "~4.5 GB", "Apache 2.0", False],
    ["G04", "Part1_Archive_Gated", "Sarvam-1_2B_Indic", "sarvamai/sarvam-1", 5.0, "~5 GB", "Sarvam Non-Comm", False],
    ["G05", "Part1_Archive_Gated", "IndicTrans2_Indic_En_1B", "ai4bharat/indictrans2-indic-en-1B", 5.5, "~5.5 GB", "MIT (Gated)", False],
    ["G06", "Part1_Archive_Gated", "Stable_Audio_Open_1.0", "stabilityai/stable-audio-open-1.0", 6.0, "~6 GB", "Stability Comm", False],
    ["G07", "Part1_Archive_Gated", "MedGemma_4B_IT", "google/medgemma-4b-it", 8.5, "~8.5 GB", "Health AI Dev", False],
    ["G08", "Part1_Archive_Gated", "ESM3_Open_Small_1.4B", "EvolutionaryScale/esm3-sm-open-v1", 10.0, "~10 GB", "Cambrian Open", False],
    ["G09", "Part1_Archive_Gated", "Llama-2-7b-chat-hf", "meta-llama/Llama-2-7b-chat-hf", 13.5, "~13.5 GB", "Llama 2 Comm", False],
    ["G10", "Part1_Archive_Gated", "Stable_Diffusion_3.5_Large", "stabilityai/stable-diffusion-3.5-large", 18.0, "~18 GB", "Stability Comm", False],
    ["G11", "Part1_Archive_Gated", "FLUX.2-klein-4B", "black-forest-labs/FLUX.2-klein-4B", 24.0, "~24 GB", "FLUX Non-Comm", False],
    ["G12", "Part1_Archive_Gated", "Hunyuan3D-2_Full", "tencent/Hunyuan3D-2", 28.0, "~28 GB", "Tencent Comm", False],
    ["G13", "Part1_Archive_Gated", "MedGemma_27B_Text_IT", "google/medgemma-27b-text-it", 54.0, "~54 GB", "Health AI Dev", False],
    ["G14", "Part1_Archive_Gated", "Gemma-4-31B-it", "google/gemma-4-31b-it", 62.0, "~62 GB", "Gemma Terms", False],
    ["G15", "Part1_Archive_Gated", "HunyuanVideo_Full", "tencent/HunyuanVideo", 65.0, "~65 GB", "Tencent Comm", False],
    ["G16", "Part1_Archive_Gated", "Llama-4-Scout-17B-16E", "meta-llama/Llama-4-Scout-17B-16E-Instruct", 218.0, "~218 GB", "Llama 4 Comm", False],

    # PART 2: Bonus High-Value Gated Free Models on Hugging Face
    ["B01", "Part2_Bonus_Gated", "Pyannote_Speaker_Diarization_3.1", "pyannote/speaker-diarization-3.1", 0.2, "~200 MB", "MIT (Gated)", False],
    ["B02", "Part2_Bonus_Gated", "Gemma-3-4B-it", "google/gemma-3-4b-it", 8.5, "~8.5 GB", "Gemma Terms", False],
    ["B03", "Part2_Bonus_Gated", "Llama-3.2-3B-Instruct", "meta-llama/Llama-3.2-3B-Instruct", 6.5, "~6.5 GB", "Llama 3.2 Comm", False],
    ["B04", "Part2_Bonus_Gated", "Llama-Guard-3-8B", "meta-llama/Llama-Guard-3-8B", 16.0, "~16 GB", "Llama 3 Comm", False],
    ["B05", "Part2_Bonus_Gated", "Llama-3.2-11B-Vision-Instruct", "meta-llama/Llama-3.2-11B-Vision-Instruct", 22.0, "~22 GB", "Llama 3.2 Comm", False],
    ["B06", "Part2_Bonus_Gated", "Mistral-Nemo-Instruct-2407", "mistralai/Mistral-Nemo-Instruct-2407", 24.5, "~24.5 GB", "Apache 2.0", False],
    ["B07", "Part2_Bonus_Gated", "NVIDIA_FourCastNet_Earth2", "nvidia/fourcastnet", 30.0, "~30 GB", "Apache 2.0", False],
    ["B08", "Part2_Bonus_Gated", "Gemma-3-27B-it", "google/gemma-3-27b-it", 54.0, "~54 GB", "Gemma Terms", False],
    ["B09", "Part2_Bonus_Gated", "Llama-3.3-70B-Instruct", "meta-llama/Llama-3.3-70B-Instruct", 141.0, "~141 GB", "Llama 3.3 Comm", False],
]

BANNER = r"""
================================================================================
   ___   __  __ _ _               _    ___   __  __  ___  ___  ___ _     
  / _ \ / _|/ _| (_)_ _  ___     /_\  |_ _| |  \/  |/ _ \|   \| __| |    
 | (_) |  _|  _| | | ' \/ -_)   / _ \  | |  | |\/| | (_) | |) | _|| |__  
  \___/|_| |_| |_|_|_||_\___|  /_/ \_\___| |_|  |_|\___/|___/|___|____| 
                                                                         
      A R C H I V E   —   G A T E D   F R E E   M O D E L S   (v5)       
================================================================================
  * Full Physical Directory Downloads (config.json, tokenizer.json, weights)
  * Pre-Flight Check: Verifies HF Token, License Gate Approval & Disk Space
  * Strict Offline Dry-Run Verifier (HF_HUB_OFFLINE=1 & local_files_only=True)
  * Auto-Updates Script with [✓] Tick Marks Upon Verified Completion
================================================================================
"""


def ensure_dependencies():
    try:
        import huggingface_hub  # noqa: F401
    except ImportError:
        print("[!] Installing required package: huggingface_hub ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", "huggingface_hub"])


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def format_bytes(num_bytes):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(num_bytes) < 1024.0:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} PB"


def get_hf_token():
    from huggingface_hub import get_token
    token = get_token()
    if token:
        return token
    env_tok = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    return env_tok


def setup_hf_login():
    from huggingface_hub import login, whoami
    print("\n--- HUGGING FACE FREE TOKEN LOGIN ---")
    print("Gated models require a free Hugging Face account + Read Token (hf_...).")
    print("1. Go to: https://huggingface.co/settings/tokens")
    print("2. Create a token with 'Read' permission.")
    print("3. Visit the model page on huggingface.co and click 'Agree' to its license.")
    tok = input("\nPaste your Hugging Face token (hf_...) or press Enter to cancel: ").strip()
    if not tok:
        return
    try:
        login(token=tok, add_to_git_credential=False)
        info = whoami(token=tok)
        print(f"[✓] Logged in successfully as: {info.get('name', 'User')}")
    except Exception as e:
        print(f"[X] Login failed: {e}")


def update_script_checkmark(model_id, status=True):
    script_path = Path(__file__).resolve()
    if not script_path.exists():
        return
    try:
        text = script_path.read_text(encoding="utf-8")
        lines = text.splitlines()
        new_lines = []
        updated = False
        for line in lines:
            if f'["{model_id}",' in line and ("False]" in line or "True]" in line):
                if status:
                    line = line.replace("False]", "True]")
                else:
                    line = line.replace("True]", "False]")
                updated = True
            new_lines.append(line)
        if updated:
            script_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    except Exception as e:
        print(f"[!] Warning: Could not update checkmark in script file: {e}")


def parse_selection(raw_input_str):
    chosen_ids = set()
    tokens = raw_input_str.replace(",", " ").upper().split()
    all_ids = [m[0] for m in MODELS]

    if "ALL" in tokens:
        return list(all_ids)
    if "PART1" in tokens or "P1" in tokens:
        chosen_ids.update([m[0] for m in MODELS if m[0].startswith("G")])
    if "PART2" in tokens or "P2" in tokens:
        chosen_ids.update([m[0] for m in MODELS if m[0].startswith("B")])

    for tok in tokens:
        if "-" in tok:
            parts = tok.split("-", 1)
            if parts[0] in all_ids and parts[1] in all_ids:
                idx1 = all_ids.index(parts[0])
                idx2 = all_ids.index(parts[1])
                lo, hi = min(idx1, idx2), max(idx1, idx2)
                for idx in range(lo, hi + 1):
                    chosen_ids.add(all_ids[idx])
        elif tok in all_ids:
            chosen_ids.add(tok)

    return [mid for mid in all_ids if mid in chosen_ids]


def display_catalog():
    clear_screen()
    print(BANNER)
    current_sec = ""
    total_gb = 0.0
    done_count = 0
    for m in MODELS:
        mid, sec, name, repo, size_gb, size_lbl, lic, done = m
        total_gb += size_gb
        if done:
            done_count += 1
        if sec != current_sec:
            current_sec = sec
            title = (
                "PART 1: GATED FREE MODELS FROM YOUR ARCHIVE (16 Entries)"
                if "Part1" in sec
                else "PART 2: BONUS HIGH-VALUE GATED FREE MODELS (9 Entries)"
            )
            print(f"\n--- {title} ---")
            print(f"{'Status':<7} {'ID':<5} {'Model Name':<34} {'Size':<10} {'License':<17} {'Hugging Face Repo'}")
            print("-" * 112)
        mark = "[✓]" if done else "[ ]"
        print(f"{mark:<7} {mid:<5} {name:<34} {size_lbl:<10} {lic:<17} {repo}")

    print("-" * 112)
    print(f"Progress: {done_count}/{len(MODELS)} Models Archived | Combined Est. Size: ~{total_gb:.1f} GB")


def preflight_check(selected_models, target_dir):
    from huggingface_hub import HfApi
    from huggingface_hub.utils import GatedRepoError, RepositoryNotFoundError

    print("\n================================================================================")
    print("  RUNNING PRE-FLIGHT CHECK (Repo Reachability, Gate License & Disk Space)")
    print("================================================================================")

    token = get_hf_token()
    if not token:
        print("[!] WARNING: No Hugging Face token found. Gated models WILL fail without login.")
        ans = input("    Would you like to log in with your free HF token right now? (y/n): ").strip().lower()
        if ans == "y":
            setup_hf_login()
            token = get_hf_token()

    api = HfApi(token=token)
    ready_models = []
    blocked_models = []
    exact_total_bytes = 0

    for m in selected_models:
        mid, sec, name, repo, est_gb, size_lbl, lic, _ = m
        try:
            info = api.model_info(repo_id=repo, files_metadata=True, token=token)
            repo_bytes = sum((s.size or 0) for s in (info.siblings or []))
            if repo_bytes == 0:
                repo_bytes = int(est_gb * (1024 ** 3))
            exact_total_bytes += repo_bytes
            print(f"  [OK]   {mid} | {name:<32} | Access Granted | Exact Size: {format_bytes(repo_bytes)}")
            ready_models.append((m, repo_bytes))
        except GatedRepoError:
            print(f"  [LOCK] {mid} | {name:<32} | GATED! Visit https://huggingface.co/{repo} and click 'Agree'")
            blocked_models.append(m)
        except RepositoryNotFoundError:
            print(f"  [404]  {mid} | {name:<32} | Repo not found or requires gate approval: https://huggingface.co/{repo}")
            blocked_models.append(m)
        except Exception as e:
            err_msg = str(e)
            if "401" in err_msg or "403" in err_msg or "gated" in err_msg.lower():
                print(f"  [LOCK] {mid} | {name:<32} | GATED! Visit https://huggingface.co/{repo} and click 'Agree'")
                blocked_models.append(m)
            else:
                print(f"  [WARN] {mid} | {name:<32} | Metadata check warning ({e}); using est. {size_lbl}")
                est_bytes = int(est_gb * (1024 ** 3))
                exact_total_bytes += est_bytes
                ready_models.append((m, est_bytes))

    os.makedirs(target_dir, exist_ok=True)
    disk = shutil.disk_usage(target_dir)
    free_bytes = disk.free
    print("-" * 80)
    print(f"Target Drive Path  : {target_dir}")
    print(f"Total Batch Size   : {format_bytes(exact_total_bytes)}")
    print(f"Available Free Disk: {format_bytes(free_bytes)}")

    if exact_total_bytes > free_bytes:
        print("[X] INSUFFICIENT DISK SPACE! Free up space or select fewer models for this 1 TB drive.")
        return [], token

    if blocked_models:
        print(f"\n[!] {len(blocked_models)} model(s) are locked behind a license gate on Hugging Face.")
        print("    Open the URLs shown above in your browser, click 'Agree', then re-run.")
        if not ready_models:
            return [], token
        cont = input(f"    Proceed with the {len(ready_models)} unlocked model(s) now? (y/n): ").strip().lower()
        if cont != "y":
            return [], token

    return [item[0] for item in ready_models], token


def inspect_safetensors_header(fpath):
    with open(fpath, "rb") as f:
        header_len_bytes = f.read(8)
        if len(header_len_bytes) < 8:
            return False, "Truncated safetensors header"
        header_len = struct.unpack("<Q", header_len_bytes)[0]
        if header_len > 100_000_000:
            return False, "Corrupted safetensors header length"
        header_raw = f.read(header_len)
        json.loads(header_raw.decode("utf-8"))
    return True, "Valid safetensors header"


def inspect_gguf_header(fpath):
    with open(fpath, "rb") as f:
        magic = f.read(4)
        if magic != b"GGUF":
            return False, "Invalid GGUF magic bytes"
    return True, "Valid GGUF header"


def run_offline_dry_run(model_dir):
    model_path = Path(model_dir)
    if not model_path.exists() or not model_path.is_dir():
        return False, f"Directory does not exist: {model_dir}"

    # Enforce strict offline mode
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"

    all_files = [p for p in model_path.rglob("*") if p.is_file()]
    if not all_files:
        return False, "Folder is completely empty"

    # Check for leftover incomplete downloads or broken symlinks
    for p in model_path.rglob("*"):
        if p.is_symlink():
            return False, f"Symlink found (not portable offline): {p.name}"
        if p.name.endswith(".incomplete") or p.name.endswith(".tmp"):
            return False, f"Incomplete download fragment found: {p.name}"

    weight_exts = (".safetensors", ".gguf", ".bin", ".pt", ".pth", ".ckpt", ".onnx")
    weight_files = [p for p in all_files if p.suffix.lower() in weight_exts]
    json_files = [p for p in all_files if p.suffix.lower() == ".json"]

    if not weight_files:
        return False, "No weight files (.safetensors, .gguf, .bin, .pt) found"

    # Verify index map if sharded safetensors
    index_file = model_path / "model.safetensors.index.json"
    if index_file.exists():
        try:
            idx_data = json.loads(index_file.read_text(encoding="utf-8"))
            weight_map = idx_data.get("weight_map", {})
            expected_shards = set(weight_map.values())
            for shard in expected_shards:
                if not (model_path / shard).exists():
                    return False, f"Missing indexed shard: {shard}"
        except Exception as e:
            return False, f"Corrupted index JSON: {e}"

    # Verify binary headers of weight files without loading multi-GB tensors into RAM
    for wf in weight_files:
        if wf.stat().st_size == 0:
            return False, f"Zero-byte weight file: {wf.name}"
        if wf.suffix.lower() == ".safetensors":
            ok, msg = inspect_safetensors_header(wf)
            if not ok:
                return False, f"{wf.name}: {msg}"
        elif wf.suffix.lower() == ".gguf":
            ok, msg = inspect_gguf_header(wf)
            if not ok:
                return False, f"{wf.name}: {msg}"

    # Optional transformers dry-run if installed
    try:
        from transformers import AutoConfig, AutoTokenizer
        if (model_path / "config.json").exists():
            AutoConfig.from_pretrained(str(model_path), local_files_only=True)
        if (model_path / "tokenizer.json").exists() or (model_path / "tokenizer_config.json").exists():
            tok = AutoTokenizer.from_pretrained(str(model_path), local_files_only=True)
            _ = tok("Offline test check", return_tensors=None)
    except ImportError:
        pass
    except Exception as e:
        return False, f"Transformers local_files_only check failed: {e}"

    total_sz = sum(f.stat().st_size for f in all_files)
    return True, f"PASS ({len(weight_files)} weight files, {len(json_files)} JSON configs, {format_bytes(total_sz)})"


def download_and_verify_batch():
    from huggingface_hub import snapshot_download

    raw_sel = input("\nEnter Model IDs to download (e.g., G01 G04 G07 or G01-G10 or ALL): ").strip()
    if not raw_sel:
        return
    chosen_ids = parse_selection(raw_sel)
    if not chosen_ids:
        print("[!] No valid Model IDs matched your input.")
        input("Press Enter to continue...")
        return

    selected_models = [m for m in MODELS if m[0] in chosen_ids]
    default_dir = os.path.join(os.getcwd(), "Gated_AI_Models_Backup")
    save_root = input(f"Enter destination drive/folder path [{default_dir}]: ").strip() or default_dir

    ready_models, token = preflight_check(selected_models, save_root)
    if not ready_models:
        input("\nPress Enter to return to menu...")
        return

    confirm = input(f"\nStart downloading {len(ready_models)} model(s) to '{save_root}'? (y/n): ").strip().lower()
    if confirm != "y":
        return

    # Ensure online flags are clear during active download
    os.environ.pop("HF_HUB_OFFLINE", None)
    os.environ.pop("TRANSFORMERS_OFFLINE", None)

    for idx, m in enumerate(ready_models, start=1):
        mid, sec, name, repo, est_gb, size_lbl, lic, _ = m
        dest_folder = os.path.join(save_root, sec, f"{mid}_{name}")
        os.makedirs(dest_folder, exist_ok=True)

        print(f"\n[{idx}/{len(ready_models)}] Downloading {mid}: {name} ({repo}) -> {dest_folder}")
        try:
            snapshot_download(
                repo_id=repo,
                local_dir=dest_folder,
                local_dir_use_symlinks=False,
                resume_download=True,
                token=token,
            )

            # Remove internal .cache folder inside local_dir if created by huggingface_hub
            cache_dir = os.path.join(dest_folder, ".cache")
            if os.path.isdir(cache_dir):
                shutil.rmtree(cache_dir, ignore_errors=True)

            print(f"[*] Running strict offline verification on {dest_folder} ...")
            ok, report = run_offline_dry_run(dest_folder)
            if ok:
                manifest = os.path.join(dest_folder, "OFFLINE_READY.txt")
                with open(manifest, "w", encoding="utf-8") as mf:
                    mf.write(f"Model: {name}\nRepo: {repo}\nLicense: {lic}\nVerification: {report}\n")
                    mf.write("Offline Usage: Load with local_files_only=True and HF_HUB_OFFLINE=1\n")
                m[7] = True
                update_script_checkmark(mid, True)
                print(f"[✓] SUCCESS & VERIFIED OFFLINE: {mid} {name} — {report}")
            else:
                print(f"[X] DOWNLOADED BUT FAILED OFFLINE CHECK: {mid} {name} — {report}")
        except Exception as e:
            print(f"[X] ERROR downloading {mid} ({repo}): {e}")

    input("\nBatch finished. Press Enter to return to main menu...")


def interactive_offline_test_menu():
    print("\n--- OFFLINE DRY-RUN VERIFIER (local_files_only=True) ---")
    target = input("Enter path to a downloaded model folder (or parent drive folder to scan all): ").strip()
    if not target or not os.path.exists(target):
        print("[!] Path not found.")
        input("Press Enter to continue...")
        return

    p = Path(target)
    if (p / "OFFLINE_READY.txt").exists() or any(p.glob("*.safetensors")) or any(p.glob("*.gguf")) or (p / "config.json").exists():
        folders = [p]
    else:
        folders = sorted({f.parent for f in p.rglob("*") if f.suffix.lower() in (".safetensors", ".gguf", ".bin", ".pt")})

    if not folders:
        print("[!] No model folders with weight files found under that path.")
        input("Press Enter to continue...")
        return

    print(f"Found {len(folders)} model folder(s) to test in strict offline mode:\n")
    for folder in folders:
        ok, msg = run_offline_dry_run(folder)
        tag = "[PASS ✓]" if ok else "[FAIL X]"
        print(f"  {tag} {folder} -> {msg}")

    input("\nOffline verification complete. Press Enter to continue...")


def main():
    ensure_dependencies()
    while True:
        display_catalog()
        print("\nMENU OPTIONS:")
        print("  [1] Select & Download Gated Free Models (with Pre-Flight & Offline Check)")
        print("  [2] Run Offline Dry-Run Test on Saved Model Folder / Drive")
        print("  [3] Log In / Save Free Hugging Face Access Token (hf_...)")
        print("  [4] Exit")
        choice = input("\nSelect an option (1-4): ").strip()

        if choice == "1":
            download_and_verify_batch()
        elif choice == "2":
            interactive_offline_test_menu()
        elif choice == "3":
            setup_hf_login()
            input("Press Enter to continue...")
        elif choice == "4":
            print("Exiting Offline AI Model Archive. Goodbye!")
            break


if __name__ == "__main__":
    main()
