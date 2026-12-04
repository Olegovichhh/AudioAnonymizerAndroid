"""Форма фантазии и сборка партитуры из модулей разделов."""
from model import Section, Score
from sections import s01_notturno, s02_ricordo, s03_volo, s04_cadenza, s05_luna, s06_apoteosi, s07_epilogo

MODULES = [s01_notturno, s02_ricordo, s03_volo, s04_cadenza, s05_luna, s06_apoteosi, s07_epilogo]


def sections():
    return [
        Section('I', 'I Notturno', 16, 4, 4, 'Em'),
        Section('II', 'II Ricordo', 28, 4, 4, 'G'),
        Section('III', 'III Volo (Valse)', 56, 3, 4, 'Bb'),
        Section('CAD', 'Cadenza', 10, 4, 4, 'Gb'),
        Section('IV', 'IV Luna lilla', 32, 4, 4, 'Db'),
        Section('V', 'V Apoteosi', 27, 4, 4, 'Ab'),
        Section('VI', 'VI Epilogo', 14, 4, 4, 'G'),
    ]

# плановые длительности (с) из раздела 3 PLAN.md
TARGET = {'I': 66, 'II': 73, 'III': 60, 'CAD': 40, 'IV': 122, 'V': 78, 'VI': 62}
TITLES = {'I': 'Ноктюрн «Ночь у окна»', 'II': '«Воспоминание»', 'III': '«Полёт» — вальс', 'CAD': 'Каденция фортепиано',
          'IV': '«Сиреневая луна»', 'V': 'Апофеоз и обрыв', 'VI': 'Эпилог «Тоненькая нить»'}


def build_score():
    sc = Score(sections())
    for s in sc.sections:
        sc.markers.append((s.start_tick, s.marker))
        sc.keysigs.append((s.start_tick, s.keysig))
    # смены ключевых знаков внутри разделов
    III = sc.sec('III')
    sc.keysigs += [(III.t(17), 'D'), (III.t(33), 'F#')]
    V = sc.sec('V')
    sc.keysigs += [(V.t(18), 'A')]
    VI = sc.sec('VI')
    sc.keysigs += [(VI.t(11), 'Em')]
    for m in MODULES:
        m.build(sc)
    sc.tempo.sort()
    sc.chords.sort()
    return sc
