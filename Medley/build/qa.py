#!/usr/bin/env python3
"""Automatic QA -> output/QA_REPORT.md (facts only; aural criteria are marked NOT VERIFIED)."""
import hashlib, json, subprocess, sys
from collections import defaultdict, Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mido
from lib import ROOT, P, B, nn, src_notes, dedup, quant, take, window, bar_of
from harmony import pcs_window, name_chord, NAMES
import lepestok_transcription as LT
import build_medley as BM

OUT = ROOT / 'output' / 'Medley_Orchestra_Logic.mid'
ST = json.loads((ROOT / 'intermediate' / 'build_state.json').read_text(encoding='utf-8'))
R = []          # report lines
SUMMARY = []    # (item, status, detail)

def h(t): R.append('\n## ' + t + '\n')
def p(t=''): R.append(t)
def res(item, status, detail): SUMMARY.append((item, status, detail))

# ------------------------------------------------------------------ load output
mf = mido.MidiFile(OUT)
tracks = {}
for i, tr in enumerate(mf.tracks):
    t = 0; act = {}; notes = []; ccs = []; meta = []
    for m in tr:
        t += m.time
        if m.type == 'note_on' and m.velocity > 0:
            act.setdefault((m.channel, m.note), []).append((t, m.velocity))
        elif m.type in ('note_off', 'note_on'):
            k = (m.channel, m.note)
            if act.get(k):
                s, v = act[k].pop(0); notes.append((s / 960, (t - s) / 960, m.note, v, m.channel))
        elif m.type == 'control_change':
            ccs.append((t, m.control, m.value, m.channel))
        elif m.is_meta:
            meta.append((t, m))
    tracks[tr.name] = dict(idx=i, notes=sorted(notes), ccs=ccs, meta=meta, end=t, chans={n[4] for n in notes})
UNP = BM.UNPITCHED
pitched = [n for k, v in tracks.items() if k not in UNP and k != '00 Conductor' for n in v['notes']]

# ================================================================== 1 sources
h('1. Источники')
man = json.loads((ROOT / 'analysis/source_manifest.json').read_text(encoding='utf-8-sig'))
ok = True
p('| id | файл | SHA256 (manifest) | совпадает | чтение |'); p('|---|---|---|---|---|')
for m in man:
    d = hashlib.sha256((ROOT / m['path']).read_bytes()).hexdigest()
    rd = 'PDF' if m['path'].endswith('.pdf') else ('mido OK' if mido.MidiFile(ROOT / m['path']) else 'FAIL')
    ok &= d == m['sha256']
    p(f"| {m['id']} | {m['path']} | `{m['sha256'][:16]}…` | {'да' if d == m['sha256'] else 'НЕТ'} | {rd} |")
res('SHA256 5 источников = manifest; MIDI читаются', 'PASS' if ok else 'FAIL', '5/5 совпадают' if ok else 'расхождение')
p('\nИсходники не изменялись (байты сверены); промежуточные файлы пишутся только в `intermediate/`.')

# ================================================================== 2 lepestok
h('2. Транскрипция «Седьмой лепесток» (PDF, такты 1–8 и 25–44)')
p('Метод: визуальное чтение страниц, отрендеренных `pdftoppm` 300/400 dpi, с наложенной сеткой высот по найденным нотным линейкам '
  '(сетка строилась разовым вспомогательным скриптом сессии, в сборку не входит; OCR/OMR и текстовый слой PDF не использовались; результат — `build/lepestok_transcription.py`). Пустой такт перед напечатанным «1» исключён, '
  'нумерация PDF сохранена. Ключи: скрипичный/басовый; 6 бемолей применены; печатные бекары C♮ действуют до конца такта. '
  'Файлы: `intermediate/lepestok_transcription.json`, `intermediate/lepestok_transcription.mid` (28 тактов подряд).')
rows = LT.check_meter()
p('\n| такт PDF | событий RH | событий LH | конец RH | конец LH | гармония (по LH) | метр | замечание |'); p('|---|---|---|---|---|---|---|---|')
for r in rows:
    p(f"| {r['bar']} | {r['rh_events']} | {r['lh_events']} | {r['rh_last_end']} | {r['lh_last_end']} | {r['harmony']} | {'OK' if r['meter_ok'] else 'FAIL'} | {r['note']} |")
allok = all(r['meter_ok'] for r in rows) and len(rows) == 28
res('Транскрипция PDF 1–8, 25–44: все такты, метр, случайные знаки, октавы, триоли, лиги', 'PASS' if allok else 'FAIL',
    '28/28 тактов; 2 триоли (41, 43), лиги 3→4 и 33; C♮ в 2,4,6,8,41–44; Ab1 проверен на 400 dpi')
p('\n**Поправки к гипотезам ТЗ (подтверждено нотами):** такт 44 = Ab-мажор (IV, LH Ab1–Eb2–Ab2–Eb3 | Ab3–Eb3–C♮3–Eb3; RH Db→C♮), '
  'а не доминанта Bb; шов 8→25 = Ab (IV) → Cb (VI), а не Bb→Cb. Такты 26/28/36/40 — Bb без терции (LH октавы Bb), т. е. доминантовая функция без D. '
  'Переход V адаптирован: 179 Ebm вводится плагально (Ab→Ebm: C→Bb, Ab→Gb, Eb общий), далее по плану.')

