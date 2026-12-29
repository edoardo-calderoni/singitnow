"""Uscita della voce: le casse vere del PC, mai le uscite virtuali (Steam) o la TV."""

from types import SimpleNamespace

from pycaw.pycaw import AudioUtilities

from singitnow import mics


def test_la_voce_non_va_sulle_uscite_virtuali_di_steam(monkeypatch):
    names = [
        "4 - SAMSUNG (AMD High Definition Audio Device)",
        "Altoparlanti (Steam Streaming Speakers)",
        "Altoparlanti (2- Steam Streaming Speakers)",
        "Casse (Realtek(R) Audio)",
    ]
    monkeypatch.setattr(AudioUtilities, "GetAllDevices", lambda **_: [SimpleNamespace(FriendlyName=n) for n in names])
    assert mics._speakers() == "Casse (Realtek(R) Audio)"


def test_all_apertura_solo_le_casse_vere_vanno_al_massimo(monkeypatch):
    class Volume:
        level = 0.19

        def SetMasterVolumeLevelScalar(self, level, _ctx):
            self.level = level

    names = ["4 - SAMSUNG (AMD High Definition Audio Device)", "Altoparlanti (Steam Streaming Speakers)", "Casse (Realtek(R) Audio)"]
    devices = [SimpleNamespace(FriendlyName=n, EndpointVolume=Volume()) for n in names]
    monkeypatch.setattr(AudioUtilities, "GetAllDevices", lambda **_: devices)
    assert mics._speakers_full_volume() == "Casse (Realtek(R) Audio)"
    assert [d.EndpointVolume.level for d in devices] == [0.19, 0.19, 1.0]
