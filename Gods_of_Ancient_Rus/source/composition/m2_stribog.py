"""
II. СТРИБОГ — «Вихри».  Allegro agitato, scherzando.  a-moll (дорийский)

Скерцо-рондо:
  Вступление  т. 1–10    шелест: тремоло открытых квинт, «порывы» флейты и домр
  A           т. 11–28   тема Стрибога (7 тактов: 7/8 7/8 5/8 7/8 7/8 5/8 2/4);
                         2-е проведение — от E (флейта + балалайки), «переклички» домр
  связка      т. 29–34
  B           т. 35–62   «листья»: 2/4 с вставными 3/8, C-лидийский; пицц. балалаек
  A1          т. 63–76   тема у тростевых и баяна; стретта
  C           т. 77–100  Meno mosso: тема Дажьбога в ре-дорийском (солнце за тучами)
                         под вихрем шестнадцатых; стретта головы Дажьбога G–A–C–D
  ретранзиция т. 101–108
  A2          т. 109–126 кульминационное проведение
  кода        т. 127–140 вихрь стихает; вершинный звук темы g'' становится тоникой Мокоши
"""
from source.composition.notation import Movement

TH_M = ["7/8", "7/8", "5/8", "7/8", "7/8", "5/8", "2/4"]
B_M = ["2/4", "2/4", "3/8", "2/4", "2/4", "2/4", "3/8", "2/4"]

THEME = ("a'8( b' d'' e'' g''4.->) | fis''8( e'' d'' b' a'4.) | c''8( d'' e'' a''4->) | "
         "g''8( e'' fis'' d'' e'' c'' b') | a'8-> a'-. c''-> a'-. e''-> d''-. c''-. | "
         "b'8( c'' d'' e''4->) | a''16( g'' e'' d'' a'8)-. r8 |")
THEME_E = ("e''8( fis'' a'' b'' d'''4.->) | cis'''8( b'' a'' fis'' e''4.) | g''8( a'' b'' e'''4->) | "
           "d'''8( b'' c''' a'' b'' g'' fis'') | e''8-> e''-. g''-> e''-. a''-> g''-. fis''-. | "
           "e''8( fis'' g'' a''4->) | a''16( g'' e'' d'' a'8)-. r8 |")
B_THEME = ("e''8-. g''-. a''-. g''-. | e''8-. d''-. c''4-- | d''8-. e''-. fis''-. | g''4-- e''8-. c''-. | "
           "d''8-. e''-. g''-. e''-. | d''4-- c''8-. a'-. | b'8-. c''-. d''-. | c''4-- r4 |")


