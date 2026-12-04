"""Фаза 3: экспорт out/particella.mid (5 треков + conductor) и out/PARTICELLA_NOTES.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from form import build_score, TARGET, TITLES, MODULES
from smf import conductor, instrument_track, save
from model import PPQ

OUT = os.path.join(HERE, '..', 'out')
PARTS = [('Melody', 73, 0), ('Counter', 71, 1), ('Harmony', 48, 2), ('Bass', 43, 3), ('Piano Solo', 0, 4)]


def fmt(sec):
    m, s = divmod(int(round(sec)), 60)
    return f'{m}:{s:02d}'


def main():
    sc = build_score()
    os.makedirs(OUT, exist_ok=True)
    tracks = [conductor(sc, 'Sogno della luna lilla - Particella')]
    for name, prog, ch in PARTS:
        tracks.append(instrument_track(name, prog, ch, sc.parts.get(name, []), sc.ccs.get(name, []),
                                       volume={'Piano Solo': 110, 'Bass': 105}.get(name, 100)))
    save(os.path.join(OUT, 'particella.mid'), tracks)
    total = sc.seconds(sc.end_tick)
    print('particella.mid written; total', fmt(total))
    for s in sc.sections:
        a, b = sc.seconds(s.start_tick), sc.seconds(s.end_tick)
        print(f'{s.key:4} bars {s.first_bar:3}-{s.first_bar + s.bars - 1:3} start {fmt(a)} dur {b - a:5.1f}s target {TARGET[s.key]}')
    return sc



LISTEN = {
    'I': [(1, 'M2-остинато (Counter), педаль E в басу; т. 2–3 — валторна D♯→E (M1, Melody)'),
          (5, 'вступает фортепиано: рапсодический речитатив; реплики флейты и кларнета'),
          (9, 'фортепиано: хук припева в e-moll (те же звуки — «тёмный свет»), валторна E♭→E; т. 10 — A7/C♯ вместо C♯ø7'),
          (13, 'B♭13♯11 — первый намёк на «полёт» (арпеджио фортепиано), лидийская краска E♮; т. 15–16 accel. к ♩=92')],
    'II': [(1, 'связка: эхо M2 у фортепиано'),
           (3, 'куплет: мелодия у фортепиано (Piano), регармонизация; струнный подголосок F♯–E–D–C… (Counter)'),
           (11, 'предприпев, проход 1: «порыв» M4 (Melody = I скр. + альт-сакс); фортепиано — аккорды четвертями'),
           (15, 'предприпев, проход 2: та же мелодия, у фортепиано — арпеджио шестнадцатыми'),
           (19, 'припев целиком (Melody = валторны + виолончели), M5 «нить» сверху (Counter); F7♯11 — тритоновая замена'),
           (27, 'связка: эхо хука у фортепиано, rit.; на 4-й доле т. 28 — G → B♭maj7')],
    'III': [(1, 'блок B♭: тема вальса у фортепиано (голова = M4 в 3/4), «ум-па-па» (Bass/Harmony), группетто M2 (Counter)'),
            (17, 'блок D (+4): тема у I скрипок (Melody), у фортепиано пассажи'),
            (33, 'блок F♯ (+8): tutti, фортепиано удваивает тему октавами, accel. до ♩.=66'),
            (49, 'связка: разрежение на F♯maj9 → G♭maj7, decresc., тремоло струнных pp')],
    'CAD': [(1, 'волны G♭maj7♯11'), (3, 'предвестие темы «Луна» с лидийским G♮'),
            (5, 'M1 в басу: D → E♭; правая рука — увеличенное трезвучие'), (7, 'каскады'),
            (9, 'A♭7sus4 → A♭7♭9, ферматы через темп (до ♩=40)')],
    'IV': [(1, 'вступление: «флажолеты» (Harmony высоко), мерцание челесты (Counter), педаль D♭'),
           (5, 'тема «Луна», a: флейта + кларнет (Melody); лидийский G♮ в т. 7'),
           (9, 'a\': виолончели (октавой ниже); Amaj7♯11 в т. 11 (D♯/G♯ = M1); D♯5 → E♭ — энгармонический шарнир'),
           (13, 'b: валторна соло — контур хука M3 в D♭'),
           (17, 'a\'\': вершина B♭5, минорная субдоминанта G♭m6; фортепиано — мягкие триоли'),
           (21, '2-е проведение: I+II скрипки в октаву (вершина B♭6), фортепиано — филигрань 32-ми, гобой — подголосок'),
           (29, 'переход: стретта хука (фагот → кларнет → труба), crescendo → A♭')],
    'V': [(1, 'нагнетание на педали E♭: M4 в секвенции (Melody = валторны), канон тромбонов (Counter), октавы фортепиано'),
          (9, 'ПРИПЕВ в A♭ целиком, ff: октавы струнных + трубы; M5 у валторн; аккорды фортепиано «à la Рахманинов»'),
          (17, 'сдвиг: унисон E♭ = D♯ → E7sus4 E7♭9 (M1), fff'),
          (18, 'ПРИПЕВ в A, Largamente; rit. в т. 24'),
          (26, 'ОБРЫВ: B7♭9/D♯ sffz, снятие на 2-ю долю'), (27, 'генеральная пауза (фермата)')],
    'VI': [(1, 'фортепиано pp: M2 «колыбель» над Em9'),
           (5, 'соло скрипки (Melody): M5 G–F♯–E♭–E в высоком регистре'),
           (9, 'B♭13♯11 — воспоминание о полёте'),
           (11, 'скрипка начинает хук и обрывает на F♯ (т. 12)'),
           (13, 'фортепиано: последний M1 D♯→E; финал Em(add9), F♯6 сверху (флажолет), челеста — B')],
}


def write_notes(sc):
    total = sc.seconds(sc.end_tick)
    L = ['# PARTICELLA_NOTES — «Сон о сиреневой луне»', '',
         'Файл: `out/particella.mid` — SMF 1, PPQ 480, conductor (темп-карта с агогикой, размеры, тональности, маркеры) + 5 треков.', '',
         '| Трек | Канал | GM | Содержание |', '|---|---|---|---|',
         '| Melody | 1 | 73 Flute | главная **оркестровая** мелодия (когда тему ведёт фортепиано, трек молчит) |',
         '| Counter | 2 | 71 Clarinet | подголоски, контрапункт, остинато M2, «нить» M5 |',
         '| Harmony | 3 | 48 Strings | гармония 4 голоса (в V — 5), голосоведение по схемам PLAN §4, без баса |',
         '| Bass | 4 | 43 Contrabass | бас (корни/обращения, педали) |',
         '| Piano Solo | 5 | 0 Piano | партия солиста полностью, с педалью CC64 |', '',
         f'Общая длительность по темп-карте: **{fmt(total)}** (цель ≈ 8:20, норма 7:30–9:00).', '',
         '## Разделы', '', '| № | Раздел | Такты (глоб.) | Начало | Длит. | План |', '|---|---|---|---|---|---|']
    for s in sc.sections:
        a, b = sc.seconds(s.start_tick), sc.seconds(s.end_tick)
        L.append(f'| {s.key} | {TITLES[s.key]} | {s.first_bar}–{s.first_bar + s.bars - 1} | {fmt(a)} | {fmt(b - a)} | {fmt(TARGET[s.key])} |')
    L += ['', '## Что слушать', '']
    for s in sc.sections:
        L.append(f'### {s.key}. {TITLES[s.key]} — {s.num}/{s.den}, начало {fmt(sc.seconds(s.start_tick))}')
        for bar, txt in LISTEN[s.key]:
            L.append(f'- **{fmt(sc.seconds(s.t(bar)))}** (т. {bar}, глоб. {s.first_bar + bar - 1}) — {txt}')
        L.append('')
    L += ['## Вопросы CHECKPOINT 1', '',
          '1. **Темы вальса (III) и «Луны» (IV)** — принять / переделать?',
          '2. **Регармонизация куплета и припева (II, V)** — принять / упростить / усложнить?',
          '3. **Пропорции разделов** — оставить (сейчас 8:29; V и VI чуть длиннее плана, в допуске) или сжать?', '']
    open(os.path.join(OUT, 'PARTICELLA_NOTES.md'), 'w').write('\n'.join(L))


if __name__ == '__main__':
    write_notes(main())