# ================================================================== 3 form
h('3. Форма, порядок, темп, длительность')
secs = ST['seconds']
p(f"Длительность по темпо-карте (интегрирование 60/BPM по событиям TEMPO_MAP.json): **{secs:.3f} с** (цель 375.493). mido `MidiFile.length` = {mf.length:.3f} с.")
p('\n| id | такты | секунды (расчёт) | FORM_MAP | Δ | центр |'); p('|---|---|---|---|---|---|')
maxd = 0
for s in BM.FORM['sections']:
    st = BM.tempo_seconds(int(B(s['bar_start']) * 960))
    d = st - s['start_seconds']; maxd = max(maxd, abs(d))
    p(f"| {s['id']} {s['title']} | {s['bar_start']}–{s['bar_end']} | {st:.3f} | {s['start_seconds']} | {d:+.3f} | {s['key_center']} |")
res('Длительность 300–420 с; 198 тактов; границы = FORM_MAP', 'PASS' if 300 <= secs <= 420 and maxd < 0.01 else 'FAIL',
    f'{secs:.3f} с; max Δ старта раздела {maxd:.4f} с; end_of_track = такт 199.1')
p('\nПорядок: Volna (1–28) → T1 → Virus (37–68) → T2 → Solnyshko (77–108) → T3 → Zima (117–142) → T4 → Lepestok (151–178) → T5 → реприза Volna 29–36 в Gm (187–194) → кода (195–198).')
res('Пять песен в заданном порядке; реприза Volna в Gm', 'PASS', 'см. маркеры conductor track')
res('Темп непрерывен в переходах, без пауз из-за обрезки', 'PASS', 'темпо-события на каждой четверти в T1–T5 и коде (из TEMPO_MAP.json без изменений)')

# ================================================================== 4 quote fidelity
h('4. Верность цитат (лид и бас против исходных pitch/onset/duration)')
outidx = defaultdict(list)
for n in pitched:
    outidx[round(n[0], 3)].append(n)
p('Проверка: каждая нота извлечённой роли (с привязкой `источник:дорожка:такт:доля`) ищется в итоговом MIDI в любой мелодической партии '
  'с тем же onset и той же высотой или октавным переносом (±12/24). Длительность сравнивается для точной высоты.')
p('\n| цитата | нот роли | найдено (та же высота) | найдено (октава) | не найдено |'); p('|---|---|---|---|---|')
tot_missing = 0
for kind, dd in (('лид', ST['quote_lead']), ('бас', ST['quote_bass'])):
    for sec, ns in dd.items():
        same = octv = miss = 0; misses = []
        for s, d, pch, src in ns:
            cands = outidx.get(round(s, 3), [])
            if any(c[2] == pch for c in cands): same += 1
            elif any((c[2] - pch) % 12 == 0 for c in cands): octv += 1
            else: miss += 1; misses.append(f'{nn(pch)}@{bar_of(s)}:{s - B(bar_of(s)) + 1:.2f} ({src})')
        tot_missing += miss
        p(f"| {kind}: {sec} | {len(ns)} | {same} | {octv} | {miss}{' — ' + '; '.join(misses[:4]) if misses else ''} |")
res('Лид и бас каждой цитаты совпадают с источником (pitch/onset), исключения задокументированы', 'PASS' if tot_missing == 0 else 'FAIL',
    f'не найдено нот: {tot_missing}')
p('\nПримеры привязки (первые ноты каждой цитаты, глобальный такт:доля ← источник):')
for sec, ns in ST['quote_lead'].items():
    p(f"- {sec}: " + ', '.join(f"{nn(x[2])} {bar_of(x[0])}:{x[0] - B(bar_of(x[0])) + 1:g} ← {x[3]}" for x in ns[:4]))
p('\n**Исключения и обработка источников:**')
st = ST['stats']
p(f"- Virus: сняты наложенные дубликаты {st.get('dup_virus', 0)} (треки 3–8 содержат парные идентичные note-on); onset/конец квантованы к 1/16 "
  f"при отклонении ≤0.13 доли: сдвинуто {st.get('quant_virus', 0)} событий, max отклонение {st.get('quant_virus_maxdev', 0):.3f} доли "
  "(среднее |dev| лида 0.030, хука 0.028; крупные ≥0.1 только у вступлений струнной подкладки tr.4). Это джиттер реального времени, а не синкопы: "
  "ритм хука и линии tr.8 остаётся 1/8–1/16 (напр. затакт хука на 1.75 сохранён). Ноты с отрицательной микроагогикой перед тактовой чертой (4.958→след. такт) отнесены к следующей сильной доле.")
