"""Проверка сформированных файлов и запись validation/technical_report.md."""
import json
import os
import sys
import warnings
from collections import Counter, defaultdict

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

import mido                                                     # noqa: E402
from source.export.validate import seconds_map                  # noqa: E402

OUT = os.path.join(ROOT, "output")
NAMES = ["01_Dazhbog", "02_Stribog", "03_Mokosh", "04_Veles", "05_Perun"]


def check_midi(path):
    mid = mido.MidiFile(path, charset="utf-8")
    res = {"tracks": len(mid.tracks), "length_s": round(mid.length, 1)}
    tempo = sum(1 for m in mid.tracks[0] if m.type == "set_tempo")
    ts = sum(1 for m in mid.tracks[0] if m.type == "time_signature")
    res.update(tempo_events=tempo, timesig_events=ts)
    hanging, notes, progs, chans = 0, 0, defaultdict(set), Counter()
    for tr in mid.tracks[1:]:
        on = Counter()
        for m in tr:
            if m.type == "note_on" and m.velocity > 0:
                on[(m.channel, m.note)] += 1
                notes += 1
                chans[m.channel] += 1
            elif m.type in ("note_off",) or (m.type == "note_on" and m.velocity == 0):
                if on[(m.channel, m.note)] > 0:
                    on[(m.channel, m.note)] -= 1
            elif m.type == "program_change":
                progs[m.channel].add(m.program)
        hanging += sum(v for v in on.values() if v > 0)
    res.update(notes=notes, hanging_notes=hanging, channels=sorted(chans),
               program_conflicts={c: sorted(p) for c, p in progs.items() if len(p) > 1})
    return res


def check_xml(path, mv):
    from music21 import converter
    s = converter.parse(path)
    parts = s.parts
    res = {"parts": len(parts), "measures": len(parts[0].getElementsByClass("Measure"))}
    n_xml = sum(len(list(p.recurse().notes)) for p in parts)
    n_src = 0
    for evs in mv.parts.values():
        for e in evs:
            if not e.is_rest and not e.tie_stop:
                n_src += 1
    from music21 import tempo, meter, dynamics
    res.update(notes_xml=n_xml, notes_src_without_ties=n_src,
               tempo_marks=len(list(parts[0].recurse().getElementsByClass(tempo.MetronomeMark))),
               time_sigs=len(list(parts[0].recurse().getElementsByClass(meter.TimeSignature))),
               dynamics=sum(len(list(p.recurse().getElementsByClass(dynamics.Dynamic))) for p in parts))
    return res


def check_audio(path):
    import numpy as np
    import soundfile as sf
    info = sf.info(path)
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    peak = float(abs(x).max())
    clip = int((abs(x) >= 0.999).sum())
    m = x.mean(1)
    w = int(0.5 * sr)
    rms = [float(np.sqrt((m[i:i + w] ** 2).mean()) + 1e-12) for i in range(0, len(m) - w, w)]
    db = [20 * np.log10(r) for r in rms]
    # «обрывы»: внутри записи окно тише −75 dBFS дольше 2 с
    gaps, run = 0, 0
    for v in db[2:-6]:
        run = run + 1 if v < -75 else 0
        if run == 4:
            gaps += 1
    return {"seconds": round(len(x) / sr, 1), "samplerate": info.samplerate, "subtype": info.subtype,
            "peak_dbfs": round(20 * np.log10(peak), 2), "clipped_samples": clip, "internal_dropouts": gaps,
            "loudest_rms_dbfs": round(max(db), 1), "quietest_active_rms_dbfs": round(min(v for v in db if v > -90), 1)}


