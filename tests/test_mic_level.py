"""Livello dei microfoni: il blu (ingresso microfono, molto sensibile) arriva al massimo a metà."""

from singitnow import mics


class FakeVolume:
    def __init__(self, level: float) -> None:
        self.level = level

    def GetMasterVolumeLevelScalar(self) -> float:
        return self.level

    def SetMasterVolumeLevelScalar(self, level: float, _ctx) -> None:
        self.level = level

    def GetMute(self) -> bool:
        return False


def test_il_microfono_blu_arriva_al_massimo_a_meta(monkeypatch):
    red, blue = FakeVolume(1.0), FakeVolume(0.25)
    monkeypatch.setattr(mics, "_endpoints", lambda: [("r", "Linea in ingresso", red), ("b", "Microfono", blue)])

    # la levetta mostra il blu rispetto al suo massimo: 25% di Windows = metà corsa
    assert [m["volume"] for m in mics._list()] == [1.0, 0.5]

    # levetta al massimo: il rosso va al 100% di Windows, il blu al 50%
    mics._set(0, 1.0, None)
    mics._set(1, 1.0, None)
    assert (red.level, blue.level) == (1.0, 0.5)
    mics._set(1, 0.6, None)
    assert abs(blue.level - 0.3) < 1e-9

    # alzato da Windows oltre il massimo: alla lettura si riporta a metà
    blue.level = 0.9
    assert mics._list()[1]["volume"] == 1.0
    assert blue.level == 0.5
