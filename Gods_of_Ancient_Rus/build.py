#!/usr/bin/env python3
"""
Сборка всех представлений сюиты «Боги Древней Руси» из единого исходника
(source/composition/m*_*.py).

  python3 build.py                 # валидация + MusicXML + MIDI
  python3 build.py --pdf           # + PDF партитуры и партий (MuseScore 3)
  python3 build.py --audio         # + WAV/MP3 (FluidSynth, условный GM-тембр)
  python3 build.py --only 1 3      # только указанные части
"""
import argparse
import importlib
import json
import os
import subprocess
import sys
import warnings

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
warnings.filterwarnings("ignore")

from source.export.validate import validate, validate_extra, seconds_map          # noqa: E402
from source.export.midi_export import build_midi                   # noqa: E402

MOVS = [("m1_dazhbog", "01_Dazhbog"), ("m2_stribog", "02_Stribog"), ("m3_mokosh", "03_Mokosh"),
        ("m4_veles", "04_Veles"), ("m5_perun", "05_Perun")]
OUT = os.path.join(ROOT, "output")
TITLE = "Боги Древней Руси"
STYLE_SCORE = os.path.join(ROOT, "source", "export", "score_style.mss")
STYLE_PARTS = os.path.join(ROOT, "source", "export", "parts_style.mss")


def load(only=None):
    mvs = []
    for i, (mod, fname) in enumerate(MOVS, 1):
        if only and i not in only:
            continue
        try:
            m = importlib.import_module(f"source.composition.{mod}")
        except ModuleNotFoundError:
            continue
        mvs.append((fname, m.build()))
    return mvs


def mscore(args):
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", XDG_RUNTIME_DIR="/tmp/runtime-root")
    return subprocess.run(["mscore3"] + args, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=3600)