def main():
    import importlib
    mods = ["m1_dazhbog", "m2_stribog", "m3_mokosh", "m4_veles", "m5_perun"]
    mvs = [importlib.import_module(f"source.composition.{m}").build() for m in mods]
    vd = json.load(open(os.path.join(ROOT, "validation", "validation_data.json")))
    rep = {"midi": {}, "xml": {}, "audio": {}}
    for n, mv in zip(NAMES, mvs):
        rep["midi"][n] = check_midi(os.path.join(OUT, "midi", f"{n}.mid"))
        rep["midi"][n]["expected_s"] = round(seconds_map(mv)(mv.length), 1)
        rep["xml"][n] = check_xml(os.path.join(OUT, "musicxml", f"{n}.musicxml"), mv)
        rep["xml"][n]["expected_measures"] = mv.nbars
        a = os.path.join(OUT, "audio", f"{n}.wav")
        if os.path.exists(a):
            rep["audio"][n] = check_audio(a)
    rep["midi"]["FULL"] = check_midi(os.path.join(OUT, "midi", "Gods_of_Ancient_Rus.mid"))
    full_a = os.path.join(OUT, "audio", "Gods_of_Ancient_Rus.wav")
    if os.path.exists(full_a):
        rep["audio"]["FULL"] = check_audio(full_a)
    json.dump(rep, open(os.path.join(ROOT, "validation", "outputs_check.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()


def write_report():
    vd = json.load(open(os.path.join(ROOT, "validation", "validation_data.json")))
    oc = json.load(open(os.path.join(ROOT, "validation", "outputs_check.json")))
    L = ["# Технический отчёт", "",
         "Сформирован автоматически (`source/export/verify_outputs.py`) по фактическим файлам.", "",
         "## 1. Валидация нотного исходника", "",
         "Что проверяется:",
         "* длительности и заполнение тактов (проверки `|` при разборе);",
         "* наложения нот в одноголосных партиях;",
         "* диапазоны;",
         "* аккорды у духовых;",
         "* число звуков у домр и балалаек;",
         "* тремоло только у щипковых и ударных;",
         "* дыхание духовых (непрерывная фраза не дольше 14 с);",
         "* скорость смены нот;",
         "* литавры: не больше 4 высот в окне 8 тактов;",
         "* строй гуслей звончатых: на перестройку ступени не меньше 6 с;",
         "* время смены инструментов у ударников.", "",
         "| Часть | Тактов | Длительность | Ошибки | Предупреждения |", "|---|---|---|---|---|"]
    for m in vd["movements"]:
        s = m["seconds"]
        L.append(f"| {m['title']} | {m['bars']} | {int(s//60)}:{s%60:04.1f} | {len(m['errors'])} | {len(m['warnings'])} |")
    t = vd["total_seconds"]
    L += [f"| **Цикл** | {sum(m['bars'] for m in vd['movements'])} | **{int(t//60)}:{t%60:04.1f}** | | |", ""]
    for m in vd["movements"]:
        for w in m["warnings"]:
            L.append(f"* Предупреждение ({m['title']}): {w}")
    L += ["", "## 2. MIDI", "",
          "| Файл | Дорожек | Нот | Зависших нот | Темповых событий | Смен размера | Каналы | Длит. MIDI, с | Ожидаемая, с |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, r in oc["midi"].items():
        L.append(f"| {k} | {r['tracks']} | {r['notes']} | {r['hanging_notes']} | {r['tempo_events']} | "
                 f"{r['timesig_events']} | {', '.join(map(str, r['channels']))} | {r['length_s']} | {r.get('expected_s', '—')} |")
    L += ["",
          "Устройство MIDI-файла:",
          "* Type 1, одна дорожка на нотоносец, 480 тиков на четверть;",
          "* канал 10 — ударные без высоты;",
          "* партии с одинаковой GM-программой делят канал: домры I/II, балалайки сек./альт и бас/кб, баяны;",
          "* у колокольчиков программа переключается внутри партии ударных — это предусмотрено, а не конфликт;",
          "* аудио рендерится по партиям, каждая на своём канале, так что голоса не теряются;",
          "* длительность MIDI на 2 тика-четверти длиннее tempo map: запас на затухание;",
          "* ферматы не удлиняются.", "",
          "## 3. MusicXML (повторный импорт music21)", "",
          "| Часть | Нотоносцев | Тактов (ожид.) | Нот в XML | Нот в исходнике (без связок) | Темпов | Размеров | Динамик |",
          "|---|---|---|---|---|---|---|---|"]
    for k, r in oc["xml"].items():
        L.append(f"| {k} | {r['parts']} | {r['measures']} ({r['expected_measures']}) | {r['notes_xml']} | "
                 f"{r['notes_src_without_ties']} | {r['tempo_marks']} | {r['time_sigs']} | {r['dynamics']} |")
    L += ["",
          "Расхождение «нот в XML» и «нот в исходнике» возникает потому, что ноты, пересекающие тактовую черту, "
          "при экспорте делятся на залигованные части. Обратный случай (в XML нот меньше) означал бы потерю голосов.",
          "",
          "Импорт в нотный редактор проверен так: все MusicXML открыты MuseScore 3.2.3 и экспортированы в PDF "
          "без ошибок — 5 частей, полный цикл и 24 партии.", "",
          "## 4. Аудио", "",
          "| Файл | Длит., с | Частота | Формат | Пик, dBFS | Клиппинг (сэмплов) | Внутр. провалы > 2 с | Макс. RMS 0,5 с, dBFS |",
          "|---|---|---|---|---|---|---|---|"]
    for k, r in oc["audio"].items():
        L.append(f"| {k} | {r['seconds']} | {r['samplerate']} | {r['subtype']} | {r['peak_dbfs']} | {r['clipped_samples']} | "
                 f"{r['internal_dropouts']} | {r['loudest_rms_dbfs']} |")
    L += ["",
          "Как сделано аудио:",
          "* весь цикл рендерится одним проходом, части нарезаны по границам tempo map — единая шкала громкости, "
          "переходы attacca без разрывов;",
          "* нормализация — пик −1 dBFS на весь цикл, без компрессии, динамический диапазон сохранён;",
          "* тембры — условное приближение General MIDI (см. README).", "",
          "«Внутренний провал» — участок тише −75 dBFS дольше 2 с. Такие участки бывают и по замыслу: "
          "pp-окончания, генеральные паузы, затухание в начале III части после g″ флейты. "
          "Их нужно проверить на слух, это не обязательно ошибка."]
    open(os.path.join(ROOT, "validation", "technical_report.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--report":
    write_report()
