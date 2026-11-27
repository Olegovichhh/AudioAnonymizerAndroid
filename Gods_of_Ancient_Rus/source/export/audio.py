"""
Демонстрационный аудиорендеринг: каждая партия рендерится FluidSynth
(FluidR3_GM) в отдельный стем, затем стемы сводятся с учётом численности
групп, панорамы и общей реверберации.

ВНИМАНИЕ: General MIDI не содержит домр, балалаек, гуслей и баяна.
Используются приближения (стальная/нейлоновая гитара с тремоло повторами,
банджо, цимбалы, арфа, аккордеон). Запись демонстрирует композицию,
а не тембр русского народного оркестра.
"""
import os
import subprocess
import tempfile
import numpy as np
import soundfile as sf

from source.orchestration.instruments import INSTR, ORDER
from source.export.midi_export import build_midi

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
SR = 48000

# (усиление дБ, панорама -1..1) — рассадка народного оркестра
MIX = {
    "dp1": (1.0, -0.55), "dp2": (0.0, -0.35), "da": (0.5, -0.1), "db": (1.5, 0.05),
    "bp": (-1.0, 0.45), "bs": (-4.0, 0.3), "ba": (-4.0, 0.2), "bb": (0.0, 0.35), "bk": (0.5, 0.4),
    "bn1": (-5.5, 0.15), "bn2": (-6.5, 0.2), "bn3": (-7.0, 0.25), "bnb": (-6.0, 0.3),
    "fl": (-1.5, -0.15), "ob": (-2.5, -0.05), "cl": (-2.5, 0.05), "fg": (-1.5, 0.12),
    "gz": (-2.0, -0.65), "gkr": (-4.0, -0.75), "gkl": (-4.0, -0.75),
    "timp": (-3.5, 0.0), "p2": (-4.0, 0.1), "p3": (-6.0, 0.15), "p4": (-5.0, -0.2), "p5": (-6.0, -0.3),
}


def render_part(mv_list, p, out_wav, tmpdir):
    mid = os.path.join(tmpdir, f"{p}.mid")
    build_midi(mv_list, mid, parts=[p])
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-O", "float",
                    "-o", "synth.reverb.active=0", "-o", "synth.chorus.active=1",
                    "-F", out_wav, SF2, mid], check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)


def reverb_ir(seconds=2.2, sr=SR, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    t = np.arange(n) / sr
    env = np.exp(-6.9 * t / seconds)
    ir = np.stack([rng.standard_normal(n) * env, rng.standard_normal(n) * env], 1)
    ir[: int(0.012 * sr)] *= np.linspace(0, 1, int(0.012 * sr))[:, None]
    return ir / np.sqrt((ir ** 2).sum(0))


def ola_reverb(x, h, block=1 << 19):
    """Свёртка блоками (overlap-add) — без больших промежуточных массивов."""
    n, m = len(x), len(h)
    nfft = 1
    while nfft < block + m - 1:
        nfft <<= 1
    H = [np.fft.rfft(h[:, c], nfft) for c in range(2)]
    y = np.zeros_like(x)
    for a in range(0, n, block):
        seg = x[a:a + block]
        for c in range(2):
            out = np.fft.irfft(np.fft.rfft(seg[:, c], nfft) * H[c], nfft)[: len(seg) + m - 1]
            e = min(n, a + len(out))
            y[a:e, c] += out[: e - a].astype(np.float32)
    return y


def render_mix(mv_list, out_wav, parts=None, workers=4):
    parts = [p for p in (parts or ORDER) if any(mv.parts.get(p) for _, mv in mv_list)]
    with tempfile.TemporaryDirectory() as td:
        from concurrent.futures import ThreadPoolExecutor
        paths = {p: os.path.join(td, f"{p}.wav") for p in parts}
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(lambda p: render_part(mv_list, p, paths[p], td), parts))
        n = max(sf.info(paths[p]).frames for p in parts)
        mix = np.zeros((n, 2), dtype=np.float32)
        for p in parts:
            x, sr = sf.read(paths[p], dtype="float32", always_2d=True)
            mono = x.mean(1)
            del x
            g, pan = MIX.get(p, (0, 0))
            nplay = INSTR[p][7]
            if INSTR[p][8] in ("domras", "balalaikas") and nplay > 1:
                g += 2.0 * np.log2(nplay)          # численность группы
            amp = 10 ** (g / 20) * 1.4
            mix[: len(mono), 0] += mono * (amp * np.cos((pan + 1) * np.pi / 4))
            mix[: len(mono), 1] += mono * (amp * np.sin((pan + 1) * np.pi / 4))
            del mono
    wet = ola_reverb(mix, reverb_ir().astype(np.float32))
    mix *= 0.78
    wet *= 0.32
    mix += wet
    del wet
    peak = float(np.abs(mix).max())
    mix *= np.float32(10 ** (-1.0 / 20) / peak)        # пик −1 dBFS: без клиппинга
    sf.write(out_wav, mix, SR, subtype="PCM_24")
    return len(mix) / SR, peak
