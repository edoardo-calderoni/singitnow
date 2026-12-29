"""Testo non trovato online: si ricava dalla voce, ascoltandola tutta."""

import numpy as np

from singitnow import lyrics
from singitnow.lyrics import Word


def test_testo_ricavato_da_tutta_la_voce(tmp_path, monkeypatch):
    db = np.full(int(40 / lyrics._HOP), -80.0)
    db[: int(20 / lyrics._HOP)] = -10.0  # si canta solo nei primi 20 secondi
    first = [Word("scende", 1.0, 1.5), Word("bianca", 1.5, 2.0)]
    second = [Word("nei", 10.0, 10.5), Word("salotti", 10.5, 11.0)]
    invented = [Word("grazie", 30.0, 30.5), Word("a", 30.5, 31.0), Word("tutti", 31.0, 31.5)]
    calls = []

    def fake(vocals, audio, on_progress, language=None, vad=True):
        calls.append((language, vad))
        return ([list(first)] if vad else [list(first), list(second), list(invented)]), "it"

    monkeypatch.setattr(lyrics, "fetch_lrclib", lambda *a: None)
    monkeypatch.setattr(lyrics, "_load_16k", lambda p: np.zeros(16000 * 40, dtype=np.float32))
    monkeypatch.setattr(lyrics, "voice_activity", lambda audio: (db, -40.0))
    monkeypatch.setattr(lyrics, "_cached_transcription", fake)
    for f in ("snap_to_voice", "extend_to_voice", "drop_intro"):
        monkeypatch.setattr(lyrics, f, lambda *a: 0)

    data = lyrics.build(tmp_path / "vocals.m4a", "SandyJo", "La notte più bella", 40, lambda p, t: None)
    assert data["source"] == "whisper"
    assert [w["t"] for l in data["lines"] for w in l["words"]] == ["scende", "bianca", "nei", "salotti"]
    assert calls == [(None, True), ("it", False)]
