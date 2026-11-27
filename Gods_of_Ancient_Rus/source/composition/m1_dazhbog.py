"""
I. ДАЖЬБОГ — «Солнечный гимн».  Maestoso luminoso.  D-dur (миксолидийская окраска)

Форма: сонатная.
  Вступление       т. 1–12   «рассвет»: зов флейты, скрытое зерно Перуна в басах (т. 5–6)
  Главная партия   т. 13–31  гимн Дажьбога (2 проведения; второе — в теноровом регистре
                             с дискантом домр и модуляцией в A)
  Связующая        т. 32–37  имитации зерна D–E–G–A, педаль E
  Побочная партия  т. 38–59  6/8, A-dur с лидийским dis; пастораль гобоя → домры-альты + флейта
  Заключительная   т. 60–63
  Разработка       т. 64–87  F-dur; канон в B; «тень» — мотив Перуна в d-moll и ответ света;
                             e-moll; секвенция; доминантовый органный пункт
  Реприза          т. 88–106 гимн, переосмысленный гармонически (B–C–D), с подголоском-побочной;
                             побочная в D поверх увеличенного начала главной
  Кода             т. 107–118 плагальный «зенит»; превращение в импульс 7/8 (подготовка Стрибога)
"""
from source.composition.notation import Movement


def build():
    mv = Movement(1, "Дажьбог", "Солнечный гимн", key_fifths=2)
    P = mv.put
    mv.meter("4/4", 37)      # 1–37
    mv.meter("6/8", 26)      # 38–63
    mv.meter("4/4", 33)      # 64–96
    mv.meter("6/8", 10)      # 97–106
    mv.meter("4/4", 6)       # 107–112
    mv.meter("7/8", 6)       # 113–118

    # ---------------- темпы, знаки ----------------
    mv.tempo(1, 63, "Maestoso luminoso. Sostenuto")
    mv.tempo(13, 84, "Maestoso")
    mv.ramp(36, 38, 84, 72, "poco rit.")
    mv.tempo(38, 87, "Pastorale, con moto", referent=1.5)
    mv.ramp(58, 60, 87, 78, "allarg.")
    mv.tempo(60, 84, "a tempo", referent=1.5)
    mv.ramp(62, 64, 84, 74, "rit.")
    mv.tempo(64, 92, "Poco animato")
    mv.ramp(86, 88, 92, 80, "allargando")
    mv.tempo(88, 84, "Maestoso, Tempo I")
    mv.tempo(97, 87, "Pastorale", referent=1.5)
    mv.ramp(104, 107, 87, 72, "rit.")
    mv.tempo(107, 72, "Largamente")
    mv.ramp(111, 113, 72, 120, "accelerando")
    mv.tempo(113, 126, "Allegro (attacca)")
    for b, l in [(13, "1"), (22, "2"), (32, "3"), (38, "4"), (50, "5"), (60, "6"), (64, "7"),
                 (72, "8"), (80, "9"), (88, "10"), (97, "11"), (107, "12"), (113, "13")]:
        mv.mark(b, l)
    mv.key(38, 3)    # A-dur
    mv.key(64, -1)   # F / d — разработка
    mv.key(76, 1)    # e-moll / G
    mv.key(88, 2)    # D-dur

    # ================= ВСТУПЛЕНИЕ (1–12) =================
    P("bnb", 1, "<d, a,>1\\ppp~ | q1~ | q1~ | q1 | <d, a,>1\\pp~ | q1 | <d, a,>1~ | q1 | "
                "<d, a,>1\\p~ | q1~ | q1~ | q1\\< |")
    P("timp", 1, "d,1:\\ppp\\> | d,2:\\! r2 | r1 | r1 | d,1:\\pp | r1 | r1 | r1 | r1 | r1 | "
                 "a,1:\\pp\\< | d,2:\\mp r2 |")
    P("gz", 1, "r2 <a' e''>2\\p^\"laissez_vibrer\" | <d' a'>1 | r1 | r2 <g' d''>2 | <a' e''>1 | r1 | "
               "r1 | r1 | <d' a' e''>1 | r1 | r1 | r1 |")
    # зов флейты — «издалека», свободно
    P("fl", 1, "r1 | r2 r8 d''8(\\p^\"lontano,_rubato\" e'' g'' | a''2.~ a''8) g''16( e'' | "
               "d''4.) e''8( g''4-- e''8 d'' | b'2) a'2~ | a'2 r2 | r1 | r1 | r1 | r1 | r1 | r1 |")
    # скрытое зерно будущей темы Перуна: D–E–G–A–D в глубине
    P("db", 1, "r1 | r1 | r1 | r1 | d4-.\\ppp^\"misterioso\" e-. g-. a-. | d'2-- r2 | r1 | r1 | "
               "r1 | r1 | r1 | r1 |")
    P("bk", 1, "r1 | r1 | r1 | r1 | d,4-.\\ppp e,-. g,-. a,-. | d2-- r2 | r1 | r1 | r1 | r1 | r1 | r1 |")
    # ответ гобоя: миксолидийское c
    P("ob", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r4 g'4(\\p a' c'' | b'2. a'8 g' | a'1) | r1 | r1 | r1 |")
    P("bn1", 1, "r1 | r1 | r1 | r1 | r1 | r1 | <c' e' g'>1\\pp | <b d' g'>1 | <a d' fis'>1 | "
                "<b d' fis'>1 | <c' e' g'>1\\< | <b d' g'>2 <c' e' g'>4 <b d' g'>\\mp |")
    P("bn2", 1, "r1 | r1 | r1 | r1 | r1 | r1 | <g c'>1\\pp | <g b>1 | <fis a>1 | <fis b>1 | "
                "<g c'>1\\< | <g b>1\\mp |")
    P("fg", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | a1\\pp( | b1) | c'1( | b2 a2) |")
    # восход: тремоло-слои домр
    P("dp2", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | a''1:\\pp\\< | b''1: | c'''1: | b''2: a''2:\\mp |")
    P("dp1", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | fis'''1:\\pp\\< | e'''1: | d'''1:\\mp |")
    # альты предвещают начало гимна (над C/D и G/D — миксолидийская «дымка»)
    P("da", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | d'2:\\p e'4 g' | a'1: |")
    P("gkr", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | "
                "d'16(\\pp a' e'' fis'' a''8) r8 d'16( a' e'' fis'' a''4) | "
                "d'16( b fis' a' d''8) r8 d'16( fis' b' d'' fis''4) | "
                "c'16(\\< g' e'' g'' c'''8) r8 c'16( e' g' c'' e''4) | "
                "b16( d' g' b' d''8) r8 c'16( e' g' c'' e''4)\\mp |")
    P("gkl", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | d,2\\pp a, | d,2 a, | d,2 g, | d,1 |")
    P("p5", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r2 r4 a'4\\pp |", instr="bells")
    P("p4", 1, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | tr1:\\ppp | r1 | r1 | r1 |")

    # ================= ГЛАВНАЯ ПАРТИЯ, 1-е проведение (13–21) =================
    theme1 = ("d''2:\\mf^\"cantabile,_largo_il_suono\" e''4( g'') | a''2.:( b''8 a'') | g''4( e'' a'' c''') | "
              "b''2: a''2: | d'''2: c'''4( a'') | b''4( g''8 a'' b''4 d''') | e'''2.:( d'''8 b'') | "
              "a''4( g'' fis'' e'') | d''1: |")
    P("dp1 dp2", 13, theme1)
    P("bn1", 13, "<fis' a'>2\\p <g' b'>2 | <fis' a'>1 | <e' g'>2 <e' a'>2 | <d' g'>2 <d' fis'>2 | "
                 "<d' fis'>2 <e' g'>2 | <d' g'>1 | <e' g'>2. <d' g'>4 | <d' g'>4 <e' g'> <d' fis'> <cis' e'> | "
                 "<d' g'>2 <d' fis'>2 |")
    bass1 = "d2 d | fis,1 | c2 a, | g,2 fis, | b,2 a, | g,1 | c2. b,4 | g,4 e, fis, a, | d1 |"
    P("bb", 13, bass1, dyn="mp")
    P("bk", 13, "d,1\\mp | fis,,1 | c,2 a,, | g,,2 fis,, | b,,2 a,, | g,,1 | c,2. b,,4 | g,,4 e,, fis,, a,, | d,1 |")
    P("bnb", 13, "<d, a,>1\\p | fis,1 | c,2 a,, | g,,2 fis,, | b,,2 a,, | g,,1 | c,2. b,,4 | g,,4 e,, fis,, a,, | d,1 |")
    P("da", 13, "r1 | r1 | r1 | r1 | fis'2:\\mp( e'2:) | d'4( e' g' fis') | g'2.:( fis'8 g') | "
                "e'4( e' d' cis') | d'1: |")
    P("gz", 13, "r1 | r1 | r1 | r2 r8 d'8(\\mp fis' a' | d''2) r2 | r1 | r1 | r2 r8 a8( cis' e' | <d' a' d''>1) |")
    P("timp", 13, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r2 r4 a,4\\p | d,1:\\> |")

    # ================= ГЛАВНАЯ, 2-е проведение (22–31): тема в теноре, дискант домр =================
    theme2 = ("d'2\\mf e'4( g') | a'2~ a'8( b' a' g') | e'4( g' a' c'') | b'2 a'4( g') | "
              "d''2 c''4( a') | b'4( g'8 a' b'4 d'') | e''2 fis''4( e'') | d''4( b'8 a' b'4 cis'') | "
              "d''2( cis''4 b') | a'1 |")
    P("da", 22, theme2, trem=True)
    P("bn1", 22, theme2.replace("\\mf", "\\mp"))
    P("cl", 22, theme2, trem=False)
    descant = ("a''2:\\mp( g''2:) | fis''1: | g''2:( e''2:) | d''2:( fis''2:) | fis''2:( e''2:) | "
               "g''2.:( b''4) | b''2:( a''2:) | fis''4( g''2 e''4) | fis''2:( gis''2:) | cis'''1:\\mf |")
    P("dp1", 22, descant)
    P("dp2", 22, "fis''2:\\mp( e''2:) | d''1: | e''2:( c''2:) | b'2:( d''2:) | d''2:( c''2:) | "
                "d''2.:( g''4) | g''2:( fis''2:) | d''4( d''2 cis''4) | d''2:( d''2:) | a''1:\\mf |")
    P("ob", 22, "r1 | r1 | r1 | r1 | fis''2\\p( e''2) | g''2.( b''4) | b''2( a''2) | fis''4( g''2 e''4) | "
                "fis''2( gis''2\\<) | cis'''1\\mf |")
    P("bs", 22, "<a d' fis'>4--\\mp q <b d' e'>-- q | <a d' fis'>4-- q q q | <c' e' g'>4-- q <a c' e'>-- q | "
                "<b d' g'>4-- q <a d' fis'>-- q | <b d' fis'>4-- q <a c' e'>-- q | <b d' g'>4-- q q q | "
                "<b e' g'>4-- q <a d' fis'>-- q | <a d' fis'>4-- <b d' g'>-- q <a cis' e'>-- | "
                "<b d' fis'>4-- q <b d' gis'>-- q | <a cis' e'>4--\\mf q q q |")
    P("bb", 22, "d2 d | fis,1 | c2 a, | g,2 fis, | b,2 a, | g,2 g, | e,2 fis, | d4 d g, a, | b,2 e,2 | a,1 |",
      dyn="mf", arts_add=["ten"])
    P("bk", 22, "d,1\\mf | fis,,1 | c,2 a,, | g,,2 fis,, | b,,2 a,, | g,,1 | e,,2 fis,, | d,4 d, g,, a,, | "
                "b,,2 e,,2 | a,,1 |")
    P("bnb", 22, "d,1\\mp | fis,1 | c,2 a,, | g,,2 fis,, | b,,2 a,, | g,,1 | e,,2 fis,, | d,2 g,,4 a,, | "
                 "b,,2 e,,2 | a,,1 |")
    P("gz", 22, "r1 | r1 | r1 | r2 r8 g'8(\\mp b' d'' | g''2) r2 | r1 | r1 | r1 | r2 r8 e'8( gis' b' | "
                "<a' cis'' e''>1) |")
    P("timp", 22, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r2 e,2:\\p\\< | a,1:\\mf |")
    P("p4", 22, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | tr2\\mp r2 |")

    # ================= СВЯЗУЮЩАЯ (32–37): зерно в A, педаль E =================
    P("fl", 32, "e''4(\\p fis'' a'' b'') | a''2 r2 | r1 | r1 | r2 b''4( a'' | gis''2 fis''4 e'') |")
    P("cl", 32, "r2 a'4(\\p b' | d''4 e'' d''2) | r1 | r2 cis''4( d'' | e''1~ | e''2) r2 |")
    P("da", 32, "r1 | r2 e'4(\\p fis' | a'4 b' a'2) | fis'4( e' d'2) | r1 | r1 |")
    P("ob", 32, "r1 | r1 | r1 | r1 | r2 e'2(\\pp | cis''2. b'4) |")
    P("bn1", 32, "<cis' e' a'>1\\p | <cis' fis' a'>1 | <d' fis' a'>1 | <d' fis' a'>1 | "
                 "<d' e' a'>1\\> | <d' e' gis'>1\\pp |")
    P("bn2", 32, "<a e'>1\\p | <a cis'>1 | <a d'>1 | <a cis'>2 <b d'>2 | <b d'>1 | <b d'>1 |")
    P("bnb", 32, "a,,1\\p | fis,,1 | d,1 | b,,1 | e,1~\\pp | e,1 |")
    P("bk", 32, "a,,1\\mp | fis,,1 | d,1 | b,,1 | e,,1\\pp | r1 |")
    P("db", 32, "r1 | r1 | r1 | r1 | e2:\\pp e2: | e1: |")
    P("gz", 32, "r1 | r2 r8 fis'8(\\p a' cis'' | fis''2) r2 | r1 | r1 | r2 r8 b8( e' gis' |")

    # ================= ПОБОЧНАЯ ПАРТИЯ (38–59), 6/8 =================
    side = ("e'4.(\\p^\"dolce,_pastorale\" cis''4 b'8 | a'4 b'8 cis''4 e''8 | dis''4. cis''4 b'8 | b'4.~ b'4) r8 | "
            "cis''4( e''8 fis''4 e''8 | cis''8 b' a' b'4 gis'8 | a'4.~ a'4) r8 | "
            "e''4(\\< fis''8 gis''4 a''8 | b''4.\\mp a''4 fis''8 | e''4 cis''8 d''4 fis''8 | "
            "e''4.\\> d''8 cis'' b' | a'4.~ a'4)\\p r8 |")
    P("ob", 38, side)
    # гусли: журчащие арпеджио
    P("gz", 38, "a8\\pp( cis' e' a' e' cis') | a8( cis' e' fis' cis' a) | b8( fis' b' fis'' b' fis') | "
                "b8( e' gis' b' gis' e') | cis'8( e' a' d' fis' a') | d'8( fis' a' e' gis' b') | "
                "a8( cis' e' a' e' cis') | cis'8( e' gis' a cis' e') | d'8( fis' a' b d' fis') | "
                "cis'8( e' a' d' fis' a') | e'8( a' cis'' e' gis' b') | a8( cis' e' a'4.) |")
    P("bs", 38, "<a cis' e'>8-.\\pp r <a cis' e'>-. r4 <a cis' e'>8-. | <a cis' e'>8-. r q-. <a cis' fis'>-. r q-. | "
                "<b dis' fis'>8-. r q-. r4 q8-. | <b e' gis'>8-. r q-. <b d' gis'>-. r q-. | "
                "<a cis' e'>8-. r q-. <a d' fis'>-. r q-. | <b d' fis'>8-. r q-. <b d' e'>-. r q-. | "
                "<a cis' e'>8-. r q-. q-. r q-. | <cis' e' gis'>8-. r q-. <a cis' e'>-. r q-. | "
                "<a d' fis'>8-. r q-. <b d' fis'>-. r q-. | <a cis' e'>8-. r q-. <a d' fis'>-. r q-. | "
                "<a cis' e'>8-. r q-. <b d' e'>-. r q-. | <a cis' e'>8-. r r r4. |")
    P("db", 38, "a2.:\\pp | fis2.: | b,2.: | e2.: | cis2.: | b,4.: e4.: | a2.: | cis2.: | d4.: b,4.: | "
                "cis4.: d4.: | e2.: | a,2.: |")
    P("bk", 38, "a,,4.\\pp r4. | fis,,4. r4. | b,,4. r4. | e,,4. r4. | cis,4. r4. | b,,4. e,,4. | a,,4. r4. | "
                "cis,4. r4. | d,4. b,,4. | cis,4. d,4. | e,,4. r4. | a,,4. r4. |")
    P("fg", 38, "r2. | r2. | r2. | r2. | r2. | r2. | r2. | cis'4.(\\pp e'4.) | fis'4.( d'4.) | e'4.( fis'4.) | "
                "e'4.( d'4.) | cis'2.) |")
    P("p4", 38, "tr8\\ppp r r r4. | r2. | r2. | r2. | tr8 r r r4. | r2. | r2. | r2. | r2. | r2. | r2. | r2. |")

    side2 = ("e'4.(\\mp cis''4 b'8 | a'4 b'8 cis''4 e''8 | d''4. cis''4 a'8 | b'4.~ b'4) r8 | "
             "cis''4(\\< e''8 fis''4 a''8 | gis''8\\mf fis'' e'' fis''4 d''8 | e''4.~ e''4) r8 |")
    P("da", 50, side2, trem=True)
    P("cl", 50, side2, oct=-1)
    P("fl", 50, "r4. a''4(\\p gis''8 | fis''4. e''4 cis''8 | fis''4. e''8 d'' cis'' | d''4. e''4 fis''8 | "
                "e''4. a''4 cis'''8 | b''4. a''8 gis'' fis'' | gis''4. b''4) r8 |")
    P("bs", 50, "<a cis' e'>8-.\\p r q-. r4 q8-. | <a cis' fis'>8-. r q-. q-. r q-. | <a d' fis'>8-. r q-. <a cis' e'>-. r q-. | "
                "<b d' e'>8-. r q-. <b e' gis'>-. r q-. | <a cis' e'>8-. r q-. <a d' fis'>-. r q-. | "
                "<b e' gis'>8-. r q-. <a b d'>-. r q-. | <b e' gis'>8-. r q-. q-. r r |")
    P("bb", 50, "a,4.\\p r4. | fis,4. r4. | d4. a,4. | e,4. e,4. | a,4. d4. | e4. b,4. | e,4. r4. |")
    P("bk", 50, "a,,4.\\p r4. | fis,,4. r4. | d,4. a,,4. | e,,4. e,,4. | a,,4. d,4. | e,4. b,,4. | e,,4. r4. |")
    P("gz", 50, "r2. | r2. | r2. | r4. e'8(\\p gis' b' | e''4.) r4. | r2. | r4. b8( e' gis' |")
    # светлый «уход в сторону»: F — G — A (♭VI–♭VII–I)
    turn = "a'4.(\\p c''4 f''8 | e''4. d''4 b'8 | cis''4.~ cis''4) r8 |"
    P("ob bn1", 57, turn)
    P("bn2", 57, "<f a>2.\\pp | <g b>2. | <e a>2. |")
    P("bnb", 57, "f,2.\\pp | g,2. | a,,2. |")
    P("dp2", 57, "c''2.:\\pp | d''2.: | e''2.: |")
    P("dp1", 57, "f''2.:\\pp | g''2.: | a''2.: |")
    P("gkr", 57, "f'16(\\pp a' c'' f'' a'' c''' a'' f'' c'' a' f' c') | g'16( b' d'' g'' b'' d''' b'' g'' d'' b' g' d') | "
                 "a'16( cis'' e'' a'' cis''' e''' cis''' a'' e'' cis'' a' e') |")
    # заключительная: зерно в пентатонике у альтов, колокольчики
    P("da", 60, "a4(\\p b8 d'4 e'8 | e'4.~ e'4) r8 | fis'4( e'8 d'4 b8 | a4.~ a4) r8 |", trem=True)
    P("gz", 60, "a'8\\pp( cis'' e'' a'' e'' cis'') | a'8( cis'' e'' a''4.) | fis'8( a' d'' fis'' d'' a') | "
                "e'8( a' cis'' e''4.) |")
    P("p5", 60, "r2. | e'4.\\pp r4. | r2. | a4. r4. |", instr="glock")
    P("bnb", 60, "a,,2.\\pp~ | q2. | d,2. | a,,2. |")
    P("fl", 60, "r2. | r4. e'''8(\\pp cis''' b'' | a''2.~ | a''4.) r4. |")

    # ================= РАЗРАБОТКА (64–87) =================
    # 64–67: F-dur; голова гимна в басах; шестая побочной у флейты и гобоя
    P("bb", 64, "f2\\mf g4( bes) | c'1 | d'2( c'4 a) | bes1 |")
    P("db", 64, "f2:\\mf g4( bes) | c'1: | d'2:( c'4 a) | bes1: |")
    P("bk", 64, "f,1\\mf | f,1 | d,2 f,2 | bes,,1 |")
    P("bn1", 64, "<a c' f'>1\\mp | <a c' f'>2 <g c' e'>2 | <a d' f'>2 <a c' f'>2 | <bes d' f'>1 |")
    P("bn3", 64, "<f, c>1\\p | <f, c>1 | <d a>2 <f c'>2 | <bes, f>1 |")
    P("fl ob", 64, "r2 c''4.(\\mp a''8 | g''2) r2 | r2 d''4.( bes''8 | a''2) r2 |")
    P("gkr", 64, "r8 f'8(\\p a' c'' f''2) | r1 | r8 d'8( f' a' d''2) | r8 d'8( f' bes' d''2) |")
    P("timp", 64, "f,2\\mp r2 | r1 | d,2 r2 | r1 |")
    # 68–71: канон на голову гимна (B → g → Es → c → d)
    P("da", 68, "bes2\\mp c'4( ees') | f'2. g'8( f') | ees'4( c' f' bes') | g'2( f'2) |", trem=True)
    P("dp2", 68, "r2 f'2:\\mp | g'4( bes') c''2:~ | c''4 d''8( c'') bes'4( g') | c''4( ees'') d''2:\\mf |")
    P("dp1", 70, "g''2:\\mp\\< a''2: | g''2: f''2:\\mf |")
    P("bn1", 68, "<bes d' f'>1\\p | <bes d' g'>1 | <bes ees' g'>2 <a c' f'>2 | <g c' ees'>2 <a d' f'>2 |")
    P("bb", 68, "bes,1\\mp | g,1 | ees2 f2 | c2 d2 |")
    P("bk", 68, "bes,,1\\mp | g,,1 | ees,2 f,2 | c,2 d,2 |")
    P("bnb", 68, "bes,,1\\p | g,,1 | ees,2 f,2 | c,2 d,2\\< |")
    P("timp", 70, "r1 | r2 d,2:\\p\\< |")
    # 72–75: тень — зерно Перуна в d-moll (суровое унисонное «предзнаменование») и ответ света
    perun_seed = "d4->\\f e-> g-> a-> | d'2-> r2 |"
    P("db bb fg", 72, perun_seed)
    P("bk", 72, "d,4->\\f e,-> g,-> a,-> | d2-> r2 |")
    P("bnb", 72, "d,4->\\f e,-> g,-> a,-> | d2-> r2 |")
    P("timp", 72, "d,4->\\f r r a,-> | d,2:\\f r2 |")
    P("p2", 72, "r1 | bd2\\mf r2 |")
    P("bn1 bn2", 73, "r2 <c'' e'' g''>2\\mf |")
    P("db bb fg", 74, "d4->\\mf e-> g-> a-> | c'2-> g2 |")
    P("bk", 74, "d,4->\\mf e,-> g,-> a,-> | c2 g,2 |")
    P("fl ob", 74, "r2 a''4(\\mf g'' | e''2 d''2) |")
    P("dp1 dp2", 74, "r2 r4 e''4:\\mp | e''2: d''2: |")
    P("bn1", 75, "<c' e' g'>2\\mp <b d' g'>2 |")
    P("gz", 74, "r2 r8 a'8(\\mf c'' e'' | g''2) r2 |")
    # 76–79: e-moll → h-moll → G: голова гимна (эолийская) + побочная у гобоя
    P("dp1", 76, "e''2:\\mp fis''4( a'') | b''1: | d'''2: cis'''4( a'') | b''1: |")
    P("ob", 76, "r4 b'2(\\p g''4 | fis''2 e''2) | r4 fis'2( d''4 | cis''2 d''2) |")
    P("da", 76, "g'1:\\p | g'2: a'2: | fis'1: | g'2: fis'2: |")
    P("bb", 76, "e,1\\p | c2 a,2 | b,1 | g,2 a,2 |")
    P("bk", 76, "e,,1\\p | c,2 a,,2 | b,,1 | g,,2 a,,2 |")
    P("bn3", 76, "<e b>1\\pp | <c g>2 <a, e>2 | <b, fis>1 | <g, d>2 <a, e>2 |")
    P("gz", 76, "e'8(\\p g' b' e'' g''2) | r1 | b8( d' fis' b' d''2) | r1 |")
    # 80–83: секвенция — fis → G (нарастание)
    P("cl", 80, "fis''2\\mf gis''4( b'') | cis'''2( b''4 a'') |")
    P("dp2", 80, "fis''2:\\mf gis''4( b'') | cis'''2:( b''4 a'') |")
    P("ob", 82, "g''2\\mf a''4( c''') | d'''2( c'''4 b'') |")
    P("dp1", 82, "g''2:\\mf a''4( c''') | d'''2:( c'''4 b'') |")
    P("da", 80, "a'2:\\mp b'2: | cis''2: e''2: | b'2:\\mf c''2: | d''2: e''2: |")
    P("bs", 80, "<a cis' fis'>4--\\mf q q q | <a cis' fis'>4-- q <b e' gis'>-- q | <b d' g'>4-- q q q | "
                "<b d' g'>4-- q <cis' e' a'>--\\f q |")
    P("bb", 80, "fis,2\\mf fis, | fis,2 e, | g,2 g, | g,2 a,2 |", arts_add=["ten"])
    P("bk", 80, "fis,,1\\mf | fis,,2 e,, | g,,1 | g,,2 a,,2 |")
    P("bnb", 80, "fis,,1\\mp | fis,,2 e,, | g,,1 | g,,2 a,,2 |")
    P("timp", 82, "r1 | r2 a,4\\mf a, |")
    # 84–87: органный пункт на A, нисходящие имитации хвоста гимна → подъём
    P("dp1", 84, "a''4(\\mf g'' fis'' e'') | d''2 r2 | r1 | r1 |")
    P("cl", 84, "r1 | r2 a'4(\\mp g' | fis' e' d'2) | r1 |")
    P("da", 84, "r1 | r1 | r2 e'4(\\p d' | cis'2 b2) |", trem=True)
    P("fl ob", 86, "r2 e''4(\\mp\\< fis'' | g''4 a'' b'' cis''') |")
    P("bn1", 84, "<e' a'>1\\mp | <e' g' a'>1 | <e' g' cis''>1\\p\\< | <e' g' cis''>1 |")
    P("bn2", 84, "<a cis'>1\\mp | <a cis'>1 | <a cis'>1\\p\\< | <g a cis'>1 |")
    P("bnb", 84, "a,,1\\mp~ | q1~ | q1~\\< | q1 |")
    P("bk", 84, "a,,1\\mp | a,,1 | a,,1 | a,,4 a,, a,, a,,\\< |")
    P("timp", 84, "a,1:\\pp~ | a,1: | a,1:\\< | a,1: |")
    P("bs", 86, "<a cis' e'>1:\\p\\< | <a cis' g'>1: |")
    P("p3", 86, "r1 | sc1:\\pp\\< |")

    # ================= РЕПРИЗА (88–96): гимн в новом гармоническом освещении =================
    theme3 = ("d''2\\f e''4( g'') | a''2.( b''8 a'') | g''4( e'' a'' c''') | b''2( a''2) | "
              "d'''2( c'''4 a'') | b''4( g''8 a'' b''4 d''') | e'''2.( d'''8 b'') | a''4( g'' fis'' e'') | d''1 |")
    P("dp1 dp2", 88, theme3, trem=True)
    P("ob cl", 88, theme3)
    P("fl", 88, "d'''2\\f e'''4( g''') | a'''2.( b'''8 a''') | g'''4( e''' a''' c'''') | b'''2( a'''2) | "
                "d'''2( c'''4 a'') | b''4( g''8 a'' b''4 d''') | e'''2.( d'''8 b'') | a''4( g'' fis'' e'') | d''1 |")
    counter = ("a2(\\mf b2) | cis'2( d'2) | e'2( f'2) | g'2( fis'2) | f'2( e'2) | d'2( b2) | "
               "c'2( d'2) | e'4( c' d' cis') | d'1 |")
    P("da", 88, counter, trem=True)
    P("fg", 88, counter, oct=-1)
    P("bn1", 88, "<fis' a'>2\\mf <g' b'>2 | <fis' a'>2 <fis' b'>2 | <e' g'>2 <f' a'>2 | <d' g'>2 <d' fis'>2 | "
                 "<d' f'>2 <e' g'>2 | <d' g'>2 <e' g'>2 | <e' g'>2. <d' g'>4 | <e' a'>4 <e' g'> <d' fis'> <cis' e'> | "
                 "<d' fis' a'>1 |")
    P("bn2", 88, "<a d'>2\\mf <b d'>2 | <a cis'>2 <b d'>2 | <c' e'>2 <c' f'>2 | <b d'>2 <a d'>2 | "
                 "<bes d'>2 <c' e'>2 | <b d'>2 <b e'>2 | <c' e'>2. <b d'>4 | <c' e'>4 <b e'> <a d'> <a cis'> | <a d'>1 |")
    bass3 = "d2 d | fis,2 b, | c2 f, | g,2 a, | bes,2 c | g,2 e, | c2 b, | a,4 a, fis, a, | d1 |"
    P("bb", 88, bass3, dyn="f", arts_add=["ten"])
    P("db", 88, bass3, dyn="f")
    P("bk", 88, "d,1\\f | fis,,2 b,, | c,2 f,, | g,,2 a,, | bes,,2 c, | g,,2 e,, | c,2 b,, | a,,4 a,, fis,, a,, | d,1 |")
    P("bnb", 88, "d,1\\mf | fis,,2 b,, | c,2 f,, | g,,2 a,, | bes,,2 c, | g,,2 e,, | c,2 b,, | a,,2 fis,,4 a,, | d,1 |")
    P("bs", 88, "<a d' fis'>2:\\mf <b d' g'>2: | <a cis' fis'>2: <b d' fis'>2: | <c' e' g'>2: <a c' f'>2: | "
                "<b d' g'>2: <a d' fis'>2: | <bes d' f'>2: <c' e' g'>2: | <b d' g'>2: <b e' g'>2: | "
                "<c' e' g'>2.: <b d' g'>4 | <c' e' a'>4 <b e' g'> <a d' fis'> <a cis' e'> | <a d' fis'>1: |")
    P("ba", 88, "<d a>2\\mf <d b>2 | <cis a>2 <d b>2 | <e c'>2 <f c'>2 | <d b>2 <d a>2 | "
                "<d bes>2 <e c'>2 | <d b>2 <e b>2 | <e c'>2. <d b>4 | <e a>4 <e b> <d a> <e a> | <d a>1 |", oct=1)
    P("gkr", 88, "d''8(\\mf fis'' a'' d''' a'' fis'' d'' a') | fis'8( a' cis'' fis'' b' d'' fis'' b'') | "
                 "c''8( e'' g'' c''' f'' a'' c''' f''') | g'8( b' d'' g'' fis' a' d'' fis'') | "
                 "bes'8( d'' f'' bes'' c'' e'' g'' c''') | g'8( b' d'' g'' e'' g'' b'' e''') | "
                 "c''8( e'' g'' c''' b' d'' g'' b'') | a'8( c'' e'' a'' a' cis'' e'' a'') | <d'' fis'' a'' d'''>1 |")
    P("gkl", 88, "d,2\\mf a, | fis,2 b, | c2 f, | g,2 a, | bes,2 c | g,2 e, | c2 b, | a,2 a, | d,1 |")
    P("p5", 88, "d''2\\mf r2 | r1 | r1 | r1 | bes'2 r2 | r1 | r1 | r1 | d''1 |", instr="bells")
    P("timp", 88, "d,2\\f r2 | r1 | r1 | r2 a,2 | r1 | r1 | r1 | a,4 a, r a, | d,1: |")
    P("p3", 88, "sc2->\\mf r2 | r1 | r1 | r1 | sc1:\\p\\< | r1 | r1 | r1 | cy2\\mf r2 |")
    P("gz", 88, "r1 | r1 | r1 | r1 | r1 | r1 | r1 | r1 | <d' fis' a' d''>1\\f |")

    # ================= РЕПРИЗА побочной (97–106), D, 6/8, поверх увеличенной головы гимна ======
    side3 = ("a'4.(\\mp cis''4 b'8 | d''4 e''8 fis''4 a''8 | gis''4. fis''4 e''8 | e''4.~ e''4) r8 | "
             "a''4(\\< b''8 cis'''4 d'''8 | e'''4.\\mf d'''4 b''8 | a''4 fis''8 g''4 b''8 | a''4.\\> g''8 fis'' e'' | "
             "d''4.~ d''4.~\\p | d''4. r4. |").replace("a'4.(\\mp cis''4 b'8", "a'4.(\\mp fis''4 e''8")
    P("fl", 97, side3)
    P("dp1", 97, side3, trem=True)
    head_aug = "d'2.\\mp | e'4. g'4. | a'2.~ | a'4. b'4. | a'2. | g'4. e'4. | d'4. e'4. | e'4. cis'4. | d'2.~ | d'4. r4. |"
    P("da", 97, head_aug, trem=True)
    P("fg", 97, "d2.\\mp | e4.( g4.) | a2.~ | a4. r4. | a2. | g4.( e4.) | d4.( e4.) | e4.( cis4.) | d2.~ | d4. r4. |")
    P("gz", 97, "d'8\\p( fis' a' d'' a' fis') | e'8( g' b' e'' b' g') | a8( cis' e' a' e' cis') | a8( cis' e' a'4.) | "
                "a8( cis' e' a' e' cis') | e'8( g' b' e'' b' g') | d'8( fis' a' e' g' b') | a8( cis' e' g' e' cis') | "
                "d'8( fis' a' d''4.) | r2. |")
    P("bs", 97, "<a d' fis'>8-.\\p r q-. r4 q8-. | <b e' g'>8-. r q-. q-. r q-. | <cis' e' gis'>8-. r q-. q-. r q-. | "
                "<a cis' e'>8-. r q-. q-. r q-. | <a cis' e'>8-. r q-. q-. r q-. | <b e' g'>8-. r q-. q-. r q-. | "
                "<a d' fis'>8-. r q-. <b e' g'>-. r q-. | <a cis' g'>8-. r q-. q-. r q-. | <a d' fis'>8-. r r r4. | r2. |")
    P("bk", 97, "d,4.\\p r4. | e,,4. r4. | a,,4. r4. | a,,4. r4. | a,,4. r4. | e,,4. r4. | d,4. e,,4. | a,,4. r4. | "
                "d,2.~ | d,4. r4. |")
    P("bnb", 97, "d,2.\\pp | e,2. | a,,2.~ | a,,2. | a,,2. | e,2. | d,4. e,4. | a,,2. | d,2.~ | d,4. r4. |")

    # ================= КОДА (107–118) =================
    coda_m = "d''2\\p e''4( g'') | a''2.( g''4) | c'''2( b''2) | a''1 |"
    P("bn1", 107, coda_m)
    P("ob", 107, coda_m, dyn="pp")
    P("bn2", 107, "<fis' a'>2\\pp <g' b'>2 | <fis' a'>2. <e' g'>4 | <e' g'>2 <d' g'>2 | <d' fis'>1 |")
    P("bn3", 107, "<d a>1\\pp | <d a>1 | <c g>2 <b, g>2 | <a, d>1 |")
    P("bnb", 107, "d,1\\pp~ | q1~ | q1~ | q1 |")
    P("bk", 107, "d,1\\pp | r1 | d,1 | r1 |")
    P("timp", 107, "d,1:\\ppp | r1 | r1 | d,4\\pp r a, r |")
    P("db", 109, "d4-.\\pp^\"come_un_eco\" e-. g-. a-. | d'1 |")
    P("dp1", 107, "a''1:\\pp | a''1: | g''1: | fis''1: |")
    P("dp2", 107, "fis''1:\\pp | fis''1: | e''1: | d''1: |")
    P("gz", 107, "<d' a' d''>1\\p | r1 | <c' g' c''>2 <b d' g'>2 | <a d' fis' a'>1 |")
    P("p5", 107, "r1 | r1 | r1 | d''1\\pp |", instr="bells")
    P("fl", 109, "r1 | r2 r4 a''8(\\pp b'' |")
    # 111–112: превращение в импульс (accel.)
    P("fl", 111, "d'''4 e''' d''' b'' | a''2) r2 |")
    P("dp1", 111, "a''8-.\\p a''-. r a''-. a''-. r a''-. a''-. | a''8-. a''-. r a''-. a''-. r a''-.\\< a''-. |")
    P("gz", 111, "<d' a'>4\\p r <e' a'> r | <d' a'>4 r <e' a'> r |")
    P("bnb", 111, "<d, a,>1\\pp | <a,, e,>1 |")
    # 113–118: 7/8 (2+2+3) — дыхание ветра; D-dur становится IV ступенью ля-дорийского
    P("bp", 113, "a'8->\\mf a'-. a'-> a'-. a'-> a'-. a'-. | a'8-> a'-. a'-> a'-. a'-> a'-. a'-. | "
                 "a'8->\\mp a'-. a'-> a'-. a'-> a'-. a'-. | a'8-> a'-. a'-> a'-. a'-> a'-. a'-. | "
                 "a'8->\\p a'-. a'-> a'-. a'-> a'-. a'-. | a'8->\\pp a'-. a'-> a'-. a'-> a'-. a'-. |")
    P("p4", 113, "wb8\\mp r wb r wb r r | wb8 r wb r wb r r | wb8\\p r wb r wb r r | wb8 r wb r wb r r | "
                 "r2 r4. | r2 r4. |")
    P("fl", 113, "r4 a'16(\\mf b' d'' e'' g''4.) | r2 r4. | r4 a''16(\\mp g'' e'' d'' b'4.) | r2 r4. | "
                 "r2 r4. | r2 r4. |")
    P("da", 113, "<d' a'>4.:\\p r4 r4 | r2 r4. | <e' a'>4.:\\pp r4 r4 | r2 r4. | r2 r4. | r2 r4. |")
    P("bk", 113, "a,,4\\mf r4 r4. | a,,4 r4 r4. | a,,4\\p r4 r4. | a,,4 r4 r4. | r2 r4. | r2 r4. |")
    P("bn2", 113, "<d' fis' a'>4\\p r r4. | <d' g' a'>4 r r4. | <e' a'>4\\pp r r4. | r2 r4. | r2 r4. | r2 r4. |")
    return mv
