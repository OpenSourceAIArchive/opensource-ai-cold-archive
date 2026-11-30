#!/usr/bin/env python3
"""
Offline Inference Verification Suite for Open-Source AI Cold-Storage Archive
Validates that archived .gguf and .safetensors models load into memory/VRAM
and generate coherent tokens without network access.
"""

import argparse
import os
import sys
import time
from pathlib import Path

# Enforce strict offline mode before importing ML libraries
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"


def detect_hardware():
    """Detects available GPU acceleration (CUDA/ROCm) for sponsor transparency."""
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
            return "cuda", f"{gpu_name} ({vram_gb:.1f} GB VRAM)"
    except ImportError:
        pass
    return "cpu", "CPU Fallback (No CUDA GPU detected)"


def verify_gguf(model_dir: Path, prompt: str, use_gpu: bool) -> bool:
    """Loads a local .gguf file via llama-cpp-python and runs a 16-token sanity check."""
    try:
        from llama_cpp import Llama
    except ImportError:
        print("[ERROR] llama-cpp-python is not installed. Run: pip install llama-cpp-python")
        return False

    gguf_files = sorted(model_dir.glob("*.gguf"))
    if not gguf_files:
        print(f"[SKIP] No .gguf files found in {model_dir}")
        return False

    target_file = gguf_files[0]
    n_gpu_layers = -1 if use_gpu else 0
    print(f"[INFO] Loading GGUF snapshot: {target_file.name} (n_gpu_layers={n_gpu_layers})")

    start_time = time.time()
    llm = Llama(
        model_path=str(target_file),
        n_ctx=512,
        n_gpu_layers=n_gpu_layers,
        verbose=False,
    )
    output = llm(prompt, max_tokens=16, echo=False)
    generated_text = output["choices"][0]["text"].strip()
    elapsed = time.time() - start_time

    if not generated_text:
        print("[FAIL] Model loaded but produced empty output.")
        return False

    print(f"[PASS] Verified in {elapsed:.2f}s | Output sample: {repr(generated_text)}")
    return True


def verify_safetensors(model_dir: Path, prompt: str, device: str) -> bool:
    """Loads a local Hugging Face directory (.safetensors) offline and runs a 16-token sanity check."""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError:
        print("[ERROR] transformers/torch not installed. Run: pip install transformers torch safetensors")
        return False

    print(f"[INFO] Loading SafeTensors snapshot from: {model_dir} (device={device})")
    start_time = time.time()

    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        str(model_dir),
        local_files_only=True,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        device_map="auto" if device == "cuda" else None,
        low_cpu_mem_usage=True,
    )

    inputs = tokenizer(prompt, return_tensors="pt")
    if device == "cuda":
        inputs = {k: v.to("cuda") for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model.generate(**inputs, max_new_tokens=16, do_sample=False)

    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
    elapsed = time.time() - start_time

    if len(generated_text) <= len(prompt):
        print("[FAIL] Model loaded but did not generate new tokens.")
        return False

    print(f"[PASS] Verified in {elapsed:.2f}s | Output sample: {repr(generated_text)}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Offline GPU/CPU inference verifier for archived AI model snapshots."
    )
    parser.add_argument(
        "model_path",
        type=str,
        help="Path to the archived model directory containing .gguf or .safetensors files",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="The capital of France is",
        help="Sanity-check prompt for token generation",
    )
    args = parser.parse_args()

    model_dir = Path(args.model_path).resolve()
    if not model_dir.exists() or not model_dir.is_dir():
        print(f"[ERROR] Invalid model directory: {model_dir}")
        sys.exit(1)

    device, hw_desc = detect_hardware()
    print("=" * 60)
    print(f"Open-Source AI Cold-Storage Archive | Inference Verifier")
    print(f"Compute Backend : {hw_desc}")
    print(f"Target Snapshot : {model_dir.name}")
    print("=" * 60)

    try:
        if any(model_dir.glob("*.gguf")):
            success = verify_gguf(model_dir, args.prompt, use_gpu=(device == "cuda"))
        elif any(model_dir.glob("*.safetensors")):
            success = verify_safetensors(model_dir, args.prompt, device=device)
        else:
            print("[ERROR] No .gguf or .safetensors weights found in target directory.")
            sys.exit(1)
    except Exception as exc:
        print(f"[FAIL] Runtime verification crashed: {exc}")
        sys.exit(1)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