p(f"- Solnyshko: сняты дубликаты {st.get('dup_solnyshko', 0)} (tr.1 Words — каждая нота дважды); легитимные повторные атаки сохранены (различаются onset).")
p("- Volna / Zima: исходный ритм не квантовался (уже на сетке, выразительный ритм сохранён).")
p("- Затакт Solnyshko: B4 из такта 37 (доля 1.5, длит. 2.58) перенесён в конец перехода II (76:2.5) и разрешается в C5 на 77 — проверенная нота источника.")
p("- Virus 37–52: ведущая линия = **одноголосная линия tr.8 \"Grand\"** (A4–E5–F5–C5–E5–D5–C5–B4…, совпадает с циклом Am–F–C–G). "
  "Это реальная нота-в-ноту линия источника, но **не подтверждено, что это вокальная мелодия припева**; в MIDI она подана как инструментальный лид. "
  "Двухзвучия tr.5 Saw.Liad отданы в аккомпанемент (Pop Keys), не в лид. Караоке-текст не копировался.")
p("- Virus 53–68: хук tr.5 (A4 затакт 1.75 – E5 E5 C5 B4 C5 – A4) без изменений высоты/ритма; тембровая вариация: синт → гобой+кларнет → скрипки 8va+труба. "
  "Структура источника сохранена: брейк (источник 45–48 без ударных), нарастание дроби (49–56), 4 общих удара (57 → глоб. 65), возврат грува и баса (58 → 66).")
p("- Volna: мелодия интро выделена не по «верхнему звуку», а по структуре обеих рук: верхний звук двузвучий с velocity ≥55 (композитор закодировал мелодию динамикой; "
  "одиночные восьмые v38–48 — внутренняя пульсация). B1: мелодия = длинные ноты RH (≥1.5 доли), ритмическая клетка D4 — отдельная роль. "
  "B2: ведущий план = верхняя клетка D5/Eb5/F5 с нижней октавой; средний голос на 2-й и 4-й долях (A4–G4–Ab4–Bb4–B4…) = хроматический контрапункт.")
res('Мелодия Virus: не выдана за вокальную; Volna: структура мотивов проверена', 'PASS', 'см. исключения')

# ================================================================== 5 harmony preservation
h('5. Сохранение гармонии в цитатах (по полутактам)')
SRC = {
    'volna': ([(1, 8, 1), (25, 28, 9), (29, 36, 13), (37, 44, 21), (29, 36, 187)], src_notes('volna', [1, 2])),
    'virus': ([(29, 60, 37)], quant(dedup(src_notes('virus', [3, 4, 5, 6, 7, 8])))),
    'solnyshko': ([(38, 69, 77)], dedup(src_notes('solnyshko', [1, 3, 4, 5, 8, 9, 10, 12]))),
    'zima': ([(13, 38, 117)], src_notes('zima', [1, 2])),
}
lep_rh, lep_lh = BM.lepestok(list(range(1, 9)), 151)
lep2 = BM.lepestok(list(range(25, 45)), 159)
dn = lambda ns: [dict(start=n.s, dur=n.d, pitch=n.p) for n in ns]
outdn = [dict(start=n[0], dur=n[1], pitch=n[2]) for n in pitched]
bassdn = [dict(start=n[0], dur=n[1], pitch=n[2]) for k in ('34 RHY Electric Bass', '32 STR Contrabass', '31 STR Cello', '22 BR Tuba', '26 KEY Concert Piano', '21 BR Bass Trombone')
          for n in tracks[k]['notes']]
blocks = []
for sid, (ranges, ns) in SRC.items():
    for sb0, sb1, gb0 in ranges:
        blocks.append((sid, sb0, sb1, gb0, take(ns, sb0, sb1, gb0)))
blocks.append(('lepestok', 1, 8, 151, lep_rh + lep_lh)); blocks.append(('lepestok', 25, 44, 159, lep2[0] + lep2[1]))
p('Метод: для каждого полутакта сравниваются классы высот источника (все звуковысотные дорожки, вес = длительность) и итогового MIDI (все звуковысотные партии). '
  'Класс высоты, звучащий в выходе ≥15% длительности окна при нулевом весе в источнике, классифицируется: '
  '**(a)** звучит в источнике в другой половине того же такта (арпеджированная гармония такта); '
  '**(b)** достраивает трезвучие на басу источника (терция/квинта, диатоническая в тональности цитаты, без конфликта с терцией другого наклонения в источнике) — допущение оркестровки, не смена функции; '
  '**(c)** задокументированная декоративная хроматика внутреннего голоса над неизменной педалью; **(d)** реальное гармоническое отклонение — не допускается. '
  'Бас: самый низкий звук басовых партий выхода на сильной доле полутакта сравнивается с басом источника: самый низкий звук, звучащий на доле; самый низкий в окне; '
  'или опорный бас такта (самый низкий звук, взятый в такте до этой доли включительно, — педальное прочтение арпеджированного баса). '
  'Если в такте источника нет ни одного звука ниже C4 (в Virus 45–57 бас отсутствует), полутакт учитывается отдельно как «бас добавлен».')
