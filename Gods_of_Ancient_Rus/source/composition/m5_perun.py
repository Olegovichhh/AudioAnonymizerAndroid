"""
V. ПЕРУН — «Гром и торжество».  Allegro con fuoco — Maestoso grandioso.  d-moll → D-dur

Сонатно-вариационная форма с синтетической кодой.
  Вступление       т. 1–14    удар грома; зерно D–E–G–A–D поднимается из басов к домрам;
                               остинато 3+3+2 (ритм Стрибога, «перенятый» громовержцем)
  Главная партия   т. 15–34   тема Перуна (10 тактов: три восхождения зерна d'→d'', f'→f'', d''→a'');
                               2-е проведение — в теноре, над ним вихри шестнадцатых
  Связующая        т. 35–42   секвенция головы темы, затухание к F
  Побочная партия  т. 43–58   преображённая тема Дажьбога в F-dur (Più largo) с новым продолжением
                               (кварта c''–f'' из темы Перуна); ответ гобоя и флейты
  Разработка       т. 59–90   1) голова Перуна в ритме Стрибога (7/8), канон по группам;
                               2) бас Велеса на D-фригийском против стретты головы Перуна;
                               3) голова Мокоши у гобоя, прерываемая громом;
                               4) органный пункт A, стретта зерна, нарастание
  Реприза          т. 91–109  тема Перуна tutti; последнее восхождение уже с fis — путь к D-dur;
                               побочная (тема Дажьбога) в D-dur с зерном Перуна в середине
  Синтез           т. 110–125 бас Велеса, преображённый в мажорную пентатонику D–E–G–A–H, как граунд;
                               последовательно вступают головы Мокоши, Стрибога, Дажьбога, Перуна —
                               четыре ритмических облика одного прамотива D–E–G–A
  Апофеоз          т. 126–148 тема Перуна в D-dur + полная тема Дажьбога как контрапункт у альтов;
                               гимн Дажьбога вверху над зерном Перуна; плагальный ♭VII–IV–I
                               с интонацией Мокоши (d–g–a–c–d) и последним «громом» зерна в басах
"""
from source.composition.notation import Movement

PT_M = ["4/4", "4/4", "4/4", "3/4", "4/4", "4/4", "7/8", "4/4", "4/4", "3/4"]

PERUN = ("d'4.->\\f e'8 g'4-> a'4-> | d''2.-> c''8( a') | bes'4( a'8 g' f'4 e'8 f') | d'2.-> | "
         "f'4.-> g'8 a'4-> c''4-> | f''2.-> e''8( d'') | c''8( bes' a' g' a'4.->) | "
         "d''4.-> e''8 f''4-> g''4-> | a''2.-> g''8( e'') | d''2.-> |")
PERUN_R = PERUN.replace("d''4.-> e''8 f''4-> g''4->", "d''4.-> e''8 fis''4-> g''4->")
PERUN_MAJ = ("d'4.->\\ff e'8 g'4-> a'4-> | d''2.-> cis''8( a') | b'4( a'8 g' fis'4 e'8 fis') | d'2-> r4 | "
             "fis'4.-> g'8 a'4-> d''4-> | fis''2.-> e''8( d'') | cis''8( b' a' g' a'4.->) | "
             "d''4.-> e''8 fis''4-> g''4-> | a''2.-> g''8( e'') | d''2.-> |")
SEC = ("f'2(\\mp g'4 bes'4 | c''2. d''8 c'' | bes'4 g'4 c''4 ees''4 | d''2 c''4 a'4) | bes'2( a'4 g'4 | "
       "f'4 g'8 a' c''4 f''4) | e''2.( d''8 c'' | d''4 c'' bes' g' | f'1) |")
SEC_D = ("d'2(\\mf g'4 g'4 | a'2. b'8 a' | g'4 e'4 a'4 c''4 | b'2 a'4 fis'4) | g'2( fis'4 e'4 | "
         "d'4 e'8 fis' a'4 d''4) | cis''2.( b'8 a' | b'4 a' g' e' | d'1) |").replace("g'4 g'4 |", "e'4 g'4 |")
DAZH = ("d''2\\ff e''4( g'') | a''2.( b''8 a'') | g''4( e'' a'' c''') | b''2( a''2) | d'''2( c'''4 a'') | "
        "b''4( g''8 a'' b''4 d''') | e'''2.( d'''8 b'') | a''4( g'' fis'' e'') | d''1 |")

ACC = {"4/4": [1, 0, 0, 1, 0, 0, 1, 0], "3/4": [1, 0, 0, 1, 0, 0], "7/8": [1, 0, 1, 0, 1, 0, 0],
       "2/4": [1, 0, 1, 0]}


def pulse(meters, roots, dyn=None):
    """Остинато восьмыми с акцентами 3+3+2 (4/4), 3+3 (3/4), 2+2+3 (7/8).
    roots: на каждый такт — строка высоты или список высот по восьмым-группам
    (например ['bes,']*4 + ['a,']*4)."""
    out = []
    for i, (m, r) in enumerate(zip(meters, roots)):
        acc = ACC[m]
        notes = r if isinstance(r, list) else [r] * len(acc)
        toks = []
        for k, (n, a) in enumerate(zip(notes, acc)):
            t = f"{n}8" + ("->" if a else "")
            if i == 0 and k == 0 and dyn:
                t += f"\\{dyn}"
            toks.append(t)
        out.append(" ".join(toks))
    return " | ".join(out) + " |"


def halves(a, b):
    return [a] * 4 + [b] * 4


