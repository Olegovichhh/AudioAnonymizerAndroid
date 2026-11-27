"""
III. МОКОШЬ — «Тайна».  Andante misterioso, molto cantabile.  g-moll (дорийский)

Сложная трёхчастная форма с преобразованной репризой.
  Вступление  т. 1–4    общий звук g'' (у флейты из Стрибога); нисходящий дорийский звукоряд гуслей
  A           т. 5–30   a (5–13): тема Мокоши у солирующей домры-альта (4+5 тактов, 4/4-3/4-5/4);
                        b (14–21): двухголосная инвенция гобоя и кларнета, тень Es-сферы;
                        a' (22–30): тема у кларнета с гетерофонным подголоском альтов, флейта-дискант
  B           т. 31–54  Più mosso: «плач» фагота и басовых домр (ре-фригийский, 5/4);
                        хроматические медианты b-moll — Ges — D (энгармонический общий звук ges''=fis'');
                        органный пункт D; «откровение» — голова темы Мокоши в G-dur (т. 43–46);
                        плач возвращается у кларнета и альтов; ретранзиция
  A'          т. 55–63  тема — эхо в высоких домрах; солистка-альт поёт плач как контрапункт
  переход     т. 64–76  голова темы опускается по регистрам; бас g–f–es–d–c–B–As–G–F–E;
                        голова Мокоши (D–G–A–C) превращается в басовую формулу Велеса (E–F–A–B–C)
"""
from source.composition.notation import Movement

THEME_M = ["4/4", "3/4", "4/4", "5/4", "3/4", "4/4", "4/4", "3/4", "5/4"]
MOKOSH = ("r4 d'4( g'4. a'8 | c''2 d''8 c'' | bes'2. a'8 bes' | g'2 f'4 e'4 d'4) | r4 g'4( a'4 | "
          "bes'4. c''8 d''4 f''4 | e''2~ e''8 d'' c'' bes' | a'4. g'8 f'4 | g'1~ g'4) |")