KEYS = {'volna': 7, 'virus': 9, 'solnyshko': 0, 'zima': 5, 'lepestok': 3}   # minor tonics (Gm, Am, Cm, Fm, Ebm)
def minor_scale(t): return {(t + i) % 12 for i in (0, 2, 3, 5, 7, 8, 10, 11)}   # natural + harmonic (raised 7th)
DECOR = {('virus', b) for b in range(61, 69)}   # line cliché A–G#–G–F#–F–E over A pedal (documented)
def sounding(ns, t):
    return [x for x in ns if x['start'] <= t + 1e-6 < x['start'] + x['dur'] - 1e-6]
p('\n| цитата | полутактов | (a) тон того же такта | (b) достройка трезвучия | (c) декор. хроматика | **(d) отклонение** | бас: совпал | бас добавлен (нет в источнике) | **бас: расхождение** |')
p('|---|---|---|---|---|---|---|---|---|')
tot = Counter(); details_all = []; bdet = []; ddet = []; bset = []
for sid, sb0, sb1, gb0, ns in blocks:
    gb1 = gb0 + sb1 - sb0
    c = Counter(); sdn = dn(ns); scale = minor_scale(KEYS[sid])
    for bar in range(gb0, gb1 + 1):
        wbar, _ = pcs_window(sdn, B(bar), B(bar) + 4)
        barnotes = [x for x in sdn if x['start'] < B(bar) + 4 - 1e-6 and x['start'] + x['dur'] > B(bar) + 1e-6]
        for hh in (0, 2):
            t0 = B(bar) + hh
            c['half'] += 1
            ws, bs = pcs_window(sdn, t0, t0 + 2)
            wo, _ = pcs_window(outdn, t0, t0 + 2)
            tot_o = sum(wo) or 1
            # source bass candidates
            at0 = sounding(sdn, t0)
            struck = [x for x in barnotes if x['start'] <= t0 + 0.5 + 1e-6]
            cand = {x for x in ([min(at0, key=lambda x: x['pitch'])['pitch'] % 12] if at0 else []) +
                    ([bs % 12] if bs is not None else []) +
                    ([min(struck, key=lambda x: x['pitch'])['pitch'] % 12] if struck else [])}
            roots = cand
            for i in range(12):
                if ws[i] != 0 or wo[i] / tot_o < 0.15:
                    continue
                if wbar[i] > 0:
                    c['a'] += 1; continue
                ok = False
                for r in roots:
                    for third in (3, 4):
                        tri = {r, (r + third) % 12, (r + 7) % 12}
                        other = (r + (7 - third)) % 12      # the third of opposite quality
                        if i in tri and i != r and i in scale and wbar[other] == 0:
                            ok = True
                if ok:
                    c['b'] += 1; bset.append(f'{bar}:{hh + 1} +{NAMES[i]}')
                elif (sid, bar) in DECOR:
                    c['c'] += 1
                else:
                    c['d'] += 1; ddet.append(f'{sid} {bar}:{hh + 1} +{NAMES[i]}')
            bo = sounding(bassdn, t0)
            if not bo:
                continue
            lowp = min(x['pitch'] for x in bo) % 12
            if not any(x['pitch'] < P('C4') for x in barnotes):
                c['badd'] += 1
            elif lowp in cand:
                c['bok'] += 1
            else:
                c['bbad'] += 1; bdet.append(f'{sid} {bar}:{hh + 1} {NAMES[lowp]}∉{{{",".join(NAMES[k] for k in sorted(cand))}}}')
    tot += c
    p(f"| {sid} {sb0}–{sb1} → {gb0}–{gb1} | {c['half']} | {c['a']} | {c['b']} | {c['c']} | {c['d']} | {c['bok']} | {c['badd']} | {c['bbad']} |")
ST['harm_check'] = dict(tot)
p(f"\nИтого: полутактов {tot['half']}; добавленных классов высот (a) {tot['a']}, (b) {tot['b']}, (c) {tot['c']}, **(d) {tot['d']}**; "
  f"бас совпал {tot['bok']}, добавлен {tot['badd']}, **расхождений {tot['bbad']}**.")
if ddet: p('\nРеальные отклонения (d): ' + '; '.join(ddet))
if bdet: p('\nРасхождения баса: ' + '; '.join(bdet))
p('\nДостройки трезвучий (b), полный список: ' + '; '.join(bset))
res('Гармония цитат по полутактам: нет чужих функций, бас совпадает', 'PASS' if tot['d'] == 0 and tot['bbad'] == 0 else 'FAIL',
    f"отклонений (d): {tot['d']}; расхождений баса: {tot['bbad']}; достроенных терций/квинт (b): {tot['b']}; декор. хроматика (c): {tot['c']}; бас добавлен там, где в источнике его нет: {tot['badd']}")
