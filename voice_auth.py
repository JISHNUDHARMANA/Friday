"""
voice_auth.py
Speaker verification: enroll the owner's voice once, then verify that
each incoming command actually came from that same voice before Jarvis
acts on it.

Uses resemblyzer (lightweight speaker-embedding model, CPU-friendly).
Install: pip install resemblyzer soundfile
"""
import io
import os
import numpy as np
import soundfile as sf
from resemblyzer import VoiceEncoder, preprocess_wav

VOICEPRINT_PATH = os.path.join(os.path.dirname(__file__), "owner_voiceprint.npy")

# Cosine similarity threshold. Higher = stricter (more false rejections),
# lower = looser (more chance of accepting an impostor). 0.75 is a
# reasonable starting point - tune based on testing.
SIMILARITY_THRESHOLD = 0.6

_encoder = None


def _get_encoder():
    """Lazy-load the model so importing this module doesn't pay the cost
    unless voice auth is actually used."""
    global _encoder
    if _encoder is None:
        _encoder = VoiceEncoder()
    return _encoder


def _wav_bytes_to_embedding(wav_bytes: bytes) -> np.ndarray:
    wav, sample_rate = sf.read(io.BytesIO(wav_bytes))
    processed = preprocess_wav(wav, source_sr=sample_rate)
    return _get_encoder().embed_utterance(processed)


def is_enrolled() -> bool:
    return os.path.exists(VOICEPRINT_PATH)


def enroll_owner(wav_samples: list[bytes]) -> None:
    """
    wav_samples: a list of raw WAV byte blobs (e.g. from
    AudioData.get_wav_data()), ideally 3-5 samples of the owner speaking
    different phrases, for a more robust average embedding.
    """
    if not wav_samples:
        raise ValueError("Need at least one audio sample to enroll.")

    embeddings = [_wav_bytes_to_embedding(w) for w in wav_samples]
    avg_embedding = np.mean(embeddings, axis=0)
    np.save(VOICEPRINT_PATH, avg_embedding)
    print(f"[Voice Auth] Owner voiceprint saved to {VOICEPRINT_PATH}.")


def verify_owner(wav_bytes: bytes) -> bool:
    """
    Returns True if the given audio's voice matches the enrolled owner
    voiceprint above the similarity threshold. If no voiceprint has been
    enrolled yet, this defaults to True (open) so Jarvis remains usable -
    run enrollment to actually lock it down.
    """
    if not is_enrolled():
        print("[Voice Auth] No owner voiceprint enrolled yet - allowing by default. Run enroll_voice.py to set one up.")
        return True

    try:
        owner_embedding = np.load(VOICEPRINT_PATH)
        candidate_embedding = _wav_bytes_to_embedding(wav_bytes)

        similarity = np.dot(owner_embedding, candidate_embedding) / (
            np.linalg.norm(owner_embedding) * np.linalg.norm(candidate_embedding)
        )
        print(f"[Voice Auth] Similarity score: {similarity:.3f} (threshold {SIMILARITY_THRESHOLD})")
        return similarity >= SIMILARITY_THRESHOLD
    except Exception as e:
        print(f"[Voice Auth Error] {e}. Defaulting to reject for safety.")
        return False