def build():
    mv = Movement(3, "Мокошь", "Тайна", key_fifths=-2, mode="minor")
    P = mv.put
    for ts in ["4/4", "4/4", "3/4", "4/4"]:                       # 1–4
        mv.meter(ts)
    for ts in THEME_M:                                             # 5–13
        mv.meter(ts)
    for ts in ["4/4", "4/4", "3/4", "4/4", "4/4", "3/4", "4/4", "4/4"]:   # 14–21
        mv.meter(ts)
    for ts in THEME_M:                                             # 22–30
        mv.meter(ts)
    mv.meter("5/4", 4); mv.meter("4/4", 4); mv.meter("3/4", 4)     # 31–42
    mv.meter("4/4", 4); mv.meter("5/4", 4); mv.meter("4/4", 4)     # 43–54
    for ts in THEME_M:                                             # 55–63
        mv.meter(ts)
    for ts in ["4/4", "4/4", "3/4", "4/4", "4/4", "4/4", "3/4", "4/4", "4/4"]:   # 64–72
        mv.meter(ts)
    mv.meter("4/4", 4)                                             # 73–76

    mv.tempo(1, 58, "Andante misterioso, molto cantabile")
    mv.ramp(20, 22, 58, 52, "poco rit.")
    mv.tempo(22, 58, "a tempo")
    mv.tempo(31, 66, "Più mosso, ma sempre misterioso")
    mv.ramp(41, 43, 66, 60, "allargando")
    mv.tempo(43, 60, "Largamente, luminoso")
    mv.tempo(47, 63, "Tempo del pianto")
    mv.ramp(52, 55, 63, 54, "rit.")
    mv.tempo(55, 55, "Tempo I, come un'eco")
    mv.ramp(68, 73, 55, 46, "molto ritardando")
    mv.tempo(73, 50, "Lento, profondo (attacca)")
    for b, l in [(5, "1"), (14, "2"), (22, "3"), (31, "4"), (39, "5"), (43, "6"), (47, "7"), (55, "8"),
                 (64, "9"), (73, "10")]:
        mv.mark(b, l)
    mv.key(31, -1)
    mv.key(43, 1)
    mv.key(47, -2)

    # ================= ВСТУПЛЕНИЕ (1–4) =================
    P("fl", 1, "g''1\\ppp\\> | r1 | r2. | r1 |")
    P("gz", 1, "<g d'>1\\pp^\"флажолеты\" | r1 | r2. | <d' g' a'>1 |")
    P("bnb", 1, "g,,1\\ppp~ | g,,1~ | g,,2.~ | g,,1 |")
    P("bn2", 1, "<bes d' e'>1\\ppp | <bes d' e'>1 | <a c' f'>2. | <bes d' e'>1 |")
    P("gkr", 1, "r1 | g''4(\\pp f'' e'' d'' | c''2 bes'4 | a'2) r2 |")

    # ================= A: a (5–13) — тема Мокоши =================
    P("da", 5, MOKOSH.replace("d'4(", "d'4(\\p^\"Solo\"", 1), trem=True)
    P("bn2", 5, "<bes d'>1\\pp | <c' e'>2. | <bes d'>2. <a c'>4 | <bes d'>2 <a d'>4 <g c'>4 <f a>4 | "
                "<bes d'>2. | <bes d' f'>1 | <c' e' g'>2 <bes d' g'>2 | <a c' f'>2 <a d' f'>4 | <bes d' e'>1~ q4 |")
    P("bnb", 5, "g,1\\pp | c2. | g,2. a,4 | g,2 f,4 e,4 d,4 | g,2. | bes,1 | c2 bes,2 | f,2 d,4 | g,1~ g,4 |")
    P("gz", 5, "g8(\\pp d' g' bes' d''2) | r2. | r2 bes8( d' f' a') | r1 r4 | g8( d' g' a' bes'4) | r1 | "
               "c'8( g' c'' e'' g''2) | r2. | g8( d' g' bes' e''2.) |")
    P("bk", 5, "g,,4\\pp r2. | r2. | r1 | r1 r4 | g,,4 r2 | r1 | r1 | r2. | g,,4 r1 |")
    P("dp1", 10, "d'''1:\\ppp | c'''1: | c'''2.: | bes''1:~ bes''4: |")
    P("dp2", 10, "bes''1:\\ppp | g''1: | a''2.: | g''1:~ g''4: |")
    P("fl", 11, "r2 r8 g''8(\\ppp f'' e'' | f''2. | d''1~ d''4) |")

    # ================= A: b (14–21) — инвенция гобоя и кларнета =================
    P("ob", 14, "r4 f'8(\\p g' bes'4. a'8 | g'4 f'8 d' f'2) | r4 c''8( d'' f''4~ | f''8 ees'' d''4 c''4. bes'8 | "
                "a'2) r2 | r4 bes'8(\\< c'' ees''4~ | ees''8\\mp d'' c''4 bes'4.\\> a'8 | g'1)\\p |")
    P("cl", 14, "r1 | r4 bes8(\\p c' ees'4. d'8 | c'4 bes8 g bes4) | r4 f'8( g' bes'4. a'8 | g'4 f'8 d' f'4 e'4 | "
                "d'2) r4 | r4 g'8( a' c''4 bes'8 a' | bes'1) |")
    P("bnb", 14, "bes,,1\\pp | ees,2 bes,,2 | g,,2. | ees,2 f,2 | f,2 c,2 | g,,2 c,4 | c,2 d,2 | g,,1 |")
    P("gkr", 14, "<bes d' f'>4\\pp r2. | <bes ees' g'>4 r <bes d' f'> r | <bes d' g'>4 r2 | <bes ees' g'>4 r <c' f' a'> r | "
                 "<c' f' a'>4 r <c' e' g'> r | <bes d' g'>4 r <c' ees' g'> | <c' ees' g'>4 r <d' f' a'> r | <d' g' bes'>1 |")
    P("gkl", 14, "bes,,4\\pp r2. | ees,4 r bes,, r | g,,4 r2 | ees,4 r f, r | f,4 r c, r | g,,4 r c, | c,4 r d, r | g,,1 |", oct=1)
    P("da", 19, "r2. | g1:\\pp | g1: |")

    # ================= A: a' (22–30) — тема у кларнета, подголосок альтов =================
    mok2 = ("r4 d'4( g'4. a'8 | c''2 d''8 ees'') | d''2.( c''8 bes' | a'2 g'4 f'4 e'4) | r4 g'4( bes'4 | "
            "c''4. d''8 f''4 g''4) | f''2~( f''8 e'' d'' c'' | bes'4. a'8 g'4 | g'1~ g'4) |")
    P("cl", 22, mok2.replace("d'4(", "d'4(\\p", 1))
    P("da", 22, "g1:\\pp | a2.: | bes2.:( a4) | f2( g4 a4 c'4) | d'2.: | ees'2( d'4 c'4) | c'2:( d'2:) | "
                "d'2 c'4 | bes1~ bes4 |", trem=True)
    P("bnb", 22, "g,1\\pp | g,2. | g,2. f,4 | e,2 f,4 g,4 c,4 | g,2. | ees,2 bes,,2 | f,1 | g,2 c,4 | g,,1~ g,,4 |")
    P("bn3", 22, "<bes d'>1\\ppp | <a c'>2. | <bes d'>2. <a c'>4 | <a c'>2 <bes d'>4 <c' f'>4 <c' e'>4 | "
                 "<bes d'>2. | <bes ees'>2 <bes d'>2 | <a c'>1 | <bes d'>2 <a c'>4 | <bes d' e'>1~ q4 |")
    P("gz", 22, "g8(\\pp d' g' bes' d''2) | r2. | r1 | r1 r4 | g8( d' g' bes' d''4) | r1 | r1 | r2. | "
                "g8( d' g' a' bes' d'' g''2) |")
    P("fl", 27, "r2 r4 bes''4(\\ppp | a''1 | g''2 f''4 | g''1~ g''4) |")

    # ================= B (31–54) =================
    # (i) плач — ре-фригийский, 5/4 (3+2)
    lament = "d2.(\\mp ees4 d4 | c2 bes,4( c4 d4) | f2.( ees4 d4 | c4 bes, a,2.) |"
    P("fg", 31, lament)
    P("db", 31, lament, trem=True)
    P("bn3", 31, "<f a d'>2.\\pp <g c' ees'>4 <f a d'>4 | <ees g c'>2 <d f bes>4 <ees g c'>4 <f a d'>4 | "
                 "<f a c'>2. <g bes ees'>4 <f bes d'>4 | <ees g c'>4 <d f bes>4 <e a cis'>2. |")
    P("gkr", 31, "a'4(\\pp d'' a' ees'' d'') | g'4( c'' g' f' g') | a'4( f'' a' g' f') | g'4( c'' bes' a'2) |")
    P("bk", 31, "d,4\\pp r r r2 | c,4 r r r2 | f,,4 r r r2 | c,4 r a,,2. |")
    # (ii) хроматические медианты: b — Ges — D — h
    P("ob", 35, "f'2(\\p ges'4 f'4 | ees'2 des'4 bes4) | fis'2(\\< g'4 a'4 | b'1)\\mp |")
    P("bnb", 35, "bes,,1\\pp | ges,,1 | d,1 | b,,1 |")
    P("bn3", 35, "<f bes des'>1\\pp | <ges bes des'>1 | <fis a d'>1 | <fis b d'>1 |")
    P("dp2", 35, "des''1:\\ppp | des''1: | d''1: | d''1: |")
    P("dp1", 35, "f''1:\\ppp | ges''1: | fis''1: | fis''1: |")
    P("db", 35, "r1 | r1 | d1:\\pp | b,1: |")
    # (iii) органный пункт D: D — Es/D — D6 — c/D (подъём к откровению)
    P("da", 39, "a'2.:\\p\\< | bes'2.: | b'2.: | c''2.:\\mf |")
    P("dp1", 39, "fis''2.:\\pp\\< | g''2.: | fis''2.: | g''2.:\\mf |")
    P("dp2", 39, "d''2.:\\pp\\< | ees''2.: | d''2.: | ees''2.:\\mf |")
    P("bnb", 39, "d,2.\\pp\\<~ | d,2.~ | d,2.~ | d,2.\\mp |")
    P("bk", 39, "d,4\\p r r | d,4 r r | d,4 r r | d,4 r d,\\< |")
    P("timp", 39, "d,2.:\\ppp\\< | d,2.: | d,2.: | d,2.:\\mp |")
    P("gkr", 39, "d'16(\\pp fis' a' d'' fis'' a'' d''' a'' fis'' d'' a' fis') | "
                 "ees'16( g' bes' ees'' g'' bes'' ees''' bes'' g'' ees'' bes' g') | "
                 "d'16( fis' b' d'' fis'' b'' d''' b'' fis'' d'' b' fis') | "
                 "ees'16(\\< g' c'' ees'' g'' c''' ees''' c''' g'' ees'' c'' g')\\mf |")
    P("p3", 41, "r2. | sc2.:\\pp\\< |")
    # (iv) откровение: голова темы Мокоши в G-dur
    rev = "r4 d''4(\\f g''4. a''8 | c'''2 d'''8 c''' b''4) | a''2.( g''8 a'' | b''1)\\> |"
    P("dp1", 43, rev, trem=True)
    P("ob", 43, rev)
    P("dp2", 43, "r4 b'4( d''4. fis''8 | e''2 g''8 e'' d''4 | c''2. b'8 c'' | d''1) |", trem=True)
    P("cl", 43, "g'2(\\mf a'4 b'4 | c''2 b'4 a'4) | e'2( fis'4 g'4 | g'1) |")
    P("da", 43, "g'2(\\mf a'4 b'4 | c''2 b'4 a'4 | e'2 fis'4 g'4 | g'1) |", trem=True)
    P("bn1", 43, "<g' b' d''>1\\mf | <g' c'' e''>2 <g' b' d''>2 | <g' c'' e''>2 <fis' a' c''>2 | <fis' b' d''>1\\> |")
    P("bn2", 43, "<b d' g'>1\\mf | <c' e' g'>2 <b d' g'>2 | <a c' e'>2 <a c' d'>2 | <b d' g'>1 |")
    P("bs", 43, "<b d' g'>1:\\mf | <c' e' g'>2: <b d' g'>2: | <a c' e'>2: <a d' fis'>2: | <b d' g'>1:\\> |")
    P("db bb", 43, "g,1\\f | c2 b,2 | a,2 d2 | g,1\\> |")
    P("bk bnb", 43, "g,,1\\f | c,2 b,,2 | a,,2 d,2 | g,,1\\> |")
    P("gkr", 43, "g'16(\\mf b' d'' g'' b'' d''' g''' d''' b'' g'' d'' b' g'4) | "
                 "c''16( e'' g'' c''' e''' c''' g'' e'' b'16( d'' g'' b'' d''' b'' g'' d'') | "
                 "a'16( c'' e'' a'' c''' a'' e'' c'' a'16( d'' fis'' a'' c''' a'' fis'' d'') | <g' b' d'' g''>1 |"
      .replace("b'16( d''", "b'16 d''").replace("a'16( d''", "a'16 d''"))
    P("gkl", 43, "g,,2\\mf d, | c,2 b,, | a,,2 d, | g,,1 |", oct=1)
    P("p5", 43, "g'2\\mf r2 | c''2 b'2 | a'2 r2 | g'1\\> |", instr="bells")
    P("p4", 43, "tr1:\\p | r1 | r1 | tr1:\\pp |")
    P("timp", 43, "g,1:\\mf | r1 | r2 d,2 | g,1:\\> |")
    # (v) плач преображён — кларнет и альты
    lament2 = "bes'2.(\\mp c''4 bes'4 | a'2 g'4( a'4 bes'4) | d''2.( c''4 bes'4 | a'4\\> g' fis'2.)\\pp |"
    P("cl", 47, lament2)
    P("da", 47, lament2.replace("bes'2.(\\mp", "bes2.(\\p").replace("c''4 bes'4 |", "c'4 bes4 |", 1)
      .replace("a'2 g'4( a'4 bes'4)", "a2 g4( a4 bes4)").replace("d''2.( c''4 bes'4", "d'2.( c'4 bes4")
      .replace("a'4\\> g' fis'2.)", "a4\\> g fis2.)").replace("g4( a4", "g4( a4"), trem=True)
    P("bn3", 47, "<d g bes>2.\\pp <ees g c'>4 <d g bes>4 | <c f a>2 <d g bes>4 <c f a>4 <d g bes>4 | "
                 "<d f bes>2. <ees g c'>4 <d f bes>4 | <c ees a>4 <d g bes>4 <d fis a>2. |")
    P("bnb", 47, "g,1~\\pp g,4 | f,2 g,4 f,4 g,4 | bes,,2. c,4 d,4 | d,1~ d,4 |")
    P("fl", 47, "d'''1~\\ppp d'''4 | c'''2. bes''2 | r1 r4 | r1 r4 |")
    # (vi) ретранзиция: голова темы у солистки, педаль D
    P("da", 51, "r4 d'4(\\pp^\"Solo\" g'4. a'8 | c''2 bes'2) | r4 d'4( g'4 a'4 | bes'1) |", trem=True)
    P("bn2", 51, "<bes d' g'>1\\ppp | <a c' f'>2 <bes d' g'>2 | <bes d' g'>2 <a c' d'>2 | <bes d' e'>1 |")
    P("bnb", 51, "d,1\\ppp~ | d,1~ | d,1~ | d,1 |")
    P("gz", 51, "g8(\\pp d' g' bes' d''2) | r1 | d'8( g' a' d'' g''2) | r1 |")
    P("p5", 52, "r2 d''4\\pp r4 | r1 | r2 g'4 r4 |", instr="glock")

    # ================= A' (55–63): тема — эхо в высоких домрах, плач у солистки =================
    P("dp1", 55, MOKOSH.replace("d'4(", "d'4(\\pp^\"come_un'eco\"", 1), oct=1, trem=True)
    P("da", 55, "r2 d'2:(\\p | ees'2 d'4 | d'2 c'4 bes4) | r4 a2( bes4 c'4) | d'2.: | d'2( f'4 ees'4) | "
                "e'2:( g'2:) | f'2 d'4 | d'1~ d'4 |", trem=True)
    P("dp2", 55, "g''1:\\ppp | e''2.: | d''2.: c''4: | bes'2: a'2.: | bes'2.: | d''1: | c''1: | c''2.: | bes'1:~ bes'4: |")
    P("bn2", 55, "<bes d'>1\\ppp | <c' e'>2. | <bes d'>2. <a c'>4 | <bes d'>2 <a d'>4 <g c'>4 <f a>4 | "
                 "<bes d'>2. | <bes d' f'>1 | <c' e' g'>1 | <a c' f'>2 <a d' f'>4 | <bes d' e'>1~ q4 |")
    P("bnb", 55, "g,,1\\ppp~ | g,,2.~ | g,,1~ | g,,1~ g,,4~ | g,,2.~ | g,,1 | c,1 | f,,2 d,4 | g,,1~ g,,4 |")
    P("gz", 55, "<g d'>1\\pp^\"флажолеты\" | r2. | r1 | r1 r4 | <g d'>2. | r1 | r1 | r2. | <g d' g'>1~ q4 |")
    P("p5", 55, "g'4\\ppp r2. | r2. | r1 | r1 r4 | d''4 r2 | r1 | r1 | r2. | g'4 r1 |", instr="glock")

    # ================= переход (64–76): нисхождение в глубины =================
    P("cl", 64, "r4 d'4(\\pp g'4. a'8 | c''2 bes'4 a'4) | r2. |")
    P("fg", 66, "r4 g4(\\pp c'4 | d'2 c'4 bes4) | r1 |")
    P("db", 68, "r4 d4(\\pp g4. a8 | c'2 bes4 a4) | r2. | r1 | r1 |", trem=True)
    P("bn2", 64, "<bes d' g'>1\\ppp | <a d' f'>1 | <g c' ees'>2. | <bes d' g'>1 | <c' ees' g'>1 | <bes d' g'>1 | "
                 "<aes c' f'>2. | <bes d' g'>2 <a c' f'>2 | <b e'>1 |")
    P("bnb", 64, "g,1\\pp | f,1 | ees,2. | d,1 | c,1 | bes,,1 | aes,,2. | g,,2 f,,2 | e,,1~ |")
    P("bk", 64, "g,,4\\pp r2. | f,,4 r2. | ees,4 r2 | d,4 r2. | c,4 r2. | bes,,4 r2. | aes,,4 r2 | g,,4 r f,, r | e,,1 |")
    P("gz", 64, "g8(\\pp d' g' bes' d''2) | r1 | r2. | g8( d' g' a' d''2) | r1 | r1 | r2. | r1 | r1 |")
    # 73–76: голова Мокоши превращается в формулу Велеса
    P("bnb", 73, "e,,1~\\ppp | e,,1~ | e,,1~ | e,,1 |")
    P("bk", 73, "e,,1\\ppp | r1 | e,,1 | r1 |")
    P("timp", 73, "e,1:\\ppp | r1 | e,1:\\ppp\\< | e,2:\\pp r2 |")
    P("db fg", 73, "r4 e4(\\pp f4. a8 | b2 c'2) | r4 b2.~( | b2) r2 |")
    P("p2", 76, "tt1\\ppp |")
    P("bn3", 73, "<b e'>1\\ppp | <a e'>2 <a f'>2 | <b e'>1~ | <b e'>2 r2 |")
    return mv