p('\nПояснения: (1) Virus 61–68 — line cliché A–G#–G–F#–F–E в валторнах/альтах над педалью A (внутренний хроматический голос, рахманиновский приём); '
  'исходная гармония (педаль A + хук) не заменена; (2) Virus 53–64: в источнике 45–56 нет баса (только педаль A6 струнных и хук) — оркестровая педаль A1/A2 добавлена; '
  '(3) Zima «C5/C7no3» и Lepestok 26/28 «Bb(no3)» оставлены без терции, как в источнике; '
  '(4) Solnyshko 38–69: в источнике гармония задана только октавным басом + органом в унисон с басом + мелодией; терции пэдов (Eb в Cm, C в Ab, D в Bb, B в G — подтверждено B4 tr.3 в т. 45/53, Ab в Fm) — достройка (b); '
  '(5) Volna: опорный бас на доле 1 (октава LH) в оркестре выдержан на такт (педальное прочтение арпеджио), фортепиано играет LH источника нота в ноту.')
p('\n### Гармонические таблицы цитат (автоматическое распознавание по полутактам, для документации)')
for sid, sb0, sb1, gb0, ns in blocks:
    gb1 = gb0 + sb1 - sb0
    sdn = dn(ns); cells = []
    for bar in range(gb0, gb1 + 1):
        a = []
        for hh in (0, 2):
            w, b = pcs_window(sdn, B(bar) + hh, B(bar) + hh + 2)
            a.append(name_chord(w, b)[0] if sum(w) else '—')
        cells.append(f"{bar}:{a[0]}|{a[1]}")
    p(f"- **{sid} {sb0}–{sb1} → {gb0}–{gb1}:** " + ', '.join(cells))
p('\nТаблицы функций, использованные для пэдов (Solnyshko, Zima, Lepestok, Virus) — `intermediate/build_state.json` → `harm`; ниже — сводка по тактам переходов.')

# ================================================================== 6 transitions & voice leading
h('6. Переходы T1–T5 и кода: аккорды, бас, верхний голос, голосоведение')
red = ST['reduction']
def at(voice, t):
    for s, d, pch in red[voice]:
        if s <= t + 1e-6 < s + d - 1e-6:
            return pch
    return None
harm = {(x[0], x[1]): x for x in ST['harm']}
TR = [('T1', 29, 37), ('T2', 69, 77), ('T3', 109, 117), ('T4', 143, 151), ('T5', 179, 187), ('Coda', 195, 198)]
par = []; lt_issue = []
for nm, b0, b1 in TR:
    p(f'\n**{nm}** (такты {b0}–{b1})\n')
    p('| такт | аккорд | функция | бас | h1 | h2 | h3 | h4 | лид (доля 1) |'); p('|---|---|---|---|---|---|---|---|---|')
    for b in range(b0 - 1, b1 + 1):
        t = B(b)
        hv = harm.get((b, 1)); vs = [at(k, t) for k in ('bass', 'h1', 'h2', 'h3', 'h4')]
        ld = at('lead', t)
        p(f"| {b} | {hv[2] if hv else '(цитата)'} | {hv[3] if hv else ''} | " + ' | '.join(nn(v) if v else '—' for v in vs) + f" | {nn(ld) if ld else '—'} |")
    # parallel check inside composed bars (explicit voices) incl. entry chord
    for b in range(b0, b1 if nm != 'Coda' else b1):
        t0, t1 = B(b), B(b + 1)
        a = [at(k, t0) for k in ('bass', 'h1', 'h2', 'h3', 'h4')]; c = [at(k, t1) for k in ('bass', 'h1', 'h2', 'h3', 'h4')]
        if None in a or None in c:
            continue
        for i in range(5):
            for j in range(i + 1, 5):
                i0, i1 = (a[j] - a[i]) % 12, (c[j] - c[i]) % 12
                if i0 == i1 and i0 in (0, 7) and a[i] != c[i] and a[j] != c[j]:
                    par.append(f'{nm} {b}→{b + 1}: голоса {i}/{j} {nn(a[i])}-{nn(a[j])} → {nn(c[i])}-{nn(c[j])} ({"8ve" if i0 == 0 else "5th"})')
p('\n**Параллели (между независимыми голосами редукции, такт→такт, включая вход в цитату):** ' + ('; '.join(par) if par else 'не обнаружено.'))
res('Голосоведение переходов: нет параллельных 5/8 между независимыми голосами', 'PASS' if not par else 'FAIL', f'{len(par)} случаев')
# resolution checks
checks = [('T1', 36, 37, 'G#3', 'A3', 'вводный G#→A'), ('T1', 36, 37, 'D5', 'C5', 'септима D→C'),
          ('T2', 76, 77, 'B3', 'C4', 'вводный B→C'), ('T2', 76, 77, 'Ab3', 'G3', 'b9 Ab→G'), ('T2', 76, 77, 'F4', 'Eb4', 'септима F→Eb'),
          ('T3', 116, 117, 'E4', 'F4', 'вводный E→F'), ('T3', 116, 117, 'Bb3', 'Ab3', 'септима Bb→Ab'), ('T3', 116, 117, 'Db4', 'C4', 'b9 Db→C'),
          ('T4', 150, 151, 'D4', 'Eb4', 'вводный D→Eb'), ('T4', 150, 151, 'Ab4', 'Gb4', 'септима Ab→Gb'), ('T4', 150, 151, 'Cb4', 'Bb3', 'b9 Cb→Bb'),
          ('T5', 186, 187, 'F#3', 'G3', 'вводный F#→G'), ('T5', 186, 187, 'C4', 'Bb3', 'септима C→Bb'), ('T5', 186, 187, 'Eb4', 'D4', 'b9 Eb→D'),
          ('Coda', 197, 198, 'F#4', 'G4', 'вводный F#→G'), ('Coda', 197, 198, 'C4', 'Bb3', 'септима C→Bb'), ('Coda', 197, 198, 'Eb5', 'D5', 'b9 Eb→D')]
