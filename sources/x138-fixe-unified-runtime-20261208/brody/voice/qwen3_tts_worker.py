
"""Dedicated offline Qwen3-TTS speech synthesis worker."""

import os
import sys
import json
import hashlib
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"


def main():

    request = json.loads(sys.stdin.read(100000))

    if set(request) != {
        "text",
        "text_sha256",
        "model_root",
        "reference_wav",
        "output_wav",
    }:
        raise ValueError("VOICE_REQUEST_CONTRACT_INVALID")

    text = request["text"]

    if not isinstance(text, str) or not 1 <= len(text) <= 4000:
        raise ValueError("VOICE_TEXT_INVALID")

    if hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest() != request["text_sha256"]:

        raise ValueError("VOICE_TEXT_HASH_MISMATCH")

    model_root = Path(
        request["model_root"]
    ).resolve(strict=True)

    reference = Path(
        request["reference_wav"]
    ).resolve(strict=True)

    output = Path(
        request["output_wav"]
    ).resolve()

    if output.parent != Path.cwd().resolve():
        raise ValueError("AUDIO_OUTPUT_SCOPE_INVALID")

    if output.exists():
        raise ValueError("AUDIO_OUTPUT_ALREADY_EXISTS")

    if not (model_root / "config.json").is_file():
        raise ValueError("LOCAL_MODEL_REQUIRED")

    if not reference.is_file():
        raise ValueError("REFERENCE_AUDIO_REQUIRED")

    import torch
    import soundfile as sf

    from qwen_tts import Qwen3TTSModel

    # CPU-first for compatibility with the current machines.
    # No automatic CUDA or Flash Attention activation.

    model = Qwen3TTSModel.from_pretrained(
        str(model_root),
        device_map="cpu",
        dtype=torch.float32,
        attn_implementation="eager",
        local_files_only=True,
    )

    waveforms, sample_rate = model.generate_voice_clone(
        text=text,
        language="Auto",
        ref_audio=str(reference),
        x_vector_only_mode=True,
    )

    if len(waveforms) != 1:
        raise ValueError("UNEXPECTED_AUDIO_BATCH")

    sf.write(
        str(output),
        waveforms[0],
        sample_rate,
        format="WAV",
        subtype="PCM_16",
    )

    print("LOCAL_SPEECH_GENERATED")


if __name__ == "__main__":
    main()