def build():
    mv = Movement(2, "Стрибог", "Вихри", key_fifths=0, mode="minor")
    P = mv.put
    for ts in ["7/8", "7/8", "5/8", "5/8", "7/8", "7/8", "7/8", "7/8", "2/4", "2/4"]:   # 1–10
        mv.meter(ts)
    for ts in TH_M + TH_M + ["7/8", "7/8", "2/4", "2/4"]:                               # 11–28
        mv.meter(ts)
    for ts in ["2/4"] * 4 + ["3/8"] * 2:                                                  # 29–34
        mv.meter(ts)
    for ts in B_M * 3 + ["7/8", "7/8", "5/8", "2/4"]:                                    # 35–62
        mv.meter(ts)
    for ts in TH_M * 2:                                                                   # 63–76
        mv.meter(ts)
    mv.meter("7/8", 24)                                                                   # 77–100
    for ts in ["5/8", "5/8", "7/8", "7/8", "2/4", "2/4", "2/4", "2/4"]:                 # 101–108
        mv.meter(ts)
    for ts in TH_M + TH_M + ["7/8", "7/8", "2/4", "2/4"]:                               # 109–126
        mv.meter(ts)
    for ts in ["7/8", "7/8", "7/8", "7/8", "5/8", "5/8", "7/8", "7/8", "3/4", "3/4", "4/4", "4/4",
               "4/4", "4/4"]:                                                             # 127–140
        mv.meter(ts)

    mv.tempo(1, 138, "Allegro agitato, scherzando")
    mv.tempo(77, 112, "Meno mosso, sostenuto il canto")
    mv.ramp(97, 101, 112, 138, "accelerando")
    mv.tempo(101, 138, "Tempo I")
    mv.ramp(131, 139, 132, 66, "poco a poco ritardando e morendo")
    mv.tempo(139, 60, "Lento")
    for b, l in [(11, "1"), (18, "2"), (29, "3"), (35, "4"), (51, "5"), (63, "6"), (77, "7"),
                 (88, "8"), (101, "9"), (109, "10"), (127, "11")]:
        mv.mark(b, l)

    # ================= ВСТУПЛЕНИЕ (1–10) =================
    P("bs", 1, "<a e'>2..:\\pp\\< | <a e'>2..: | <a e'>4\\mp r4 r8 | r4. r4 | <b e'>2..:\\p\\< | <b fis'>2..: | "
               "<c' g'>2..: | <d' a'>2..:\\mf | r2 | r2 |")
    P("ba", 1, "r2.. | <e a>2..:\\pp\\< | <e a>4\\mp r4 r8 | r4. r4 | <e b>2..:\\p | <e b>2..: | <e c'>2..: | "
               "<e d'>2..:\\mf | r2 | r2 |")
    P("fl", 1, "r2.. | r4 r4 a'16(\\p b' d'' e'' g''8-.) | r4. r4 | a''16(\\mp g'' e'' d'' b'8-.) r4 | "
               "r2.. | r4 r4 a'16(\\mf b' d'' e'' g''8-.) | r2.. | r4 r4 b''16( a'' g'' e'' d''8-.) | "
               "r2 | r2 |")
    P("dp1", 1, "r2.. | r2.. | r4. r4 | r4. r4 | r4 a'16(\\mp b' c'' d'' e'' fis'' g'' a'' g'' fis'') | "
                "e''4 r4 r4. | r4 a'16( b' c'' d'' e'' fis'' g'' a'' b'' c''') | d'''4 r4 r4. | "
                "<e'' a''>8->\\f r r4 | r2 |")
    P("dp2", 1, "r2.. | r2.. | r4. r4 | r4. r4 | r2.. | r4 e'16(\\mp fis' g' a' b' c'' d'' e'' d'' c'') | "
                "b'4 r4 r4. | r4 e'16( fis' g' a' b' c'' d'' e'' fis'' g'') | <a' e''>8->\\f r r4 | r2 |")
    P("p4", 1, "r2.. | r2.. | wb8\\p r wb r r | wb8 r wb r r | wb8 r wb r wb r r | wb8 r wb r wb r r | "
               "wb8\\mp r wb r wb r r | wb8 r wb r wb r wb | tb8->\\f r r4 | r2 |")
    P("p3", 1, "sc2..:\\ppp\\< | sc2..: | sc4\\p r4 r8 | r4. r4 | r2.. | r2.. | sc2..:\\p\\< | sc2..: | "
               "sc8\\f r r4 | r2 |")
    P("bk", 1, "r2.. | r2.. | r4. r4 | r4. r4 | a,,4\\mp r4 r4. | a,,4 r4 r4. | a,,4 r4 r4. | a,,4 r4 r4. | "
               "a,,8->\\f r r4 | r2 |")
    P("bnb", 9, "<a,, e,>8->\\f r r4 | r2 |")
    P("bn1", 9, "<a' d'' e''>8->\\f r r4 | r2 |")

    # ================= A (11–28) =================
    P("dp1 dp2", 11, THEME, dyn="mf")
    bass_A = ("a,8->\\mf e-. a,-> e-. a,-> e-. g-. | d8-> a-. d-> a-. d-> a,-. c-. | c8-> g-. c-. e-> g-. | "
              "g,8-> d-. g,-> d-. e-> b,-. d-. | a,8-> e-. a,-> e-. a,-> e-. g-. | e8-> b,-. e-. e,-> b,-. | "
              "a,8-> e-. a,4-> |")
    P("db", 11, bass_A)
    P("bb", 11, bass_A.replace("\\mf", "\\mp"))
    P("bk", 11, "a,,4\\mf a,,4 r4. | d,4 d,4 r4. | c,4. c,4 | g,,4 g,,4 e,,4. | a,,4 a,,4 r4. | e,,4. e,,4 | a,,4 a,,4 |")
    P("bs", 11, "r8 <a e'>-.\\mp r q-. r q-. r | r8 <a d' fis'>-. r q-. r q-. r | r8 <c' e'>-. r q-. q-. | "
                "r8 <b d' g'>-. r q-. r <b e'>-. r | r8 <a e'>-. r q-. r q-. r | r8 <b e'>-. q-. r q-. | "
                "r8 <a e'>-. r4 |")
    P("p4", 11, "wb8\\mp r wb r wb r r | wb8 r wb r wb r r | wb8 r r wb r | wb8 r wb r wb r r | "
                "tb8-> r tb-> r tb-> r r | wb8 r r wb r | tb4:\\mp r4 |")
    # 2-е проведение: флейта + балалайки-примы, с E; домры — «переклички»
    P("fl bp", 18, THEME_E, dyn="f")
    P("dp1", 18, "r2 a''16(\\mp g'' e'' d'' b' a') | r2 b'16( cis'' e'' fis'' a'' b'') | r4. r4 | r2.. | "
                 "r2.. | r4. a'16( c'' e'' a'') | r2 |")
    P("dp2", 18, "r2 e''16(\\mp d'' b' a' fis' e') | r2 fis'16( a' b' cis'' e'' fis'') | r4. r4 | "
                 "r4 r4 b'16( a' g' fis' g' e') | r2.. | r4. e'16( a' c'' e'') | r2 |")
    P("da", 18, "e'2..:\\mp | e'2..: | e'4. c''4: | b'4 a'4 g'4.: | a'2..: | c''4.: b'4 | a'4 r4 |")
    P("db", 18, "e8->\\mf b-. e-> b-. e-> b-. d'-. | a,8-> e-. a,-> e-. a,-> e-. cis-. | c8-> g-. c-. g-> c'-. | "
                "d8-> a-. d-> a-. g,-> d-. g-. | a,8-> e-. a,-> e-. a,-> e-. g-. | a,8-> e-. a,-. e-> g-. | a,8-> e-. a,4-> |")
    P("bb", 18, "e4\\mp e4 r4. | a,4 a,4 r4. | c4. c4 | d4 d4 g,4. | a,4 a,4 r4. | a,4. e4 | a,4 r4 |")
    P("bk", 18, "e,,4\\mf e,,4 r4. | a,,4 a,,4 r4. | c,4. c,4 | d,4 d,4 g,,4. | a,,4 a,,4 r4. | a,,4. e,,4 | a,,4 r4 |")
    P("bs", 18, "r8 <b e'>-.\\mf r q-. r q-. r | r8 <a cis' e'>-. r q-. r q-. r | r8 <c' e' g'>-. r q-. q-. | "
                "r8 <a d' fis'>-. r q-. r <b d' g'>-. r | r8 <a c' e'>-. r q-. r q-. r | r8 <a c' e'>-. q-. r q-. | "
                "r8 <a e'>-. r4 |")
    P("p4", 18, "wb8\\mf r wb r wb r r | wb8 r wb r wb r r | wb8 r r wb r | wb8 r wb r wb r r | "
                "tb8-> r tb-> r tb-> r r | wb8 r r wb r | tb4:\\mf r4 |")
    # расширение: зеркальные порывы (тема и её обращение)
    P("fl", 25, "a''8(\\f g'' e'' d'' e''4.->) | a''8( g'' e'' d'' c''4.->) | a''8-> r a''-> r | g''4-> r4 |")
    P("bp", 25, "a''8(\\f g'' e'' d'' e''4.->) | a''8( g'' e'' d'' c''4.->) | <a' e''>8-> r <a' e''>8-> r | "
                   "<g' d''>4-> r4 |")
    P("da", 25, "a8(\\f b d' e' g'4.->) | a8( b d' e' g'4.->) | <a e'>8-> r q-> r | <g d'>4-> r4 |", trem=False)
    P("dp1 dp2", 26, "a'8(\\f b' d'' e'' g''4.->) | <a' e''>8-> r q-> r | <g' d''>4-> r4 |")
    P("fg db", 26, "a8(\\f g e d e4.->) | a8-> r a-> r | g4-> r4 |")
    P("bb", 25, "a,8\\f e a, e a, e g | a,8 e a, e a, e g | a,8-> r a,-> r | g,4-> r4 |")
    P("bk", 25, "a,,4\\f a,,4 r4. | a,,4 a,,4 r4. | a,,8-> r a,,-> r | g,,4-> r4 |")
    P("bn1", 27, "<a' c'' e''>8->\\f r q-> r | <g' b' d''>4-> r4 |")
    P("bn3", 27, "<a, e>8->\\f r q-> r | <g, d>4-> r4 |")
    P("p4", 25, "tb8\\f r tb r tb r tb | tb8 r tb r tb r tb | tb8-> r tb-> r | tb4-> r4 |")
    P("p3", 27, "sn8->\\mf r sn-> r | sc4\\f r4 |")

    # ================= связка (29–34): спуск баса, «трепет» e'' =================
    P("dp1", 29, "e''16(\\mp f'' e'' f'' e'' f'' e'' f'') | e''16( f'' e'' f'' e'' f'' e'' f'') | "
                 "e''16( fis'' e'' fis'' e'' fis'' e'' fis'') | e''16(\\> fis'' e'' fis'' e'' fis'' e'' fis'') | "
                 "e''4.\\p | r8 g'16( a' b' c'') |")
    P("db", 29, "a8-.\\mp r g-. r | f8-. r e-. r | d8-. r c-. r | b,8-. r a,-. r | g,4. | r4. |")
    P("bk", 29, "a,,8-.\\mp r r4 | f,8-. r r4 | d,8-. r r4 | b,,8-. r r4 | g,,4.\\p | r4. |")
    P("bs", 29, "r8 <a c' e'>-.\\mp r q-. | r8 <a c' f'>-. r <b e' gis'>-. | r8 <a d' fis'>-. r <a c' e'>-. | "
                "r8 <b d' f'>-. r <a c' e'>-. | <b d' g'>4.\\p | r4. |")
    P("cl", 31, "r4 c''8(\\p d'' | e''4 fis''8 g'') | a''4.~ | a''8) r r |")

    # ================= B (35–62): «листья» =================
    P("bp", 35, B_THEME, dyn="mf")
    P("ba", 35, "c'8\\mp r g r | c'8 r a r | d'8 r a | c'8 r g r | b8 r g r | a8 r f r | g8 r g | c'8 r r4 |")
    P("bs", 35, "r8 <e' g'>-.\\mp r <e' a'>-. | r8 <e' g'>-. r <e' a'>-. | r8 <d' fis'>-. q-. | r8 <e' g'>-. r q-. | "
                "r8 <d' g'>-. r <e' g'>-. | r8 <c' f'>-. r <c' a'>-. | r8 <d' g'>-. q-. | r8 <e' g'>-. r4 |")
    P("db", 35, "c4-.\\mp r4 | c4-. a,4-. | d4-. r8 | c4-. g,4-. | g,4-. e4-. | f4-. d4-. | g,4-. r8 | c4-. r4 |")
    P("gz", 35, "r2 | r2 | d''16(\\p fis'' a'' d''' a'' fis'') | r2 | r2 | r2 | g'16( b' d'' g'' d'' b') | r2 |")
    P("p4", 35, "tr8\\p r r4 | r2 | r4. | r2 | tr8 r r4 | r2 | r4. | tr8 r r4 |")
    # ответ: флейта и гобой в ми-миноре
    P("fl", 43, "b''8(\\mp a'' g'' e'') | g''8( fis'' e''4) | d''8( e'' fis'') | b'4( e''8 g'') | "
                "fis''8( e'' d'' b') | a'4( b'8 c'') | d''8( e'' fis'') | e''4 r4 |")
    P("ob", 43, "r2 | r4 b'8(\\p c'' | b'8 a' fis') | g'4( e'8 b') | a'8( g' fis' g') | e'4( g'8 a') | "
                "b'8( a' fis') | g'4 r4 |")
    P("bs", 43, "r8 <e' g'>-.\\p r q-. | r8 <e' b'>-. r <e' g'>-. | r8 <d' fis'>-. q-. | r8 <e' g'>-. r q-. | "
                "r8 <d' fis'>-. r <d' g'>-. | r8 <c' e'>-. r q-. | r8 <d' fis'>-. q-. | r8 <e' g'>-. r4 |")
    P("db", 43, "e4-.\\p r4 | e4-. c4-. | b,4-. r8 | e4-. g4-. | d4-. b,4-. | a,4-. c4-. | b,4-. r8 | e4-. r4 |")
    P("gz", 43, "r2 | r2 | b'16(\\p e'' g'' b'' g'' e'') | r2 | r2 | r2 | b16( d' fis' b' fis' d') | r2 |")
    P("p4", 43, "tr8\\pp r r4 | r2 | r4. | r2 | tr8 r r4 | r2 | r4. | r2 |")
    # тема B в тремоло-легато домр + подголосок фагота; затем вторжение «порыва»
    P("dp1", 51, "e''4:(\\mp g''8 a'' | g''4: e''8 d'' | c''8 d'' fis'' | g''4: e''8 c'' | d''4:( g''8 e'' | "
                 "d''4: c''8 a' | b'8 c'' d'' | c''4:) r4 |")
    P("dp2", 51, "c''4:(\\p e''8 f'' | e''4: c''8 b' | a'8 b' d'' | e''4: c''8 g' | b'4:( d''8 c'' | "
                 "b'4: a'8 f' | g'8 a' b' | g'4:) r4 |")
    P("fg", 51, "c'4(\\p b8 a | g4 a8 b | c'8 b a | g4. e8 | g4 b8 c' | d'4 f8 a | g8 f d | e4) r4 |")
    P("bs", 51, "r8 <e' g'>-.\\p r <e' a'>-. | r8 <e' g'>-. r <c' e'>-. | r8 <d' fis'>-. q-. | r8 <e' g'>-. r q-. | "
                "r8 <d' g'>-. r q-. | r8 <c' f'>-. r q-. | r8 <d' g'>-. q-. | r8 <c' e'>-. r4 |")
    P("bb", 51, "c4-.\\p r4 | c4-. a,4-. | d4-. r8 | c4-. g,4-. | g,4-. e4-. | f4-. d4-. | g,4-. r8 | c4-. r4 |")
    P("gkr", 51, "r2 | r2 | a'16(\\pp d'' fis'' a'' fis'' d'') | r2 | r2 | r2 | g'16( b' d'' g'' d'' b') | r2 |")
    # 59–62: порыв вторгается
    P("fl dp1", 59, "a'8(\\f b' d'' e'' g''4.->) | fis''8( e'' d'' b' a'4.) | c''8( d'' e'' a''4->) | "
                    "a''16( g'' e'' d'' a'8)-. r8 |")
    P("db", 59, "a,8->\\f e-. a,-> e-. a,-> e-. g-. | d8-> a-. d-> a-. d-> a,-. c-. | c8-> g-. c-. e-> g-. | "
                "a,8-> e-. a,4-> |")
    P("bk", 59, "a,,4\\f a,,4 r4. | d,4 d,4 r4. | c,4. c,4 | a,,4 r4 |")
    P("p3", 59, "sc2..:\\mp\\< | sc4\\f r4 r4. | r4. r4 | r2 |")

    # ================= A1 (63–76) =================
    P("ob cl bn1", 63, THEME, dyn="mf")
    P("da", 63, "a'2..:\\mp | fis'2..: | e'4.: a'4: | b'2..: | c''2..: | b'4.: e''4: | a'4 r4 |")
    P("dp1", 63, "r8 <e'' a''>-.\\p r q-. r q-. r | r8 <d'' fis''>-. r q-. r q-. r | r8 <e'' g''>-. r q-. q-. | "
                 "r8 <d'' g''>-. r q-. r <e'' g''>-. r | r8 <e'' a''>-. r q-. r q-. r | r8 <e'' g''>-. q-. r q-. | "
                 "r8 <e'' a''>-. r4 |")
    P("db", 63, bass_A.replace("\\mf", "\\mp"))
    P("bk", 63, "a,,4\\mp a,,4 r4. | d,4 d,4 r4. | c,4. c,4 | g,,4 g,,4 e,,4. | a,,4 a,,4 r4. | e,,4. e,,4 | a,,4 a,,4 |")
    P("p4", 63, "wb8\\mp r wb r wb r r | wb8 r wb r wb r r | wb8 r r wb r | wb8 r wb r wb r r | "
                "wb8 r wb r wb r r | wb8 r r wb r | wb4 r4 |")
    # стретта: голова темы поднимается по группам
    P("da", 70, "a8(\\mp b d' e' g'4.->) | r2.. | r4. r4 | r2.. | r2.. | r4. r4 | r2 |".replace("\\mp", "\\mf"), trem=False)
    P("dp2", 71, "e'8(\\mf fis' a' b' d''4.->) | r4. r4 | r2.. | r2.. | r4. r4 | r2 |")
    P("dp1", 72, "a'8(\\mf b' d'' e''4->) | e''8(\\f fis'' a'' b'' d'''4.->) | r2.. | r4. r4 | r2 |")
    P("fl", 73, "a''8(\\f b'' d''' e''' g'''4.->) | a'''16( g''' e''' d''' b''8-.) r8 r4. | r4. r4 | r2 |")
    P("bp", 74, "r2.. | r8 <e'' a''>-.\\f q-. q-. q-. | <e'' a''>8-> r q-> r |")
    P("db bb", 70, "a,8->\\mf e-. a,-> e-. a,-> e-. g-. | b,8-> fis-. b,-> fis-. b,-> fis-. a-. | c8-> g-. c-. g-> c'-. | "
                   "d8-> a-. d-> a-. d-> a-. c'-. | e8->\\f b-. e-> b-. e-> b-. d'-. | e8-> b-. e-. b-> e-. | a,8-> e-. a,4-> |")
    P("bk", 70, "a,,4\\mf a,,4 r4. | b,,4 b,,4 r4. | c,4. c,4 | d,4 d,4 r4. | e,,4\\f e,,4 r4. | e,,4. e,,4 | a,,4-> r4 |")
    P("bs", 70, "r8 <a e'>-.\\mf r q-. r q-. r | r8 <b fis'>-. r q-. r q-. r | r8 <c' g'>-. r q-. q-. | "
                "r8 <d' a'>-. r q-. r q-. r | r8 <e' b'>-.\\f r q-. r q-. r | r8 <e' b'>-. q-. r q-. | <a e'>4-> r4 |")
    P("p4", 70, "tb8\\mf r tb r tb r r | tb8 r tb r tb r r | tb8 r r tb r | tb8 r tb r tb r r | "
                "tb8\\f r tb r tb r tb | tb8 r tb r tb | tb4-> r4 |")
    P("p3", 75, "sc4.:\\mf\\< sc4 | sc8\\f r r4 |")

    # ================= C (77–100): солнце сквозь вихрь — тема Дажьбога в ре-дорийском =================
    dazh = ("d'4(\\mp e'4 g'4.) | a'2..~ | a'4 b'8( a' g'4.) | e'4( a'4 c''4.) | b'2( a'4.) | "
            "d''4( c''4 a'4.) | b'4( g'8 a' b'4.) | e''2..\\mf | d''8( b' a'4 g'4.) | f'4(\\> e'4 d'4.) | d'2..\\p |")
    P("da", 77, dazh, trem=True)
    P("cl", 77, dazh)
    P("bn2", 77, "<a d'>2..\\pp | <a c' e'>2.. | <b d' g'>2.. | <a c' e'>2.. | <g b d'>2.. | <f a d'>2.. | "
                 "<g b d'>2.. | <g c' e'>2.. | <g b d'>2.. | <a d' f'>2.. | <a d'>2.. |")
    swirl1 = "a''16( g'' e'' d'' e'' g'' a'' b'' a'' g'' e'' d'' e''8)"
    swirl2 = "d'''16( c''' a'' g'' a'' c''' d''' e''' d''' c''' a'' g'' a''8)"
    swirl3 = "g''16( f'' d'' c'' d'' f'' g'' a'' g'' f'' d'' c'' d''8)"
    # порывы флейты: каждый такт — свой облик (полный вихрь / поздний порыв / нисходящий вздох),
    # с цезурами для дыхания; такты 81 и 85 оставлены балалайкам
    P("fl", 77, "a''16(\\p g'' e'' d'' e'' g'' a'' b'' a'' g'' e'' d'') r8 | r4 e''16( g'' a'' c''' e'''4.) | "
                "d'''8( b'' a'' g'' d''4.) | g''16( e'' d'' c'' d'' e'' g'' a'' g'' e'' d'' c'') r8 | r2.. | "
                "r4 c''16( d'' f'' a'' c'''4.) | b''8( a'' g'' d'' b'4.) | "
                "e'''16(\\mp d''' c''' a'' g'' a'' c''' d''' c''' a'' g'' e'') r8 | r2.. | f''8(\\p e'' d'' a' d''4.) | "
                "r4 a'16( d'' e'' f'' a''4.) |")
    P("db", 77, "d4-.\\p a,-. d4.-- | d4-. a,-. c4.-- | g,4-. d-. g,4.-- | c4-. g,-. a,4.-- | g,4-. d-. g,4.-- | "
                "f,4-. c-. f4.-- | g,4-. d-. g,4.-- | c4-. g,-. c4.-- | g,4-. d-. g,4.-- | a,4-. f,-. d4.-- | d4-. a,-. d4.-- |")
    P("bk", 77, "d,4\\p r4 r4. | d,4 r4 r4. | g,,4 r4 r4. | c,4 r4 a,,4. | g,,4 r4 r4. | f,,4 r4 r4. | "
                "g,,4 r4 r4. | c,4 r4 r4. | g,,4 r4 r4. | a,,4 r4 r4. | d,4 r4 r4. |")
    P("gz", 77, "r2.. | r4 d'8(\\pp a' d'' a' e'') | r2.. | r4 c'8( g' c'' e'' g'') | r2.. | r4 d'8( a' d'' e'' a'') | "
                "r2.. | r4 c'8( g' c'' e'' g'') | r2.. | r4 a8( d' e' a' d'') | r2.. |")
    P("p3", 77, "sc2..:\\ppp\\< | sc2..:\\> | r2.. | r2.. | sc2..:\\ppp\\< | sc2..:\\> | r2.. | r2.. | r2.. | r2.. | r2.. |")
    P("bp", 80, "r2.. | r4 r4 a'16(\\p b' d'' e'' g''8) | r2.. | r2.. | r4 r4 a'16( b' d'' e'' g''8) | r2.. | r2.. | r2.. |")
    # 88–100: стретта головы Дажьбога G–A–C–D, вихрь усиливается
    P("fg db", 88, "g4(\\mf a4 c'4.) | d'2.. |")
    P("bk", 88, "g,,4\\mf r4 r4. | d,4 r4 r4. | a,,4 r4 r4. | e,,4 r4 r4. | c,4 r4 r4. | g,,4 r4 r4. | "
                "d,4 r4 r4. | a,,4 r4 r4. | e,,4\\f e,,4 r4. |")
    P("da cl", 90, "a4(\\mf b4 d'4.) | e'2.. |")
    P("ob", 92, "c''4(\\mf d''4 f''4.) | g''2.. |")
    P("dp2", 92, "c''4:(\\mf d''4 f''4.:) | g''2..: |")
    P("dp1", 94, "d''4:(\\f e''4 g''4.:) | a''2..: | b''8( a'' g''4 e''4.) |")
    P("bn1", 94, "d''4(\\f e''4 g''4.) | a''2.. | b''8( a'' g''4 e''4.) |")
    P("fl", 88, "d'''16(\\mp c''' b'' a'' g'' a'' b'' d''' b'' a'' g'' d'') r8 | r4 a''16( b'' d''' e''' fis'''4.) | "
                "e'''16(\\mf d''' cis''' b'' a'' b'' cis''' e''' cis''' b'' a'' e'') r8 | r4 b''16( cis''' e''' fis''' gis'''4.) | "
                "g'''16(\\f f''' e''' d''' c''' d''' e''' g''' e''' d''' c''' g'') r8 | a'''8( g''' f''' c''' a''4.) | "
                "r2.. | r2.. | r2.. |")
    P("bp", 90, "a''16(\\mf g'' e'' d'' e'' g'' a'' b'' a'' g'' e'' d'' e''8) | " + swirl1 + " | " + swirl2 + " | "
                + swirl2 + " | r2.. | r2.. | r2.. |")
    P("bs", 88, "<b d' g'>8-.\\mp r q-. r q-. r q-. | <a d' fis'>8-. r q-. r q-. r q-. | "
                "<a cis' e'>8-. r q-. r q-. r q-. | <b e' gis'>8-. r q-. r q-. r q-. | <c' e' g'>8-.\\mf r q-. r q-. r q-. | "
                "<c' f' a'>8-. r q-. r q-. r q-. | <d' g' b'>8-.\\f r q-. r q-. r q-. | <e' a' cis''>8-. r q-. r q-. r q-. | "
                "<e' g' b'>8-> r q-> r q-> r q-> |")
    P("p3", 94, "sc2..:\\p\\< | sc2..: | sc8\\f r r4 r4. |")
    P("timp", 94, "d,4\\mf r4 r4. | a,4 r4 r4. | e,4\\f e,4 r4. |")
    # 97–100: accelerando — вихрь поглощает тему; на e — к ретранзиции
    P("fl dp1", 97, "a'8(\\mf b' d'' e'' g''4.->) | a'8( b' d'' e'' a''4.->) | b'8( c'' e'' fis'' b''4.->) | "
                    "e''16(\\f fis'' g'' a'' b'' a'' g'' fis'' e''8 e''-> e''->) |")
    P("bp", 97, "r2.. | r8 <e' a'>-.\\mf r q-. r q-. r | r8 <e' b'>-. r q-. r q-. r | r8 <e' b'>-. r q-. q-> q-> q-> |")
    P("db bb", 97, "e8\\mf b, e b, e b, d | e8 b, e b, e b, d | e8 b, e b, e b, d | e8\\f b, e b, e-> e-> e-> |")
    P("bk", 97, "e,,4\\mf r4 r4. | e,,4 r4 r4. | e,,4 r4 r4. | e,,4\\f r4 e,,8-> e,,-> e,,-> |")
    P("p4", 97, "wb8\\mf r wb r wb r r | wb8 r wb r wb r r | wb8 r wb r wb r wb | tb8\\f r tb r tb-> tb-> tb-> |")

    # ================= ретранзиция (101–108) =================
    P("bp", 101, "a'8(\\f b' d'' e''4->) | b'8( c'' e'' fis''4->) | c''8( d'' fis'' g'' b''4.->) | "
                 "d''8( e'' g'' a'' c'''4.->) | e''8-> e''-. e''-> e''-. | e''8-> e''-. e''-> e''-. | "
                 "e''8\\> d'' c'' b' | a'4\\mp r4 |")
    P("da", 101, "r4. e'4:\\mf | r4. fis'4: | r4 r4 b'4.: | r4 r4 c''4.: | a'4.:\\> gis'8 | a'4.: gis'8 | "
                 "a'4 e'4 | e'4\\mp r4 |")
    P("db bb", 101, "a,8\\f e a, e4 | b,8 fis b, fis4 | c8 g c g c g b | d8 a d a d a c' | e8-> r e-> r | "
                    "e8-> r e-> r | e8\\> r e r | e4\\mp r4 |")
    P("bk", 101, "a,,4\\f r8 a,,4 | b,,4 r8 b,,4 | c,4 c,4 r4. | d,4 d,4 r4. | e,,8-> r e,,-> r | e,,8-> r e,,-> r | "
                 "e,,8 r e,, r | e,,4 r4 |")
    P("p4", 101, "wb8\\f r wb r r | wb8 r wb r r | wb8 r wb r wb r r | wb8 r wb r wb r r | tb8-> r tb-> r | "
                 "tb8-> r tb-> r | tb8\\> r tb r | tb4:\\mp r4 |")

    # ================= A2 (109–126): кульминация =================
    P("dp1 dp2 bp", 109, THEME, dyn="f")
    P("fl", 109, THEME, oct=1, dyn="f")
    P("ob", 109, "e''2..\\mf | d''2.. | e''4. c''4 | d''2.. | e''2.. | e''4. b'4 | a'4 r4 |")
    P("da", 109, "c'2..:\\mf | a2..: | g4.: c'4: | b2..: | c'2..: | b4.: gis4: | a4 r4 |")
    P("db", 109, bass_A.replace("\\mf", "\\f"))
    P("bb", 109, bass_A.replace("\\mf", "\\f"))
    P("bk", 109, "a,,4\\f a,,4 r4. | d,4 d,4 r4. | c,4. c,4 | g,,4 g,,4 e,,4. | a,,4 a,,4 r4. | e,,4. e,,4 | a,,4 a,,4 |")
    P("bs", 109, "r8 <a e'>-.\\f r q-. r q-. r | r8 <a d' fis'>-. r q-. r q-. r | r8 <c' e'>-. r q-. q-. | "
                 "r8 <b d' g'>-. r q-. r <b e'>-. r | r8 <a e'>-. r q-. r q-. r | r8 <b e'>-. q-. r q-. | "
                 "r8 <a e'>-. r4 |")
    P("ba", 109, "<e a>8->\\f r q-> r q-> r r | <a d'>8-> r q-> r q-> r r | <e c'>8-> r r q-> r | "
                 "<g d'>8-> r q-> r <e b>-> r r | <e a>8-> r q-> r q-> r r | <e b>8-> r r q-> r | <e a>4-> r4 |")
    P("bn3", 109, "<a, e>2..\\mf | <d a>2.. | <c g>2 r8 | <g, d>2.. | <a, e>2.. | <e b>2 r8 | <a, e>4 r4 |")
    P("p4", 109, "tb8\\f r tb r tb r r | tb8 r tb r tb r r | tb8 r r tb r | tb8 r tb r tb r r | "
                 "tb8-> r tb-> r tb-> r r | tb8 r r tb r | tb4:\\f r4 |")
    P("p3", 109, "sn8->\\mf r r4 r4. | r2.. | r4. r4 | r2.. | sn8-> sn sn-> sn sn-> sn sn | r4. r4 | sc4->\\f r4 |")
    P("timp", 109, "a,4\\f r4 r4. | d,4 r4 r4. | r4. r4 | r2.. | a,4 a,4 r4. | e,4. e,4 | a,4 r4 |")
    # 116–122: второе проведение — тема от E; стретто с переходом по группам
    P("fl ob", 116, THEME_E, dyn="f")
    P("dp1 dp2", 116, THEME_E, dyn="f")
    P("bn1", 116, "<b' e''>2..\\mf | <a' cis''>2.. | <g' b'>4. <g' c''>4 | <fis' a'>2.. | <e' a'>2.. | <e' g'>4. <e' a'>4 | <e' a'>4 r4 |")
    P("da", 116, "e8(\\f fis a b d'4.->) | r2.. | r4. r4 | r2.. | a8-> a-. c'-> a-. e'-> d'-. c'-. | r4. r4 | r2 |", trem=False)
    P("db", 116, "e8->\\f b-. e-> b-. e-> b-. d'-. | a,8-> e-. a,-> e-. a,-> e-. cis-. | c8-> g-. c-. g-> c'-. | "
                 "d8-> a-. d-> a-. g,-> d-. g-. | a,8-> e-. a,-> e-. a,-> e-. g-. | a,8-> e-. a,-. e-> g-. | a,8-> e-. a,4-> |")
    P("bb", 116, "e4\\f e4 r4. | a,4 a,4 r4. | c4. c4 | d4 d4 g,4. | a,4 a,4 r4. | a,4. e4 | a,4 r4 |")
    P("bk", 116, "e,,4\\f e,,4 r4. | a,,4 a,,4 r4. | c,4. c,4 | d,4 d,4 g,,4. | a,,4 a,,4 r4. | a,,4. e,,4 | a,,4 r4 |")
    P("bs", 116, "r8 <b e'>-.\\f r q-. r q-. r | r8 <a cis' e'>-. r q-. r q-. r | r8 <c' e' g'>-. r q-. q-. | "
                 "r8 <a d' fis'>-. r q-. r <b d' g'>-. r | r8 <a c' e'>-. r q-. r q-. r | r8 <a c' e'>-. q-. r q-. | "
                 "r8 <a e'>-. r4 |")
    P("p4", 116, "wb8\\f r wb r wb r r | wb8 r wb r wb r r | wb8 r r wb r | wb8 r wb r wb r r | "
                 "tb8-> r tb-> r tb-> r r | wb8 r r wb r | tb4:\\f r4 |")
    # 123–126: вершина — квинтовые «столпы» ветра
    P("fl ob cl", 123, "a''8(\\f g'' e'' d'' e''4.->) | g''8( e'' d'' b' a'4.->) | a''8-> r a''-> r | a''4-> r4 |")
    P("dp1 dp2 bp", 123, "<e'' a''>8->\\f q-. q-> q-. q-> q-. q-. | <d'' g''>8-> q-. q-> q-. q-> q-. q-. | "
                         "<e'' a''>8-> r q-> r | <e'' a''>4-> r4 |")
    P("da", 123, "a8(\\f b d' e' g'4.->) | a8( b d' e' a'4.->) | <a e'>8-> r q-> r | <a e'>4-> r4 |", trem=False)
    P("db bb fg", 123, "a,8(\\f b, d e g4.->) | g8( e d b, a,4.->) | a,8-> r a,-> r | a,4-> r4 |")
    P("bk bnb", 123, "a,,4\\f a,,4 a,,4. | a,,4 a,,4 a,,4. | a,,8-> r a,,-> r | a,,4-> r4 |")
    P("bn1", 123, "<a' d'' e''>2..\\f | <g' c'' d''>2.. | <a' d'' e''>8-> r q-> r | <a' d'' e''>4-> r4 |")
    P("bn2 bn3", 123, "<a d' e'>2..\\f | <g c' d'>2.. | <a d' e'>8-> r q-> r | <a d' e'>4-> r4 |")
    P("timp", 123, "a,4\\f e,4 a,4. | a,4 e,4 a,4. | a,8-> r a,-> r | a,4:-> r4 |")
    P("p3", 123, "sc2..:\\f\\< | sc2..: | sc8->\\f r sc-> r | sc4-> r4 |")
    P("p4", 123, "tb8\\f tb tb tb tb tb tb | tb8 tb tb tb tb tb tb | tb8-> r tb-> r | tb4-> r4 |")

    # ================= КОДА (127–140): вихрь стихает =================
    P("fl", 127, "a''8(\\mf b'' d''' e''' g'''4.) | r2.. | r2.. | r2.. | r4. r4 | r4. r4 | r2.. | r2.. | "
                 "r2. | r2. | r2 a'8(\\pp b' d'' e'' | g''1~ | g''1~ | g''1)\\fermata |")
    P("dp1", 128, "a''8(\\mp b'' d''' e''' g'''4.) |")
    P("bp", 129, "a'8(\\mp b' d'' e'' g''4.) |")
    P("da", 130, "a8(\\p b d' e' g'4.) |", trem=False)
    P("cl", 131, "a'8(\\p b' d'' e''4) | f''8( e'' d'' c''4) |")
    P("ob", 133, "f'8(\\p g' a' c'' d''4.) | ees''8( d'' c'' a' g'4.) |")
    P("fg", 135, "bes2.(\\pp | a2.) |")
    P("da", 135, "d'2.:\\pp | d'2.: |")
    P("bn2", 133, "<f a d'>2..\\p | <ees g c'>2.. | <d g bes>2.\\pp | <d fis a>2. | <d g bes>1 | <d g>1\\ppp |")
    P("bnb", 127, "a,,2..\\mf | a,,2.. | a,,2..\\mp | a,,2.. | f,4.\\p f,4 | f,4. f,4 | c,2.. | c,2.. | "
                  "g,,2.\\pp | d,2. | g,,1~ | g,,1\\ppp |")
    P("db", 127, "a,8\\mf e a, e a, e g | a,8 e a, e a, e g | a,8\\mp e a, e a, e g | a,4 e4 a,4. | f4.\\p c4 | f4. c4 |")
    P("p4", 127, "wb8\\mf r wb r wb r r | wb8 r wb r wb r r | wb8\\mp r wb r r4. | wb8 r r4 r4. | wb8\\p r r r4 |")
    P("p3", 133, "sc2..:\\pp\\> |")
    P("gz", 138, "<g d' g'>1\\pp | <g d'>1 |")
    P("gkl", 138, "g,1\\pp~ | g,1 |")
    return mv