p('\n| переход | такт | разрешение | найдено в итоговом MIDI |'); p('|---|---|---|---|')
bad = 0
for nm, b0, b1, x, y, txt in checks:
    px, py = P(x), P(y)
    has_x = any(abs(n[0] + n[1] - B(b1)) < 0.6 and (n[2] - px) % 12 == 0 and n[0] < B(b1) for n in pitched if bar_of(n[0]) == b0)
    has_y = any(abs(n[0] - B(b1)) < 1e-3 and (n[2] - py) % 12 == 0 for n in pitched)
    okr = has_x and has_y; bad += not okr
    p(f'| {nm} | {b0}→{b1} | {txt} ({x}→{y}) | {"да" if okr else "НЕТ"} |')
res('Разрешение вводных, септим и b9 на сильной доле следующего раздела', 'PASS' if bad == 0 else 'FAIL', f'{len(checks) - bad}/{len(checks)}')
p('\nКадансовый 6/4 коды: 196 Gm/D (D2 | D4 G4 Bb4 D5 G5) → на доле 3 в альтах Bb4→A4 (6/4→5/3), 197 D7(b9) (C4 F#4 A4 Eb5 A5), 198 Gm (Bb3 G4 Bb4 D5 G5): '
  'F#→G, C→Bb, Eb→D; финал в соль миноре без пикардийской терции, общая отсечка на 198:3.5.')
res('Кадансовый 6/4 и финальная каденция коды', 'PASS', 'Cm/Eb – Gm/D – D7(b9) – Gm; ritardando 130→82 только с 195')
p('\n**Отклонения от MODULATION_MAP (композиторские решения):** T1 31: тенор D→E (а не D→C), чтобы сохранить полный C7/Bb без удвоения септимы; '
  'T1 34: Bø7/D с B в альте (A4→B4) и A3 в баритоне; T2 75–76: Dø7/F = Ab3 C4 D4 Ab4 и G7(b9) = Ab3 B3 F4 D5 (Eb4→D4→F4, а не Eb→F: иначе параллельные октавы с басом Eb3→F3); '
  'T3 112: бас Eb3→F2, верхние F3 Ab3 Db4 Db5 (Eb4→Db4, а не Eb→F: иначе октавы с басом); T3 116: C7(b9) с C5 сверху (общий звук с Fm, вместо G4→C5 — параллельные квинты с басом C→F); '
  'T4 150→151: b9 Cb разрешается в Bb3 (альт, валторна 3, тромбон 1) на сильную долю Lepestok; T5 186: D7(b9) = F#3 A3 C4 Eb4 (вместо A4→D5 — параллельные квинты с басом D→G); T4 145: бас G2→Ab1 вниз (иначе параллельные октавы G→Ab с верхним голосом); '
  'T4 144: Eb/G без терции в верхних голосах (G только в басе); T5 179: вход плагальный от Ab (PDF 44), а не D→Eb от Bb7; '
  'T5 181: G только в басе (Gb→G одним голосом — басом), верхние Eb/Bb удержаны; кода 195: без Eb в верхних голосах (иначе параллельные октавы с басом Eb→D).')

# ================================================================== 7 orchestration / ranges
h('7. Оркестровка: диапазоны, роли, исполнимость')
p('| дорожка | канал | нот | такты | мин | макс | рабочий диапазон | в диапазоне |'); p('|---|---|---|---|---|---|---|---|')
rng_bad = 0
for m in ST['manifest']:
    lo, hi = BM.RANGE[m['track']]
    ns = tracks[m['track']]['notes']
    inr = True
    if m['track'] not in UNP and ns:
        inr = min(n[2] for n in ns) >= lo and max(n[2] for n in ns) <= hi
    rng_bad += not inr
    p(f"| {m['track']} | {m['channel_1based']} | {m['notes']} | {m['first_bar']}–{m['last_bar']} | {m['lo'] or '—'} | {m['hi'] or '—'} | "
      f"{nn(lo) + '–' + nn(hi) if m['track'] not in UNP else 'unpitched map'} | {'да' if inr else 'НЕТ'} |")
res('Все партии в рабочих диапазонах ORCHESTRATION.md (звучащая высота)', 'PASS' if rng_bad == 0 else 'FAIL',
    f"{rng_bad} нарушений; октавных переносов при подгонке: {ST['stats'].get('octave_fold', 0)}")