def render_pdf(xml_path, pdf_path, style):
    """MusicXML -> .mscx (MuseScore) -> правка <Style> -> PDF.
    MuseScore 3 не применяет -S к импортируемому MusicXML, поэтому стиль вписывается в файл."""
    import re
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        mscx = os.path.join(td, "score.mscx")
        r = mscore(["-o", mscx, xml_path])
        if r.returncode != 0 or not os.path.exists(mscx):
            return r
        txt = open(mscx, encoding="utf-8").read()
        sty = open(style, encoding="utf-8").read()
        items = re.findall(r"<(\w+)>([^<]*)</\1>", sty.split("<Style>")[1].split("</Style>")[0])
        m = re.search(r"<Style>(.*?)</Style>", txt, re.S)
        block = m.group(1) if m else ""
        for k, v in items:
            if re.search(f"<{k}>[^<]*</{k}>", block):
                block = re.sub(f"<{k}>[^<]*</{k}>", f"<{k}>{v}</{k}>", block)
            else:
                block += f"\n      <{k}>{v}</{k}>"
        if m:
            txt = txt[:m.start(1)] + block + txt[m.end(1):]
        else:
            txt = txt.replace("<Score>", f"<Score>\n    <Style>{block}\n    </Style>", 1)
        open(mscx, "w", encoding="utf-8").write(txt)
        return mscore(["-o", pdf_path, mscx])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--noxml", action="store_true")
    ap.add_argument("--parts", action="store_true")
    ap.add_argument("--only", type=int, nargs="*")
    a = ap.parse_args()
    for d in ["score", "musicxml", "midi", "audio", "parts"]:
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    mvs = load(a.only)
    report = {"movements": []}
    total = 0.0
    ok = True
    for fname, mv in mvs:
        errs, warns, dur = validate(mv)
        e2, w2 = validate_extra(mv)
        errs += e2
        warns += w2
        total += dur
        report["movements"].append({"file": fname, "title": f"{mv.number}. {mv.title}", "bars": mv.nbars,
                                    "seconds": round(dur, 1), "errors": errs, "warnings": warns})
        print(f"{fname}: {mv.nbars} тактов, {int(dur//60)}:{dur%60:04.1f}; ошибок {len(errs)}, "
              f"предупреждений {len(warns)}")
        for e in errs[:40]:
            print("   ОШИБКА", e)
        for w in warns[:15]:
            print("   предупр.", w)
        ok &= not errs
    print(f"Итого: {int(total//60)}:{total%60:04.1f}")
    report["total_seconds"] = round(total, 1)
    with open(os.path.join(ROOT, "validation", "validation_data.json"), "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    if not ok:
        sys.exit("Валидация не пройдена.")

    # ---- MIDI ----
    for fname, mv in mvs:
        build_midi([(0, mv)], os.path.join(OUT, "midi", f"{fname}.mid"))
    full = []
    base = 0
    for fname, mv in mvs:
        full.append((base, mv))
        base += mv.length
    if not a.only:
        build_midi(full, os.path.join(OUT, "midi", "Gods_of_Ancient_Rus.mid"))
    print("MIDI готов")

    # ---- MusicXML ----
    if not a.noxml:
        from source.export.xml_export import write_score
        for fname, mv in mvs:
            write_score([mv], os.path.join(OUT, "musicxml", f"{fname}.musicxml"),
                        TITLE, f"{mv.number}. {mv.title} — «{mv.subtitle}»")
            print("MusicXML", fname)
        if not a.only:
            write_score([mv for _, mv in mvs], os.path.join(OUT, "musicxml", "Gods_of_Ancient_Rus.musicxml"),
                        TITLE, "Симфоническая сюита в пяти частях")
            print("MusicXML полный цикл")

    # ---- PDF ----
    if a.pdf:
        for fname, mv in mvs:
            src = os.path.join(OUT, "musicxml", f"{fname}.musicxml")
            r = render_pdf(src, os.path.join(OUT, "score", f"{fname}.pdf"), STYLE_SCORE)
            print("PDF", fname, "ok" if r.returncode == 0 else r.stdout.decode()[-400:])
        if not a.only:
            src = os.path.join(OUT, "musicxml", "Gods_of_Ancient_Rus.musicxml")
            r = render_pdf(src, os.path.join(OUT, "score", "Gods_of_Ancient_Rus.pdf"), STYLE_SCORE)
            print("PDF полный цикл", "ok" if r.returncode == 0 else r.stdout.decode()[-400:])

    # ---- Тематические эскизы ----
    if not a.only and not a.noxml:
        from source.export.xml_export import write_score
        from source.export.themes import theme_sets, excerpt, SYNTH_PARTS
        bym = {mv.number: mv for _, mv in mvs}
        tdir = os.path.join(ROOT, "themes")
        os.makedirs(tdir, exist_ok=True)
        for name, exs in theme_sets(bym).items():
            parts = ["mel", "bas"] if any("mel" in e.parts for e in exs) else ["bas"]
            write_score(exs, os.path.join(tdir, f"{name}.musicxml"), TITLE, exs[0].title, parts=parts)
            base, ml = 0, []
            for e in exs:
                ml.append((base, e))
                base += e.length
            build_midi(ml, os.path.join(tdir, f"{name}.mid"), parts=parts)
        syn = excerpt(bym[5], 110, 148, {p: p for p in SYNTH_PARTS}, "Тематический синтез и апофеоз")
        write_score([syn], os.path.join(tdir, "thematic_synthesis.musicxml"), TITLE,
                    "Синтез и апофеоз (V ч., т. 110–148), сокращённая партитура", parts=SYNTH_PARTS)
        build_midi([(0, syn)], os.path.join(tdir, "thematic_synthesis.mid"), parts=SYNTH_PARTS)
        print("Тематические эскизы готовы")

    # ---- Оркестровые партии ----
    if a.parts and not a.only:
        from source.export.xml_export import write_score
        from source.orchestration.instruments import ORDER, INSTR
        pdir = os.path.join(OUT, "parts")
        os.makedirs(os.path.join(pdir, "musicxml"), exist_ok=True)
        groups = []
        for p in ORDER:
            if p == "gkl":
                continue
            groups.append([p, "gkl"] if p == "gkr" else [p])
        for i, g in enumerate(groups, 1):
            name = INSTR[g[0]][0].replace(" (в.)", "")
            safe = f"{i:02d}_{g[0]}"
            xp = os.path.join(pdir, "musicxml", f"{safe}.musicxml")
            write_score([mv for _, mv in mvs], xp, TITLE, f"{TITLE}. {name}", parts=g)
            r = render_pdf(xp, os.path.join(pdir, f"{safe}.pdf"), STYLE_PARTS)
            print("Партия", safe, name, "ok" if r.returncode == 0 else r.stdout.decode()[-300:])

    # ---- Аудио ----
    if a.audio:
        from source.export.audio import render_mix, SR
        import soundfile as sf
        wav = os.path.join(OUT, "audio", "Gods_of_Ancient_Rus.wav" if not a.only else "_partial.wav")
        secs, peak = render_mix(full, wav)
        print(f"WAV {secs:.1f} с")
        x, sr = sf.read(wav, dtype="float32", always_2d=True)
        # нарезка частей по границам tempo map (единая громкостная шкала цикла)
        t = 0.0
        for i, (fname, mv) in enumerate(mvs):
            d = seconds_map(mv)(mv.length)
            a0 = int(t * sr)
            a1 = int((t + d) * sr) if i < len(mvs) - 1 else len(x)
            if i == len(mvs) - 1:
                a1 = len(x)
            else:
                a1 = min(len(x), a1 + int(0.0 * sr))
            seg = x[a0:a1]
            fade = min(len(seg), int(0.03 * sr))
            seg[:fade] *= np.linspace(0, 1, fade)[:, None] if i else 1
            sf.write(os.path.join(OUT, "audio", f"{fname}.wav"), seg, sr, subtype="PCM_24")
            t += d
        if not a.only:
            for f in ["Gods_of_Ancient_Rus"] + [n for n, _ in mvs]:
                subprocess.run(["lame", "--quiet", "-b", "192", os.path.join(OUT, "audio", f"{f}.wav"),
                                os.path.join(OUT, "audio", f"{f}.mp3")], check=True)
        print("Аудио готово")


if __name__ == "__main__":
    import numpy as np  # noqa: F401
    main()