def build():
    mv = Movement(5, "Перун", "Гром и торжество", key_fifths=-1, mode="minor")
    P = mv.put
    intro_m = ["4/4", "4/4", "7/8", "4/4", "4/4", "7/8", "3/4", "4/4", "4/4", "4/4", "7/8", "7/8", "4/4", "4/4"]
    for ts in intro_m:                     # 1–14
        mv.meter(ts)
    for ts in PT_M + PT_M:                 # 15–34
        mv.meter(ts)
    for ts in ["4/4"] * 6 + ["7/8", "3/4"]:  # 35–42
        mv.meter(ts)
    mv.meter("4/4", 9)                     # 43–51
    mv.meter("4/4", 4); mv.meter("7/8", 3)  # 52–58
    mv.meter("7/8", 8)                     # 59–66
    mv.meter("4/4", 8)                     # 67–74
    for ts in ["4/4"] * 4 + ["3/4"] + ["4/4"] * 3:   # 75–82
        mv.meter(ts)
    mv.meter("4/4", 8)                     # 83–90
    for ts in PT_M:                        # 91–100
        mv.meter(ts)
    mv.meter("4/4", 9)                     # 101–109
    mv.meter("4/4", 10)                    # 110–119
    for ts in ["7/8", "7/8", "3/4", "3/4", "4/4", "4/4"]:   # 120–125
        mv.meter(ts)
    for ts in PT_M:                        # 126–135
        mv.meter(ts)
    mv.meter("4/4", 9)                     # 136–144
    mv.meter("4/4", 4)                     # 145–148

    mv.tempo(1, 132, "Allegro con fuoco")
    mv.ramp(39, 43, 128, 104, "poco allargando")
    mv.tempo(43, 104, "Più largo, cantabile")
    mv.ramp(52, 59, 104, 132, "poco a poco animando")
    mv.tempo(59, 132, "Tempo I")
    mv.tempo(75, 120, "Meno mosso")
    mv.tempo(83, 132, "Tempo I")
    mv.ramp(99, 101, 132, 112, "allargando")
    mv.tempo(101, 112, "Largamente")
    mv.tempo(110, 120, "Con moto, sempre crescendo")
    mv.ramp(122, 126, 112, 72, "allargando molto")
    mv.tempo(126, 80, "Maestoso grandioso")
    mv.ramp(143, 145, 80, 70, "allarg.")
    mv.tempo(145, 66, "Largo")
    for b, l in [(15, "1"), (25, "2"), (35, "3"), (43, "4"), (52, "5"), (59, "6"), (67, "7"), (75, "8"),
                 (83, "9"), (91, "10"), (101, "11"), (110, "12"), (120, "13"), (126, "14"), (136, "15"),
                 (145, "16")]:
        mv.mark(b, l)
    mv.key(43, -1)
    mv.key(101, 2)
    mv.key(110, 2)
    mv.key(120, -1)
    mv.key(126, 2)

    # ================= ВСТУПЛЕНИЕ (1–14) =================
    tutti_d = "<d d'>4->\\ff r4 r2 |"
    P("bb db", 1, tutti_d)
    P("bk bnb", 1, "d,4->\\ff r4 r2 |")
    P("fg", 1, "d4->\\ff r4 r2 |")
    P("da", 1, "d'4->\\ff r4 r2 |")
    P("dp1 dp2 fl", 1, "d''4->\\ff r4 r2 |")
    P("bn1 bn2", 1, "<d' a' d''>4->\\ff r4 r2 |")
    P("bn3", 1, "<d a>4->\\ff r4 r2 |")
    P("p2", 1, "<bd tt>4->\\ff r4 r2 |")
    P("p3", 1, "cy4->\\ff r4 r2 |")
    P("timp", 1, "d,1:\\ff\\> | d,1:\\pp | d,2..:\\< | d,1:\\mf\\> | d,1:\\p | r2.. | d,4->\\ff r2 | "
                 "d,4->\\f r a,-> r | d,4-> r a,-> r | d,4-> r a,-> r | d,4-> r a,4.-> | d,4-> r a,4.-> | "
                 "d,4-> r d,-> r | a,1:\\< |")
    P("bk", 2, "d,1:\\pp | r2.. | d,1:\\mp\\> | r1 | r2.. | d,4->\\ff r2 |")
    P("fl", 2, "r2 r8 d'''16(\\mp a'' e'' d'' a'8) | r2.. | r1 | r2 r8 a'''16(\\mf e''' d''' a'' e''8) | r2.. | r2. |")
    P("dp1", 2, "r1 | r2.. | r2 r8 d'''16(\\mp a'' e'' d'' a'8) | r1 | r4 r4 a''16(\\mf e'' d'' a' e''8) |")
    # зерно поднимается: басы → альты → домры
    P("db bb", 3, "d8->\\mf e g a d'4.-> |")
    P("da cl", 5, "d'4.->\\f e'8 g'4-> a'4-> |")
    P("dp2", 6, "d''8->\\f e'' g'' a'' d'''4.-> |")
    P("bn1 bn2", 4, "<d' ees' a'>1\\p\\< | <d' f' a'>1\\mf | r2.. |")
    P("p2", 4, "bd1:\\pp\\< | bd4->\\mf r2. | r2.. | <bd tt>4->\\ff r2 |")
    P("bb db", 7, "<d a>4->\\ff r2 |")
    P("bnb", 7, "d,4->\\ff r2 |")
    P("dp1 dp2", 7, "<d'' a''>4->\\ff r2 |")
    P("bn1 bn2 bn3", 7, "<d' a' d''>4->\\ff r2 |".replace("<d' a' d''>4->\\ff r2 |", "<d' a' d''>4->\\ff r2 |"))
    P("p3", 7, "cy4->\\ff r2 |")
    # остинато
    om = ["4/4", "4/4", "4/4", "7/8", "7/8", "4/4", "4/4"]
    P("bb db", 8, pulse(om, ["d", "d", "d", "d", "d", "d", ["d"] * 4 + ["a,"] * 4], "f"))
    P("bk", 8, "d,4.->\\f d,4. d,4 | d,4. d,4. d,4 | d,4. d,4. d,4 | d,4 d,4 d,4. | d,4 d,4 d,4. | "
               "d,4. d,4. d,4 | d,4. a,,4. a,,4 |")
    P("bs", 8, "r8 <a d' f'>-.\\mf r q-. r q-. r q-. | r8 q-. r q-. r q-. r q-. | r8 <bes d' f'>-. r q-. r q-. r q-. | "
               "r8 <a d' f'>-. r q-. r q-. q-. | r8 <bes d' g'>-. r q-. r q-. q-. | r8 <a d' f'>-. r q-. r q-. r q-. | "
               "r8 <a cis' e'>-.\\< r q-. r q-. r q-. |")
    P("p4", 8, "tb8->\\mf tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | "
               "tb8-> tb tb-> tb tb-> tb tb | tb8-> tb tb-> tb tb-> tb tb | tb8-> tb tb tb-> tb tb tb-> tb | tb1:\\< |")
    P("fl bp", 11, "a'8(\\f b' d'' e'' g''4.->) | bes'8( c'' ees'' f'' a''4.->) | r1 | r1 |")
    P("dp1 dp2", 13, "d''4.->\\f e''8 g''4-> a''4-> | <cis'' a''>1:\\< |")
    P("bn1", 13, "<d' f' a'>1\\f | <e' g' cis''>1\\< |")
    P("bn2", 13, "<a d'>1\\f | <a cis'>1\\< |")
    P("bnb", 8, "d,1\\mf~ | d,1~ | d,1~ | d,2..~ | d,2.. | d,1 | a,,1\\< |")

    # ================= ГЛАВНАЯ ПАРТИЯ (15–24) =================
    P("dp1 dp2 fl", 15, PERUN, oct=1)
    P("ob cl da bn1", 15, PERUN)
    roots = [["d"] * 8, halves("bes,", "a,"), halves("g,", "a,"), ["d"] * 6, ["f,"] * 8, halves("d", "c"),
             ["f,", "f,", "g,", "g,", "a,", "a,", "a,"], halves("bes,", "g,"), ["a,"] * 8, ["d"] * 6]
    P("bb db", 15, pulse(PT_M, roots, "f"))
    bk_main = ("d,4.->\\f d,4. d,4 | bes,,4. a,,4. a,,4 | g,,4. a,,4. a,,4 | d,4. d,4. | f,,4. f,,4. f,,4 | "
               "d,4. c,4. c,4 | f,,4 g,,4 a,,4. | bes,,4. g,,4. g,,4 | a,,4. a,,4. a,,4 | d,4. d,4. |")
    P("bk", 15, bk_main)
    bnb_main = "d,1\\f | bes,,2 a,,2 | g,,2 a,,2 | d,2. | f,,1 | d,2 c,2 | f,,4 g,,4 a,,4. | bes,,2 g,,2 | a,,1 | d,2. |"
    P("bnb", 15, bnb_main)
    stabs = ("r8 <a d' f'>-.\\f r q-. r q-. r q-. | r8 <bes d' f'>-. r q-. r <a c' f'>-. r q-. | "
             "r8 <bes d' g'>-. r q-. r <a cis' g'>-. r q-. | r8 <a d' f'>-. r q-. r q-. | "
             "r8 <a c' f'>-. r q-. r q-. r q-. | r8 <a d' f'>-. r q-. r <c' e' g'>-. r q-. | "
             "<a c' f'>8-> r <bes d' g'>-> r <a cis' e'>-> r r | r8 <bes d' f'>-. r q-. r <bes d' g'>-. r q-. | "
             "r8 <a cis' e'>-. r q-. r <a cis' g'>-. r q-. | <a d' f'>4-> r2 |")
    P("bs", 15, stabs)
    P("ba", 15, "<d a>4->\\f r q-> r | <f bes>4-> r <f a>-> r | <g bes>4-> r <e a>-> r | <d a>4-> r r | "
                "<f a>4-> r q-> r | <d a>4-> r <e c'>-> r | <f c'>4 <g bes>4 <e a>4. | <f bes>4-> r <g bes>-> r | "
                "<e a>4-> r <e g>-> r | <d a>4-> r2 |".replace("<d a>", "<a d'>").replace("<f bes>", "<f bes>"))
    P("bn2", 15, "<d' f' a'>1\\f | <d' f' bes'>2 <c' f' a'>2 | <d' g' bes'>2 <cis' e' a'>2 | <d' f' a'>2. | "
                 "<c' f' a'>1 | <d' f' a'>2 <c' e' g'>2 | <c' f' a'>4 <d' g' bes'>4 <cis' e' a'>4. | "
                 "<d' f' bes'>2 <d' g' bes'>2 | <cis' e' a'>1 | <d' f' a'>2. |")
    P("bn3", 15, "<d a>1\\f | <bes, f>2 <a, e>2 | <g, d>2 <a, e>2 | <d a>2. | <f c'>1 | <d a>2 <c g>2 | "
                 "<f c'>4 <g d'>4 <a e'>4. | <bes, f>2 <g, d>2 | <a, e>1 | <d a>2. |")
    P("timp", 15, "d,4->\\f r r d, | r1 | r2 a,4-> r | d,4-> r r | r1 | d,4-> r r2 | r4 r4 a,4.-> | r1 | "
                  "a,4-> a, a, a, | d,4-> r r |")
    P("p2", 15, "bd4->\\f r2. | r1 | r1 | bd4-> r r | r1 | r1 | r2.. | r1 | r1 | bd4-> r r |")
    P("p3", 15, "sc4->\\f r2. | r1 | r1 | r2. | r1 | sc4-> r2. | r2.. | r1 | sn8->\\mf sn sn sn-> sn sn sn-> sn | sc4->\\f r2 |")

    # ================= 2-е проведение (25–34): тема в теноре, вихри сверху =================
    P("da cl bn2", 25, PERUN)
    P("fg", 25, PERUN, oct=-1)
    swirls = ("a''16(\\f g'' f'' e'' d''8) r8 a''16( g'' f'' e'' d''8) r8 | "
              "f''16( ees'' d'' c'' bes'8) r8 c'''16( bes'' a'' g'' f''8) r8 | "
              "g''16( f'' ees'' d'' bes'8) r8 a''16( g'' f'' e'' cis''8) r8 | "
              "d'''16( c''' bes'' a'' f''8) r8 d''4 | "
              "c'''16( bes'' a'' g'' f''8) r8 c'''16( bes'' a'' g'' f''8) r8 | "
              "a''16( g'' f'' e'' d''8) r8 g''16( f'' e'' d'' c''8) r8 | "
              "c'''16( bes'' a'' g'' a'' g'' f'' e'' a''4.) | "
              "f''16( ees'' d'' c'' bes'8) r8 g''16( f'' ees'' d'' bes'8) r8 | "
              "e'''16( d''' cis''' b'' a''8) r8 g''16( f'' e'' d'' cis''8) r8 | "
              "d'''16( c''' bes'' a'' f''8) r8 d''4 |")
    P("fl dp1", 25, swirls)
    P("dp2", 25, swirls.replace("16(\\f", "16(\\mf"), interval="-P4")
    P("bp", 25, "r8 <d'' a''>-.\\f r q-. r q-. r q-. | r8 <d'' f''>-. r q-. r <c'' f''>-. r q-. | "
                "r8 <d'' g''>-. r q-. r <cis'' e''>-. r q-. | r8 <d'' a''>-. r q-. r q-. | "
                "r8 <c'' f''>-. r q-. r q-. r q-. | r8 <d'' f''>-. r q-. r <c'' e''>-. r q-. | "
                "<c'' f''>8-> r <d'' g''>-> r <cis'' e''>-> r r | r8 <d'' f''>-. r q-. r <d'' g''>-. r q-. | "
                "r8 <cis'' e''>-. r q-. r <cis'' g''>-. r q-. | <d'' a''>4-> r2 |")
    P("bb db", 25, pulse(PT_M, roots, "f"))
    P("bk", 25, bk_main)
    P("bnb", 25, bnb_main)
    P("timp", 25, "d,4->\\f r r d, | r1 | r2 a,4-> r | d,4-> r r | r1 | d,4-> r r2 | r4 r4 a,4.-> | r1 | "
                  "a,4-> a, a, a, | d,4-> r r |")
    P("p4", 25, "tb8->\\mf tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | "
                "tb8-> tb tb tb-> tb tb | tb8-> tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | "
                "tb8-> tb tb-> tb tb-> tb tb | tb8-> tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | tb4-> r2 |")
    P("p2", 25, "bd4->\\f r2. | r1 | r1 | bd4-> r r | r1 | r1 | r2.. | r1 | r1 | bd4-> r r |")

    # ================= СВЯЗУЮЩАЯ (35–42): секвенция, затухание к F =================
    P("dp1 fl", 35, "d''4.->\\f e''8 g''4-> a''4-> |")
    P("cl da", 36, "f'4.->\\f g'8 bes'4-> c''4-> |")
    P("dp2 ob", 37, "g'4.->\\mf a'8 c''4-> d''4-> |")
    P("da cl", 38, "c''4.\\mp d''8 f''4 g''4 |")
    P("fl ob", 39, "bes''2(\\mp a''2 | g''2 f''2) |")
    P("cl", 41, "e''8(\\p d'' c'' bes' c''4.) | r2. |")
    P("bb db", 35, pulse(["4/4"] * 4, [["d"] * 8, ["bes,"] * 8, ["c"] * 8, ["f,"] * 8], "mf"))
    P("bb", 39, "g,4\\mp r g, r | c4 r c r | c4 r r4. | r2. |")
    P("bk", 35, "d,4.\\mf d,4. d,4 | bes,,4. bes,,4. bes,,4 | c,4. c,4. c,4 | f,,4. f,,4. f,,4 | g,,2\\mp r2 | "
                "c,2 r2 | c,4 r r4. | r2. |")
    P("bnb", 35, "d,1\\mf | bes,,1 | c,1 | f,,1\\mp | g,,1 | c,1\\p~ | c,2..~ | c,2. |")
    P("bn2", 35, "<d' f' a'>1\\mf | <d' f' bes'>1 | <c' e' g'>1 | <c' f' a'>1\\mp | <d' g' bes'>1 | <c' e' bes'>1\\p | "
                 "<c' e' bes'>2.. | <c' e' g' bes'>2. |".replace("<c' e' g' bes'>", "<c' e' bes'>"))
    P("gkr", 41, "r2.. | c'8(\\p e' g' bes' c'' e'') |")

    # ================= ПОБОЧНАЯ (43–51): тема Дажьбога, преображённая, F-dur =================
    P("da", 43, SEC, trem=True)
    P("bn1", 43, SEC)
    P("bb", 43, "f,2\\mp f, | a,1 | ees2 c | bes,2 a, | g,2 c | f,2 d | c1 | bes,2 c | f,1 |")
    P("bk", 43, "f,,1\\mp | a,,1 | ees,2 c, | bes,,2 a,, | g,,2 c, | f,,2 d, | c,1 | bes,,2 c, | f,,1 |")
    P("bs", 43, "r4 <a c' f'>-.\\p r <bes d' g'>-. | r4 <a c' f'>-. r q-. | r4 <bes ees' g'>-. r <c' ees' g'>-. | "
                "r4 <bes d' f'>-. r <a c' f'>-. | r4 <bes d' g'>-. r <bes e' g'>-. | r4 <a c' f'>-. r <a d' f'>-. | "
                "r4 <c' e' g'>-. r q-. | r4 <bes d' f'>-. r <bes e' g'>-. | r4 <a c' f'>-. r2 |")
    P("gkr", 43, "\\3{ f'8(\\p a' c'' } \\3{ f'' c'' a' } \\3{ g' bes' d'' } \\3{ f'' d'' bes') } | "
                 "\\3{ a'8( c'' f'' } \\3{ a'' f'' c'' } \\3{ a' c'' f'' } \\3{ a'' f'' c'') } | "
                 "\\3{ g'8( bes' ees'' } \\3{ g'' ees'' bes' } \\3{ g' c'' ees'' } \\3{ g'' ees'' c'') } | "
                 "\\3{ f'8( bes' d'' } \\3{ f'' d'' bes' } \\3{ f' a' c'' } \\3{ f'' c'' a') } | "
                 "\\3{ g'8( bes' d'' } \\3{ g'' d'' bes' } \\3{ g' bes' e'' } \\3{ g'' e'' bes') } | "
                 "\\3{ f'8( a' c'' } \\3{ f'' c'' a' } \\3{ f' a' d'' } \\3{ f'' d'' a') } | "
                 "\\3{ g'8( c'' e'' } \\3{ g'' e'' c'' } \\3{ g' c'' e'' } \\3{ g'' e'' c'') } | "
                 "\\3{ f'8( bes' d'' } \\3{ f'' d'' bes' } \\3{ g' bes' e'' } \\3{ g'' e'' bes') } | "
                 "<f' a' c'' f''>1 |")
    P("fl", 47, "d'''2(\\p c'''4 bes''4 | a''2 c'''2) | g''2.( a''8 bes'' | f''4 e'' d'' e'' | f''1) |")
    P("bn2", 43, "<a c'>1\\pp | <a c'>1 | <g bes>2 <g c'>2 | <f bes>2 <f a>2 | <g bes>2 <g bes>2 | <a c'>2 <a d'>2 | "
                 "<g c'>1 | <f bes>2 <g bes>2 | <a c'>1 |")
    P("p4", 43, "tr1:\\ppp | r1 | r1 | r1 | r1 | r1 | r1 | r1 | tr2\\pp r2 |")
    # ответ: гобой и флейта, оживление
    P("ob fl", 52, "f''2(\\mp g''4 bes''4 | c'''2. d'''8 c''' | bes''4 g'' c''' ees''' | d'''2) r2 |")

    P("da", 52, "c'1:\\p | c'2: d'2: | ees'2: g'2: | f'2: r2 |")
    P("bb", 52, "f,2\\p f, | a,1 | ees2 c | bes,2\\< g, |")
    P("bk", 52, "f,,1\\p | a,,1 | ees,2 c, | bes,,2 g,,2\\< |")
    P("bs", 52, "r4 <a c' f'>-.\\p r q-. | r4 <a c' f'>-. r q-. | r4 <bes ees' g'>-. r <c' ees' g'>-. | r4 <bes d' f'>-.\\< r <bes d' g'>-. |")
    P("bb db", 56, pulse(["7/8"] * 3, ["g,", "g,", "a,"], "mf"))
    P("bk", 56, "g,,4\\mf g,,4 g,,4. | g,,4 g,,4 g,,4. | a,,4 a,,4 a,,4.\\< |")
    P("p4", 56, "tb8->\\mf tb tb-> tb tb-> tb tb | tb8-> tb tb-> tb tb-> tb tb | tb8-> tb tb-> tb tb-> tb tb\\< |")
    P("fl bp", 57, "r4 g'16(\\mf a' bes' c'' d''8 e'' f''4.) | r4 a'16( b' c'' d'' e''8 f'' g''4.) |".replace(
        "d''8 e'' f''4.", "d''4.").replace("e''8 f'' g''4.", "e''4."))

    # ================= РАЗРАБОТКА =================
    # 1) голова Перуна в ритме Стрибога, канон по группам (59–66)
    dm = ["7/8"] * 8
    P("bb db", 59, pulse(dm, ["g,", "a,", "bes,", "c", "d", "d", "a,", "a,"], "f"))
    P("bk", 59, "g,,4\\f g,,4 g,,4. | a,,4 a,,4 a,,4. | bes,,4 bes,,4 bes,,4. | c,4 c,4 c,4. | d,4 d,4 d,4. | "
                "d,4 d,4 d,4. | a,,4 a,,4 a,,4. | a,,4 a,,4 a,,4. |")
    P("dp1", 59, "g'8(\\f a' c'' d'' g''4.->) |")
    P("bp", 60, "a'8(\\f b' d'' e'' a''4.->) |")
    P("fl", 61, "bes''8(\\f c''' ees''' f''' bes'''4.->) |")
    P("dp2", 62, "c''8(\\f d'' f'' g'' c'''4.->) |")
    P("da cl", 63, "d'8(\\f e' g' a' d''4.->) |")
    P("fl", 64, "a''8(\\f b'' d''' e''' g'''4.->) |")   # голова Стрибога
    P("dp1", 64, "d''8(\\f e'' g'' a'' d'''4.->) |")    # голова Перуна — одновременно
    P("bp", 64, "a'8(\\f b' d'' e'' g''4.->) |")
    tutti7 = "<a e' a'>8->\\ff q q-> q q-> q q | <a e' a'>8-> q q-> q q-> q q |"
    P("bs", 65, tutti7.replace("<a e' a'>", "<a cis' e'>"))
    P("dp1 dp2", 65, tutti7.replace("<a e' a'>", "<e'' a''>"))
    P("bn1 bn2", 65, tutti7.replace("<a e' a'>", "<cis'' e'' a''>").replace("<cis'' e'' a''>8->\\ff", "<cis'' e'' a''>8->\\ff"))
    P("bs", 59, "r8 <bes d' g'>-.\\mf r q-. r q-. q-. | r8 <a c' e'>-. r q-. r q-. q-. | r8 <bes d' f'>-. r q-. r q-. q-. | "
                "r8 <c' e' g'>-. r q-. r q-. q-. | r8 <a d' f'>-. r q-. r q-. q-. | r8 <a d' f'>-. r q-. r q-. q-. |")
    P("p4", 59, ("tb8-> tb tb-> tb tb-> tb tb | " * 8).strip().replace("tb8->", "tb8->\\mf", 1))
    P("timp", 59, "r2.. | a,4\\f r r4. | r2.. | r2.. | d,4 r d,4. | d,4 r d,4. | a,4->\\ff a,-> a,4.-> | a,4-> a,-> a,4.:-> |")
    P("p3", 65, "sn8->\\f sn sn-> sn sn-> sn sn | sc4->\\ff r4 r4. |")
    # 2) бас Велеса на D-фригийском против стретты головы Перуна (67–74)
    vel_d = "d2.(\\ff ees4 | g2 a2 | bes1 | a2. ees4 | d1) | d2.( ees4 | g2 a2 | bes1) |"
    P("bb db bn3", 67, vel_d, arts_add=["marc"])
    P("fg", 67, "d2.(\\ff ees4 | g2 a2) | bes1( | a2. ees4 | d1) | d2.( ees4 | g2 a2) | bes1 |")
    P("bk bnb", 67, "d,2.(\\ff ees,4 | g,,2 a,,2 | bes,,1 | a,,2. ees,4 | d,1) | d,2.( ees,4 | g,,2 a,,2 | bes,,1) |",
      arts_add=["marc"])
    P("dp1", 67, "d''4.->\\f e''8 g''4-> a''4-> | r1 | r1 | a''4.-> bes''8 d'''4-> ees'''4-> | r1 |")
    P("cl da", 68, "g'4.->\\f a'8 c''4-> d''4-> |")
    P("dp2 ob", 69, "bes'4.->\\f c''8 ees''4-> f''4-> |")
    P("fl", 70, "a''4.->\\f bes''8 d'''4-> ees'''4-> |")
    P("bn1 cl", 71, "d''4.->\\ff ees''8 g''4-> a''4-> |")
    hits = ("r8 X->\\ff r4 r8 X-> X-> r | X4-> r8 X-> r4 X4-> | r4 X8-> X-> r8 X-> r4 |")
    for parts, ch in [("bs", "<a d' g'>"), ("bn1 bn2", "<d' g' a'>"), ("dp1 dp2", "<g'' d'''>"), ("ba", "<d' a'>")]:
        P(parts, 72, hits.replace("X", ch))
    P("timp", 67, "d,2.\\ff r4 | r1 | r1 | a,2. r4 | d,1: | d,4-> r d,-> r | a,4-> r a,-> r | d,4-> a,-> d,-> a,-> |")
    P("p2", 67, "bd4->\\f r2. | r1 | <bd tt>4->\\ff r2. | r1 | bd4-> r2. | bd4-> r2. | bd4-> r bd-> r | bd4-> bd-> bd-> bd-> |")
    P("p3", 72, "cy8->\\ff r r4 r8 cy-> r4 | r1 | r4 cy8-> r r2 |")
    # 3) голова Мокоши у гобоя, прерываемая громом (75–82)
    P("ob", 75, "r4 a'4(\\p d''4. e''8 | g''2 a''8 g'' f''4~ | f''2 e''4 d''4 | e''1) | r2. | "
                "r4 d''4( g''4. a''8 | c'''2 bes''4 a''4 | g''1) |")
    P("bn2", 75, "<f' a'>1\\pp | <e' g'>2 <d' f'>2 | <c' e'>2 <bes d'>2 | <a cis' e'>1 | r2. | <g bes d'>1\\pp | "
                 "<a c' f'>2 <g c' e'>2 | <g bes d'>1 |")
    P("bnb", 75, "d,1\\pp | c,1 | a,,2 bes,,2 | a,,1 | r2. | g,,1 | f,,2 c,2 | g,,1 |")
    P("da", 80, "r2 a2(\\p | d'2 e'2 | f'1) |", trem=True)
    thunder = "<d f a d'>4->\\ff r r |"
    P("bn3", 79, thunder.replace("<d f a d'>", "<d a d'>"))
    P("bn1", 79, thunder.replace("<d f a d'>", "<d' a' d''>"))
    P("bs", 79, thunder.replace("<d f a d'>", "<a d' f'>"))
    P("bb db", 79, "<d a>4->\\ff r r |")
    P("bk", 79, "d,4->\\ff r r |")
    P("timp", 78, "d,1:\\pp\\< | d,4->\\ff r r | a,1:\\pp | a,1: | a,1:\\< |")
    P("p2", 79, "<bd tt>4->\\ff r r | r1 | r1 | bd1:\\ppp\\< |")
    P("p3", 79, "cy4->\\ff r r |")
    # 4) органный пункт A, стретта зерна, нарастание (83–90)
    P("bk", 83, "a,,1\\mp | a,,1 | a,,1 | a,,1\\< | a,,4 a,, a,, a,, | a,,4 a,, a,, a,, | a,,8 a,, a,, a,, a,, a,, a,, a,, | "
                "a,,8\\ff a,, a,, a,, a,,4-> r |")
    P("bnb", 83, "a,,1\\mp~ | a,,1~ | a,,1~ | a,,1\\<~ | a,,1~ | a,,1~ | a,,1~ | a,,2.\\ff r4 |")
    P("timp", 83, "a,1:\\mp | a,1: | a,1: | a,1:\\< | a,1: | a,1: | a,1:\\f | a,2.:\\ff a,4-> |")
    P("db", 83, "a4.->\\mp b8 d'4-> e'4-> | a1 |", trem=False)
    P("da cl", 84, "d'4.->\\mf e'8 g'4-> a'4-> | d''1 |")
    P("dp2 ob", 85, "a'4.->\\mf b'8 d''4-> e''4-> | a''1 |")
    P("dp1 fl", 86, "d''4.->\\f e''8 g''4-> a''4-> | d'''1 |")
    P("bn1", 86, "<a' d'' e''>1\\f | <a' d'' e''>1\\< | <a' cis'' e'' g''>1\\ff | <a' cis'' e'' g''>2. r4 |")
    P("bn2", 86, "<a d' e'>1\\f | <a d' e'>1\\< | <a cis' e' g'>1\\ff | <a cis' e' g'>2. r4 |")
    P("dp1 dp2", 88, "<e'' a''>1:\\f\\< | <g'' cis'''>1:\\ff | <g'' cis'''>2.: r4 |")
    P("da", 87, "e'1:\\f\\< | e'1: | e'1:\\ff | e'2.: r4 |")
    P("bs", 87, "<a d' e'>1:\\f\\< | <a cis' e'>1: | <a cis' g'>1:\\ff | q2.: r4 |")
    P("fl ob cl", 88, "e''4\\f\\< fis'' g'' a'' | b''4 cis''' d''' e''' | e'''2.\\ff r4 |".replace("e'''2.\\ff", "e'''2.\\ff"))
    P("bb db", 87, "a,4\\f a, a, a, | a,4 a, a, a, | a,8 a, a, a, a, a, a, a, | a,8\\ff a, a, a, a,4-> r |")
    P("p3", 87, "sc1:\\p\\< | sc1: | sc2.:\\ff r4 |")
    P("p2", 89, "bd1:\\p\\< | bd2.:\\ff r4 |")

    # ================= РЕПРИЗА (91–100) =================
    P("dp1 dp2 fl", 91, PERUN_R.replace("\\f", "\\ff", 1), oct=1)
    P("ob cl bn1", 91, PERUN_R.replace("\\f", "\\ff", 1))
    P("da", 91, PERUN_R.replace("\\f", "\\ff", 1), trem=False)
    roots_r = [["d"] * 8, halves("bes,", "a,"), halves("g,", "a,"), ["d"] * 6, ["f,"] * 8, halves("d", "c"),
               ["f,", "f,", "g,", "g,", "a,", "a,", "a,"], halves("d", "g,"), ["a,"] * 8, ["d"] * 6]
    P("bb db", 91, pulse(PT_M, roots_r, "ff"))
    P("bk", 91, bk_main.replace("bes,,4. g,,4. g,,4", "d,4. g,,4. g,,4").replace("\\f", "\\ff"))
    P("bnb", 91, bnb_main.replace("bes,,2 g,,2", "d,2 g,,2").replace("\\f", "\\ff"))
    P("bs", 91, stabs.replace("\\f", "\\ff").replace("r8 <bes d' f'>-. r q-. r <bes d' g'>-. r q-. | r8 <a cis' e'>",
                                                      "r8 <a d' fis'>-. r q-. r <b d' g'>-. r q-. | r8 <a cis' e'>")
      .replace("<a d' f'>4-> r2 |", "<a d' fis'>4-> r2 |"))
    P("bn2", 91, "<d' f' a'>1\\ff | <d' f' bes'>2 <c' f' a'>2 | <d' g' bes'>2 <cis' e' a'>2 | <d' f' a'>2. | "
                 "<c' f' a'>1 | <d' f' a'>2 <c' e' g'>2 | <c' f' a'>4 <d' g' bes'>4 <cis' e' a'>4. | "
                 "<d' fis' a'>2 <d' g' b'>2 | <cis' e' a'>1 | <d' fis' a'>2. |")
    P("bn3", 91, "<d a>1\\ff | <bes, f>2 <a, e>2 | <g, d>2 <a, e>2 | <d a>2. | <f c'>1 | <d a>2 <c g>2 | "
                 "<f c'>4 <g d'>4 <a e'>4. | <d a>2 <g, d>2 | <a, e>1 | <d a>2. |")
    P("timp", 91, "d,4->\\ff r r d, | r1 | r2 a,4-> r | d,4-> r r | r1 | d,4-> r r2 | r4 r4 a,4.-> | d,4 r r2 | "
                  "a,4-> a, a, a, | d,2.:-> |")
    P("p2", 91, "<bd tt>4->\\ff r2. | r1 | r1 | bd4-> r r | r1 | bd4-> r2. | r2.. | r1 | r1 | bd4-> r r |")
    P("p3", 91, "sc4->\\ff r2. | r1 | r1 | r2. | sc4-> r2. | r1 | r2.. | sc4-> r2. | sn8->\\f sn sn sn-> sn sn sn-> sn | sc4->\\ff r2 |")
    P("p4", 91, ("tb8-> tb tb tb-> tb tb tb-> tb | " * 3 + "tb8-> tb tb tb-> tb tb | " + "tb8-> tb tb tb-> tb tb tb-> tb | " * 2
                 + "tb8-> tb tb-> tb tb-> tb tb | " + "tb8-> tb tb tb-> tb tb tb-> tb | " * 2 + "tb4-> r2 |")
      .replace("tb8->", "tb8->\\f", 1))

    # ================= побочная в D-dur (101–109): тема Дажьбога; зерно Перуна в середине =================
    P("dp1 dp2 fl", 101, SEC_D, oct=1)
    P("bn1", 101, SEC_D, oct=1)
    P("cl", 101, SEC_D)
    P("da", 101, SEC_D, trem=True)
    P("bb", 101, "d2\\mf d | fis,1 | c2 a, | g,2 fis, | e,2 a, | d2 b, | a,1 | g,2 a, | d1 |")
    P("bk", 101, "d,1\\mf | fis,,1 | c,2 a,, | g,,2 fis,, | e,,2 a,, | d,2 b,, | a,,1 | g,,2 a,, | d,1 |")
    P("bnb", 101, "d,1\\mp | fis,,1 | c,2 a,, | g,,2 fis,, | e,,2 a,, | d,2 b,, | a,,1 | g,,2 a,, | d,1 |")
    P("fg bn3", 101, "r1 | d4.->\\mf e8 g4-> a4-> | r1 | d4.-> e8 g4-> a4-> | r1 | r1 | a4.-> b8 d'4 e'4 | r1 | r1 |")
    P("bs", 101, "<a d' fis'>2:\\mf <b d' e'>2: | <a d' fis'>1: | <c' e' g'>2: <a c' e'>2: | <b d' g'>2: <a d' fis'>2: | "
                 "<b e' g'>2: <a cis' g'>2: | <a d' fis'>2: <b d' fis'>2: | <a cis' e'>1: | <b d' g'>2: <a cis' g'>2: | "
                 "<a d' fis'>1: |")
    P("gkr", 101, "\\3{ d'8(\\mf fis' a' } \\3{ d'' a' fis' } \\3{ e' g' b' } \\3{ e'' b' g') } | "
                  "\\3{ fis'8( a' d'' } \\3{ fis'' d'' a' } \\3{ fis' a' d'' } \\3{ fis'' d'' a') } | "
                  "\\3{ e'8( g' c'' } \\3{ e'' c'' g' } \\3{ e' a' c'' } \\3{ e'' c'' a') } | "
                  "\\3{ d'8( g' b' } \\3{ d'' b' g' } \\3{ d' fis' a' } \\3{ d'' a' fis') } | "
                  "\\3{ e'8( g' b' } \\3{ e'' b' g' } \\3{ e' g' cis'' } \\3{ e'' cis'' g') } | "
                  "\\3{ d'8( fis' a' } \\3{ d'' a' fis' } \\3{ d' fis' b' } \\3{ d'' b' fis') } | "
                  "\\3{ e'8( a' cis'' } \\3{ e'' cis'' a' } \\3{ e' a' cis'' } \\3{ e'' cis'' a') } | "
                  "\\3{ d'8( g' b' } \\3{ d'' b' g' } \\3{ e' g' cis'' } \\3{ e'' cis'' g') } | <d' fis' a' d''>1 |")
    P("p5", 101, "d'2\\mf r2 | r1 | r1 | r1 | r1 | r1 | a'2 r2 | r1 | d'1 |", instr="bells")
    P("timp", 101, "d,2\\mf r2 | r1 | r1 | r1 | r1 | r1 | a,2 r2 | r2 a,2 | d,1: |")
    P("p3", 101, "sc2->\\mf r2 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | sc1:\\p |")

    # ================= СИНТЕЗ (110–125) =================
    ground = "d2.( e4 | g2 a2 | b1 | a2. e4 | d1) |"
    P("bb db", 110, (ground + " " + ground).replace("d2.(", "d2.(\\mf", 1), arts_add=["ten"])
    P("bk", 110, ("d,2.( e,,4 | g,,2 a,,2 | b,,1 | a,,2. e,,4 | d,1) | " * 2).strip().replace("d,2.(", "d,2.(\\mf", 1))
    P("bnb", 110, ("d,2. e,4 | g,,2 a,,2 | b,,1 | a,,2. e,4 | d,1 | " * 2).strip().replace("d,2.", "d,2.\\mp", 1))
    # вступления голов (1-я волна)
    P("ob", 110, "r4 a'4(\\mp d''4. e''8 | g''2 a''8 g'' fis''4) | e''2( d''2) | b'1 | a'1 | "
                 "r4 d''4(\\mf g''4. a''8 | c'''2 b''4 a''4) | fis''1 | e''1 | fis''1 |")
    P("fl", 111, "a''8(\\mp b'' d''' e''' g'''4.) r8 | r1 | r1 | r1 | r1 | a''8(\\mf b'' d''' e''' g'''4.) r8 | r1 | "
                 "a''8( b'' d''' e''' a'''4.) r8 | r1 |")
    P("bp", 111, "a'8(\\mp b' d'' e'' g''4.) r8 | r1 | r1 | r1 | r1 | a'8(\\mf b' d'' e'' g''4.) r8 | r1 | "
                 "a'8( b' d'' e'' a''4.) r8 | r1 |")
    P("da cl", 112, "d'2(\\mf e'4 g'4 | a'1) | r1 | r1 | r1 | d''2( e''4 g''4 | a''1) | r1 |")
    P("dp1 dp2", 113, "d''4.->\\f e''8 g''4-> a''4-> | d'''1 |")
    P("bn1", 115, "d'4.->\\f e'8 g'4-> a'4-> | d''1 | r1 | d''4.-> e''8 g''4-> a''4-> | d'''1 |")
    P("dp1", 116, "r1 | d'''2.->\\f cis'''8( a'') | b''4( a''8 g'' fis''4 e''8 fis'') | d''1:\\< |")
    P("dp2", 116, "r1 | fis''2.->\\f e''8( cis'') | d''4( cis''8 b' a'4 g'8 a') | fis'1:\\< |")
    P("bn2", 110, "<fis' a'>1\\p | <g' b'>2 <e' a'>2 | <fis' b'>1 | <e' a'>2. <e' g'>4 | <fis' a'>1 | "
                  "<fis' a'>1\\mf | <g' b'>2 <e' a'>2 | <fis' b'>1 | <e' a'>2. <e' g'>4 | <fis' a'>1\\< |")
    P("p4", 110, ("tb8->\\p tb tb tb-> tb tb tb-> tb | " + "tb8-> tb tb tb-> tb tb tb-> tb | " * 9).strip())
    P("p3", 115, "sn8->\\mp sn sn sn-> sn sn sn-> sn | sn8-> sn sn sn-> sn sn sn-> sn | sn8-> sn sn sn-> sn sn sn-> sn | "
                 "sn8->\\mf sn sn sn-> sn sn sn-> sn | sn8-> sn sn sn-> sn sn sn-> sn\\< |")
    P("timp", 110, "d,2\\mp r2 | r1 | r1 | a,2 r2 | d,2 r2 | d,2\\mf r2 | r1 | r1 | a,2 r2 | d,1:\\< |")
    P("gz", 110, "d'8(\\p fis' a' d'' a'2) | r1 | b8( d' fis' b' d''2) | r1 | d'8( fis' a' d'' fis''2) | "
                 "d'8(\\mf fis' a' d'' a'2) | r1 | b8( d' fis' b' d''2) | r1 | d'8( fis' a' d'' fis''2) |")
    # 120–125: B — C — A7, нарастание к апофеозу
    P("bb db", 120, pulse(["7/8", "7/8", "3/4", "3/4"], ["bes,", "bes,", "c", "c"], "f") + " a,1:\\f\\< | a,1:\\ff |")
    P("bk", 120, "bes,,4\\f bes,,4 bes,,4. | bes,,4 bes,,4 bes,,4. | c,4. c,4. | c,4. c,4. | a,,1\\< | a,,1\\ff |")
    P("bnb", 120, "bes,,2..\\f | bes,,2.. | c,2. | c,2. | a,,1\\< | a,,1\\ff |")
    P("fl", 120, "f''8(\\f g'' bes'' c''' f'''4.->) | f''8( g'' bes'' c''' g'''4.->) | c'''4.-> d'''8 f'''4-> | "
                 "c'''2.-> | e'''1\\< | e'''2.\\ff r4 |")
    P("ob", 120, "d''8(\\f f'' g'' a'' d'''4.->) | d''8( f'' g'' a'' d'''4.->) | g''4.-> a''8 c'''4-> | g''2.-> | "
                 "cis'''1\\< | cis'''2.\\ff r4 |")
    P("dp1", 120, "f''8(\\f g'' bes'' c''' f'''4.->) | f''8( g'' bes'' c''' g'''4.->) | c'''4.-> d'''8 f'''4-> | "
                     "c'''2.-> | e'''1:\\< | e'''1\\ff |")
    P("dp2", 120, "d''8(\\f f'' g'' a'' d'''4.->) | d''8( f'' g'' a'' d'''4.->) | g''4.-> a''8 c'''4-> | g''2.-> | "
                     "cis'''1:\\< | cis'''1\\ff |")
    P("bs", 120, "<bes d' f'>8->\\f q q-> q q-> q q | q8-> q q-> q q-> q q | <c' e' g'>8-> q q q-> q q | q8-> q q q-> q q | "
                 "<a cis' g'>1:\\< | q1:\\ff |")
    P("ba", 120, "<f bes>8->\\f q q-> q q-> q q | q8-> q q-> q q-> q q | <g c'>8-> q q q-> q q | q8-> q q q-> q q | "
                 "<e a>1:\\< | q1:\\ff |")
    P("bn1", 120, "<bes' d'' f''>2..\\f | <bes' d'' f''>2.. | <c'' e'' g''>2. | <c'' e'' g''>2. | "
                  "<cis'' e'' g'' a''>1\\< | q1\\ff |")
    P("da", 120, "bes'2..\\f | bes'2.. | c''2. | c''2. | a'1\\< | a'1\\ff |")
    P("cl", 120, "bes'2..\\f | bes'2.. | c''2. | c''4 r4 r4 | a'1\\< | a'2.\\ff r4 |")
    P("timp", 120, "r2.. | r2.. | r2. | r2. | a,1:\\f\\< | a,1:\\ff |")
    P("p2", 124, "bd1:\\mf\\< | bd1:\\ff |")
    P("p3", 120, "sn8->\\f sn sn-> sn sn-> sn sn | sn8-> sn sn-> sn sn-> sn sn | r2. | r2. | sc1:\\mf\\< | sc1:\\ff |")
    P("p4", 120, "tb8->\\f tb tb-> tb tb-> tb tb | tb8-> tb tb-> tb tb-> tb tb | tb4 tb tb | tb4 tb tb | tb1:\\< | tb1: |")

    # ================= АПОФЕОЗ, волна 1 (126–135): тема Перуна в D-dur + тема Дажьбога контрапунктом =================
    P("dp1 dp2 fl bn1", 126, PERUN_MAJ, oct=1)
    P("ob", 126, PERUN_MAJ)
    dazh_cp = ("a1\\f | r4 d'4( e'4 g'4 | a'2 b'4 a'4) | fis'4( e'4 a'4) | b'2( a'2) | d''2( cis''4 a'4) | "
               "b'4( g'8 a' b'4.) | d''2( e''4 d''8 b') | a'4( g'4 fis'4 e'4) | d'2. |")
    P("da", 126, dazh_cp, trem=True)
    P("cl bn2", 126, dazh_cp)
    ap_bass = "d2\\ff a,2 | g,2 a,2 | g,2 fis,2 | d2. | fis,2 d2 | d2 cis2 | a,4 a,4 a,4. | d2 g,2 | a,1 | d2. |"
    P("bb db", 126, ap_bass, arts_add=["ten"])
    P("fg", 126, "d2\\ff a,2 | g,2 a,4 r4 | g,2 fis,2 | d2. | fis,2 d4 r4 | d2 cis2 | a,4 a,4 a,4. | d2 g,4 r4 | a,1 | d2. |")
    P("bk", 126, "d,2\\ff a,,2 | g,,2 a,,2 | g,,2 fis,,2 | d,2. | fis,,2 d,2 | d,2 cis,2 | a,,4 a,,4 a,,4. | d,2 g,,2 | a,,1 | d,2. |")
    P("bnb", 126, "d,1\\ff | g,,2 a,,2 | g,,2 fis,,2 | d,2. | fis,,2 d,2 | d,2 cis,2 | a,,4 a,,4 a,,4. | d,2 g,,2 | a,,1 | d,2. |")
    P("bn3", 126, "<d a>1\\ff | <g, d>2 <a, e>2 | <g, d>2 <fis, d>2 | <d a>2. | <fis, d>2 <d a>2 | <d a>2 <cis a>2 | "
                  "<a, e>4 q q4. | <d a>2 <g, d>2 | <a, e>1 | <d a>2. |")
    ap_acc = ("<a d' fis'>8->\\ff q q q-> q q q-> q | <b d' g'>8-> q q q-> <a cis' e'> q q-> q | "
              "<b d' g'>8-> q q q-> <a d' fis'> q q-> q | <a d' fis'>8-> q q q-> q q | "
              "<a d' fis'>8-> q q q-> q q q-> q | <a d' fis'>8-> q q q-> <a cis' e'> q q-> q | "
              "<a cis' g'>8-> q q-> q q-> q q | <a d' fis'>8-> q q q-> <b d' g'> q q-> q | "
              "<a cis' e'>8-> q q q-> <a cis' g'> q q-> q | <a d' fis'>4-> r r |")
    P("bs", 126, ap_acc)
    P("ba", 126, ap_acc.replace("<a d' fis'>", "<d' a'>").replace("<b d' g'>", "<d' g'>")
      .replace("<a cis' e'>", "<cis' e'>").replace("<a cis' g'>", "<cis' g'>"))
    P("bp", 126, ap_acc.replace("<a d' fis'>", "<fis' a' d''>").replace("<b d' g'>", "<g' b' d''>")
      .replace("<a cis' e'>", "<e' a' cis''>").replace("<a cis' g'>", "<e' g' cis''>"))
    P("timp", 126, "d,4->\\ff r a,-> r | r1 | r1 | d,4-> r r | r1 | d,4-> r a, r | a,4-> a,-> a,4.-> | d,4-> r r2 | "
                   "a,1: | d,2.:-> |")
    P("p2", 126, "<bd tt>4->\\ff r2. | r1 | r1 | bd4-> r r | r1 | bd4-> r2. | r2.. | bd4-> r2. | r1 | bd4-> r r |")
    P("p3", 126, "sc4->\\ff r2. | r1 | r1 | r2. | r1 | sc4-> r2. | r2.. | r1 | sc1:\\f\\< | sc4->\\ff r r |")
    P("p4", 126, "tb8->\\f tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | "
                 "tb8-> tb tb tb-> tb tb | tb8-> tb tb tb-> tb tb tb-> tb | tb8-> tb tb tb-> tb tb tb-> tb | "
                 "tb8-> tb tb-> tb tb-> tb tb | tb8-> tb tb tb-> tb tb tb-> tb | tb1: | tb4-> r r |")
    P("p5", 126, "d'2\\ff r2 | r1 | r1 | d'2. | r1 | fis'2 r2 | r2.. | d'2 r2 | a'1 | d'2. |", instr="bells")
    P("gz", 126, "<d' fis' a' d''>4\\ff r2. | r1 | r1 | d'8( fis' a' d'' fis''4) | r1 | <d' fis' a' d''>4 r2. | r2.. | "
                 "r1 | e'8( a' cis'' e'' a''2) | <d' fis' a' d''>4 r r |")
    P("gkr", 126, "<d'' fis'' a'' d'''>4\\ff r2. | r1 | r1 | <d'' fis'' a''>4 r r | r1 | <d'' fis'' a'' d'''>4 r2. | r2.. | "
                  "r1 | <cis'' e'' g'' a''>1 | <d'' fis'' a'' d'''>4 r r |")
    P("gkl", 126, "<d, d>4\\ff r2. | r1 | r1 | <d, d>4 r r | r1 | <d, d>4 r2. | r2.. | r1 | <a,, a,>1 | <d, d>4 r r |", oct=1)

    # ================= АПОФЕОЗ, волна 2 (136–144): гимн Дажьбога над зерном Перуна =================
    P("dp1 dp2 fl ob bn1", 136, DAZH)
    P("cl da", 136, DAZH.replace("\\ff", "\\f"), oct=-1)
    dbass = "d2\\ff d | fis,2 b, | c2 f, | g,2 a, | bes,2 c | g,2 e, | c2 b, | a,4 a, fis, a, | d1 |"
    P("bb db", 136, dbass, arts_add=["ten"])
    P("bk", 136, "d,1\\ff | fis,,2 b,, | c,2 f,, | g,,2 a,, | bes,,2 c, | g,,2 e,, | c,2 b,, | a,,4 a,, fis,, a,, | d,1 |")
    P("bnb", 136, "d,1\\ff | fis,,2 b,, | c,2 f,, | g,,2 a,, | bes,,2 c, | g,,2 e,, | c,2 b,, | a,,2 fis,,4 a,, | d,1 |")
    P("fg bn3", 136, "d4.->\\ff e8 g4-> a4-> | fis2. r4 | g2 a2 | b2 a4 r4 | bes,4.-> c8 d4-> e4-> | b2 g2 | g2 g4 r4 | "
                     "e4 e d cis | d4.-> e8 g4-> a4-> |")
    P("bs", 136, "<a d' fis'>2:\\ff <b d' g'>2: | <a cis' fis'>2: <b d' fis'>2: | <c' e' g'>2: <a c' f'>2: | "
                 "<b d' g'>2: <a d' fis'>2: | <bes d' f'>2: <c' e' g'>2: | <b d' g'>2: <b e' g'>2: | "
                 "<c' e' g'>2.: <b d' g'>4 | <c' e' a'>4 <b e' g'> <a d' fis'> <a cis' e'> | <a d' fis'>1: |")
    P("ba", 136, "<d' a'>2\\ff <d' b'>2 | <cis' a'>2 <d' b'>2 | <e' c''>2 <f' c''>2 | <d' b'>2 <d' a'>2 | "
                 "<d' bes'>2 <e' c''>2 | <d' b'>2 <e' b'>2 | <e' c''>2. <d' b'>4 | <e' a'>4 <e' b'> <d' a'> <e' a'> | <d' a'>1 |")
    P("bp", 136, "<fis' a' d''>2:\\ff <g' b' d''>2: | <fis' a' cis''>2: <fis' b' d''>2: | <g' c'' e''>2: <f' a' c''>2: | "
                 "<g' b' d''>2: <fis' a' d''>2: | <f' bes' d''>2: <g' c'' e''>2: | <g' b' d''>2: <g' b' e''>2: | "
                 "<g' c'' e''>2.: <g' b' d''>4 | <e' a' c''>4 <e' g' b'> <fis' a' d''> <e' a' cis''> | <fis' a' d''>1: |")
    P("bn2", 136, "<fis' a'>2\\ff <g' b'>2 | <fis' a'>2 <fis' b'>2 | <e' g'>2 <f' a'>2 | <d' g'>2 <d' fis'>2 | "
                  "<d' f'>2 <e' g'>2 | <d' g'>2 <e' g'>2 | <e' g'>2. <d' g'>4 | <e' a'>4 <e' g'> <d' fis'> <cis' e'> | "
                  "<d' fis' a'>1 |")
    P("timp", 136, "d,2\\ff r2 | r1 | r1 | r2 a,2 | r1 | r1 | r1 | a,4 a, r a, | d,1:\\fff |")
    P("p2", 136, "<bd tt>4->\\ff r2. | r1 | r1 | r1 | bd4-> r2. | r1 | r1 | r1 | bd1:\\fff |")
    P("p3", 136, "sc2->\\ff r2 | r1 | r1 | r1 | sc2-> r2 | r1 | r1 | sc1:\\f\\< | sc2->\\fff r2 |")
    P("p5", 136, "d''2\\ff r2 | r1 | r1 | r1 | bes'2 r2 | r1 | r1 | r1 | d''1 |", instr="bells")
    P("p4", 136, "tr1:\\f | r1 | r1 | r1 | tr1: | r1 | r1 | r1 | r1 |")
    P("gkr", 136, "d''8(\\ff fis'' a'' d''' a'' fis'' d'' a') | fis'8( a' cis'' fis'' b' d'' fis'' b'') | "
                  "c''8( e'' g'' c''' f'' a'' c''' f''') | g'8( b' d'' g'' fis' a' d'' fis'') | "
                  "bes'8( d'' f'' bes'' c'' e'' g'' c''') | g'8( b' d'' g'' e'' g'' b'' e''') | "
                  "c''8( e'' g'' c''' b' d'' g'' b'') | a'8( c'' e'' a'' a' cis'' e'' a'') | <d'' fis'' a'' d'''>1 |")
    P("gkl", 136, "d,2\\ff a, | fis,2 b, | c2 f, | g,2 a, | bes,2 c | g,2 e, | c2 b, | a,2 a, | d,1 |", oct=1)

    # ================= ФИНАЛ (145–148): ♭VII — IV — I, интонация Мокоши, последний «гром» зерна =================
    top = "d''4(\\fff g''4 a''4 c'''4 | d'''2.) b''4( | a''1) | d'''1\\fermata |"
    P("dp1 dp2 fl ob bn1", 145, top)
    P("cl da", 145, "e'2(\\fff g'2) | g'2( b'2) | a'1 | fis'1\\fermata |")
    P("bn2", 145, "<e' g' c''>1\\fff | <d' g' b'>1 | <d' fis' a'>1 | <d' fis' a' d''>1\\fermata |")
    P("bs", 145, "<c' e' g'>1:\\fff | <b d' g'>1: | <a d' fis'>1: | <a d' fis'>1:\\fermata |")
    P("bp", 145, "<g' c'' e''>1:\\fff | <g' b' d''>1: | <fis' a' d''>1: | <fis' a' d''>1:\\fermata |")
    P("ba", 145, "<e' c''>1\\fff | <d' b'>1 | <d' a'>1 | <d' a'>1\\fermata |")
    P("bb db bn3", 145, "c2\\fff c | g,1 | d4-> e-> g-> a-> | d1\\fermata |")
    P("fg", 145, "c2\\fff c4 r4 | g,1 | d4-> e-> g-> a-> | d1\\fermata |")
    P("bk bnb", 145, "c,1\\fff | g,,1 | d,4-> e,-> g,-> a,-> | d,1\\fermata |")
    P("timp", 145, "r1 | g,1:\\ff | d,4->\\fff e,-> g,-> a,-> | d,1:\\fermata |")
    P("p2", 145, "r1 | bd1:\\f\\< | bd4->\\fff r2. | <bd tt>1\\fermata |")
    P("p3", 145, "cy1\\fff | r1 | cy4-> r2. | cy1\\fermata |")
    P("p4", 145, "tb1:\\f | tb1: | tb8->\\fff tb tb tb-> tb tb tb-> tb | tb1:\\fermata |")
    P("p5", 145, "c''2\\fff r2 | b'2 r2 | a'2 r2 | d''1\\fermata |", instr="bells")
    P("gz", 145, "r1 | <d' g' b' d''>1\\fff | <d' fis' a' d''>1 | <d' fis' a' d''>1\\fermata |")
    P("gkr", 145, "<c'' e'' g'' c'''>1\\fff | <b' d'' g'' b''>1 | <a' d'' fis'' a''>1 | <d'' fis'' a'' d'''>1\\fermata |")
    P("gkl", 145, "<c, c>1\\fff | <g,, g,>1 | <d, d>1 | <d, d>1\\fermata |", oct=1)
    return mv