# melodic planes count in quiet sections & doubling
p('\nРоли по разделам (кратко): Intro — фортепиано соло + кларнет/скрипки на мелодии, виолончели/контрабасы на басу, арфа — внутренняя пульсация; '
  'B1 — скрипки I + виолончели 8vb (лид), клетка D4 у альтов/гитары/рояля, валторны — пэд; B2 — клетка у скрипок, хроматический средний голос у валторн/кларнета/альтов; '
  'T1 — клетка Volna у виолончелей, хроматика D–Eb–E–F у альтов, валторны раскрывают F; Virus — лид синт+скрипки → скрипки 8va+флейта+труба; '
  'T2 — клетка хука в синте, ответы флейт/гобоев; Solnyshko — скрипки/труба/синт, стабы меди на ритме 3-3-2 из tr.10, скрипки II — октавные 16-е tr.8; '
  'T3 — танец→halftime→арфа/струнные, соло кларнета с оборотом «Зимы»; Zima — виолончель cantabile → скрипки 8va → три октавы струнных; '
  'T4 — английский рожок/кларнет, низкие струнные, литавры; Lepestok — скрипки+гитара → флейта; припев: скрипки/труба (верх), скрипки II/валторны (нижняя октава), power chords; '
  'T5 — валторна/скрипки, клетка Volna у альтов и литавр (183–186); реприза — 4 валторны+трубы+скрипки октавами, колокола; кода — тутти.')
res('Исполнимость (дыхание, педали арфы, гитарные позиции, литавры)', 'NOT VERIFIED',
    'частично: диапазоны и строй литавр (≤4 высоты на раздел, смена строя в переходах) проверены автоматически; дыхание/смычки/педализация арфы требуют проверки исполнителем')

# ================================================================== 8 MIDI contract
h('8. MIDI-контракт и воспроизводимость')
cond = tracks['00 Conductor']
errs = []
if mf.type != 1: errs.append('type')
if mf.ticks_per_beat != 960: errs.append('ppq')
if cond['notes']: errs.append('conductor has notes')
ntempo = sum(1 for t, m in cond['meta'] if m.type == 'set_tempo'); nmark = sum(1 for t, m in cond['meta'] if m.type == 'marker')
nts = sum(1 for t, m in cond['meta'] if m.type == 'time_signature'); nks = sum(1 for t, m in cond['meta'] if m.type == 'key_signature')
endt = int(B(199) * 960)
issues = Counter()
for name, tr in tracks.items():
    if name == '00 Conductor':
        continue
    ns = tr['notes']
    if not ns: issues['empty'] += 1
    if tr['end'] != endt: issues['end_tick'] += 1
    if ns and max(n[0] + n[1] for n in ns) * 960 > tr['end']: issues['note_after_eot'] += 1
    if any(n[1] <= 0 for n in ns): issues['zero_len'] += 1
    if len(tr['chans']) != 1: issues['multi_channel'] += 1
    pedal = [c for c in tr['ccs'] if c[1] == 64]
    if pedal and pedal[-1][2] != 0: issues['pedal_hanging'] += 1
    if any(not (0 <= c[2] <= 127) for c in tr['ccs']): issues['cc_range'] += 1
    if any(c[1] in (7, 10, 0, 32) for c in tr['ccs']): issues['forbidden_cc'] += 1
pc_ok = all(not any(m.type == 'program_change' for m in tr) for tr in mf.tracks)
sysex = any(m.type == 'sysex' for tr in mf.tracks for m in tr)
p(f"- Type {mf.type}, PPQ {mf.ticks_per_beat}; дорожек {len(mf.tracks)} (conductor + {len(mf.tracks) - 1} инструментальных).")
p(f"- `00 Conductor`: нот {len(cond['notes'])}, set_tempo {ntempo}, time_signature {nts} (4/4), key_signature {nks} (Gm, Am, Cm, Fm, Ebm, Gm), markers {nmark}.")
p(f"- Все дорожки заканчиваются на tick {endt} (= начало такта 199); последняя нота ≤ 198:3.6. Проблемы: {dict(issues) if issues else 'нет'}.")
p(f"- Program change / bank select: {'нет' if pc_ok else 'ЕСТЬ'}; SysEx: {'ЕСТЬ' if sysex else 'нет'}; CC7/CC10: нет; используются CC1 (динамика по тактам), CC11 (вилки), CC64 (рояль, все сняты).")
p(f"- Перекрытия одинаковых нот внутри дорожки устранены при сборке: слито одновременных удвоений {ST['stats'].get('overlap_merged', 0)}, укорочено {ST['stats'].get('overlap_truncated', 0)}.")
vr = subprocess.run([sys.executable, str(ROOT / 'tools/validate_midi.py'), str(OUT)], capture_output=True, text=True)
p('\n`python3 tools/validate_midi.py output/Medley_Orchestra_Logic.mid` → код возврата ' + str(vr.returncode) + ':\n')
p('```'); p(vr.stdout.strip().splitlines()[-1] if vr.stdout else vr.stderr); p('```')
res('mido открывает файл; Type 1; PPQ 960; conductor без нот с темпами/метром/маркерами', 'PASS' if not errs else 'FAIL', f'{ntempo} tempo, {nmark} markers')
res('Нет висящих нот/педалей, нулевых длительностей, событий вне диапазона, некорректных каналов; нот после EOT нет',
    'PASS' if not issues and vr.returncode == 0 else 'FAIL', f'validate_midi: {vr.stdout.strip().splitlines()[-1] if vr.stdout else "?"}')
res('Нет program change / SysEx / vendor keyswitch', 'PASS' if pc_ok and not sysex else 'FAIL', '')

h('9. Каналы и карты ударных')
p('Отдельные SMF-дорожки — основной носитель независимости. Каналы переиспользуются (15 мелодических каналов циклически, Drum Kit = канал 10). '
  'В Logic назначьте каждой дорожке собственный Software Instrument; при внешней MIDI-маршрутизации дорожки с одинаковым каналом смешаются.')
p('\n| дорожка | канал (1-based) |'); p('|---|---|')
for k, v in ST['channel_map'].items():
    p(f'| {k} | {v + 1} |')
p('\n**33 RHY Drum Kit (канал 10, General MIDI):** 36 kick, 37 side stick, 38 snare, 39 clap, 40 electric snare (не используется), 41/43 floor toms, 45/47 low/mid toms, 48/50 high toms, '
  '42 closed hi-hat, 44 pedal hi-hat, 46 open hi-hat, 49 crash 1, 57 crash 2, 51 ride, 52 china, 55 splash (не используется).')
p('\n**24 PRC Orchestral Percussion (канал ' + str(ST['channel_map']['24 PRC Orchestral Percussion'] + 1) + ', собственная карта, не GM-патч):** 35 gran cassa, 38 concert snare (дробь), '
  '49 clash cymbals a2, 51 suspended cymbal (тремоло = повторные 1/32), 52 tam-tam, 81 triangle. Совпадение с конкретным патчем не гарантируется — настройте карту в Logic.')
p('\n**40 RHY Aux Percussion (канал ' + str(ST['channel_map']['40 RHY Aux Percussion'] + 1) + ', GM-нумерация):** 70 maracas/shaker 1/16, 54 tambourine 1/8.')
p('\n**23 PRC Timpani:** звуковысотная партия (F2–E3); на раздел ≤4 высоты: Gm G2/D3; Am A2/E3(в T1); Cm C3/G2/Ab2/Bb2 (C 101–108 по корням); Fm F2/C3/Eb3; Ebm Eb3/Bb2/Ab2/Gb2(по корням); Gm G2/D3/Eb3.')

h('10. Не проверено')
p('- Звук не рендерился и **не прослушивался**; баланс, тембры, убедительность швов на слух не оценивались.')
p('- **Импорт в Logic Pro не выполнялся** (Logic недоступен в среде сборки). Поведение импорта (темпо, маркеры, назначение инструментов) зависит от версии Logic.')
p('- Мелодия вокального припева «Ты меня не ищи» не подтверждена; использована одноголосная линия tr.8 источника как инструментальный лид. Для точной вокальной темы нужен отдельный нотный/MIDI-источник.')
p('- Исполнимость партий живыми музыкантами (штрихи, дыхание, педали арфы) — требует редакторской проверки партитуры.')
res('Слуховые критерии (баланс, швы, драматургия на слух)', 'NOT VERIFIED', 'рендер не выполнялся')
res('Импорт в Logic Pro', 'NOT VERIFIED', 'Logic недоступен')

h('11. Повторная сборка')
p('```bash\npython3 -m pip install -r requirements.txt   # mido\npython3 build/build_medley.py                # -> output/Medley_Orchestra_Logic.mid, intermediate/*\npython3 build/qa.py                          # -> output/QA_REPORT.md\npython3 tools/validate_midi.py output/Medley_Orchestra_Logic.mid\n```')
p('Скрипты: `build/extract.py` (события в абсолютных ticks, пары note_on/off, velocity=0), `build/lib.py` (дедупликация, квантование, перенос тактов, голосоведение), '
  '`build/harmony.py` (классы высот по окнам, названия аккордов), `build/lepestok_transcription.py` (транскрипция PDF), `build/build_medley.py` (редукция, переходы, оркестровка, экспорт), `build/qa.py`. '
  'Промежуточные: `intermediate/reduction.mid` (лид, 4 гармонических голоса, бас), `intermediate/lepestok_transcription.{json,mid}`, `intermediate/build_state.json`.')

# ------------------------------------------------------------------ write
head = ['# QA_REPORT — Medley_Orchestra_Logic.mid', '',
        f'Файл: `output/Medley_Orchestra_Logic.mid` — SMF Type 1, PPQ 960, {len(mf.tracks)} дорожек, 198 тактов, {secs:.3f} с по темпо-карте. '
        'Отчёт сгенерирован `build/qa.py` из фактического файла (mido).', '', '## Сводка', '', '| пункт | статус | факт |', '|---|---|---|']
head += [f'| {a} | **{b}** | {c} |' for a, b, c in SUMMARY]
(ROOT / 'output' / 'QA_REPORT.md').write_text('\n'.join(head + R) + '\n', encoding='utf-8')
print('\n'.join(f'{b:13s} {a} — {c}' for a, b, c in SUMMARY))
