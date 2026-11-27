"""
IV. ВЕЛЕС — «Глубины».  Lento grave — Moderato inquieto.  e (фригийский)

Пассакалия на пятитактовой басовой теме E–F–A–B–C–B–F–E (палиндром с тритоновым
спуском B–F и фригийским оборотом F–E). Тема выросла из головы темы Мокоши в конце III ч.

  Var. 0  т. 1–5    тема одна: контрабасы и басовый баян
  Var. 1  т. 6–10   + скорбный подголосок фагота (вспышка H-dur через dis)
  Var. 2  т. 11–15  хорал альтов и баянов: e — F — a — G/H — C — G/H — F — E5
  Var. 3  т. 16–20  тема Мокоши во фригийском e как контрапункт (солирующая домра-альт)
  Var. 4  т. 21–25  тема переходит в верхний голос (баян I + кларнет), шагающий бас; просвет E-dur
  Var. 5  т. 26–30  Moderato inquieto: тревожное стаккато домр над темой
  Var. 6  т. 31–35  тема в среднем голосе; органный пункт E с акцентами 3+3+2
  Var. 7  т. 36–40  тема перенесена на A (фригийский, B), тема Мокоши у домр — в смятении
  Var. 8  т. 41–45  тема в унисоне всех басов и литавр; «удары» аккордов на слабых долях
  Var. 9  т. 46–50  Meno mosso: тема вверху у домр-прим pp — свет в глубине
  Var.10  т. 51–55  Grave, 3/2: увеличение темы; кульминация части (тамтам)
  Кода    т. 56–65  E–F сжимается в «громовой» пульс; E→D; зерно Перуна; attacca
"""
from source.composition.notation import Movement

VB = "e,2.( f,4 | a,2 b,2 | c1 | b,2. f,4 | e,1) |"
VB_LOW = "e,,2.( f,,4 | a,,2 b,,2 | c,1 | b,,2. f,,4 | e,,1) |"
MOK_E = "r4 b4( e'4. f'8 | a'2 b'8 a' g'4~ | g'2 f'8 g' e'4~ | e'4 d'4 c'4 b4 | b1) |"


def build():
    mv = Movement(4, "Велес", "Глубины", key_fifths=0, mode="minor")
    P = mv.put
    mv.meter("4/4", 50)
    mv.meter("3/2", 5)
    mv.meter("4/4", 10)

    mv.tempo(1, 50, "Lento grave")
    mv.ramp(24, 26, 50, 60, "poco string.")
    mv.tempo(26, 84, "Moderato inquieto")
    mv.tempo(46, 66, "Meno mosso")
    mv.ramp(49, 51, 66, 56, "allargando")
    mv.tempo(51, 112, "Grave (𝅗𝅥 = 56)", referent=2.0)
    mv.tempo(56, 60, "Lento")
    mv.ramp(57, 64, 64, 120, "poco a poco accelerando")
    mv.tempo(64, 126, "Allegro (attacca)")
    for i, b in enumerate([1, 6, 11, 16, 21, 26, 31, 36, 41, 46, 51, 56]):
        mv.mark(b, str(i + 1))
    for i, b in enumerate([1, 6, 11, 16, 21, 26, 31, 36, 41, 46, 51]):
        mv.text(b, f"Var. {i}" if i else "Tema")

    # ---------- Var. 0 ----------
    P("bk", 1, VB_LOW.replace("e,,2.(", "e,,2.(\\pp", 1))
    P("bnb", 1, VB.replace("e,2.(", "e,2.(\\ppp", 1))
    P("timp", 1, "e,1:\\ppp | r1 | r1 | r1 | e,4\\pp r2. |")
    P("p2", 1, "tt1\\ppp | r1 | r1 | r1 | r1 |")

    # ---------- Var. 1: подголосок фагота ----------
    P("db", 6, VB.replace("e,2.(", "e,2.(\\p", 1), trem=True)
    P("bnb", 6, VB.replace("e,2.(", "e,2.(\\pp", 1))
    P("bk", 6, "e,,4\\pp r2. | a,,4 r b,, r | c,4 r2. | b,,4 r2 f,,4 | e,,4 r2. |")
    P("fg", 6, "r2 b2(\\p | c'2. b4) | a4( g4 f4 e4) | dis2( e4 f4 | e1) |")
    P("timp", 9, "b,4\\pp r2 f,4 | e,1:\\ppp |")

    # ---------- Var. 2: хорал ----------
    P("da", 11, "b'2.(\\p a'4 | c''2 d''2 | e''1 | d''2. c''4 | b'1) |", trem=True)
    P("bn2", 11, "<e' g'>2.\\pp <c' f'>4 | <e' a'>2 <d' g'>2 | <e' g'>1 | <d' g'>2. <c' f'>4 | <b e'>1 |")
    P("bn3", 11, "<b e>2.\\pp <a c>4 | <a c'>2 <g b>2 | <g c'>1 | <g b>2. <a f>4 | <b e>1 |"
      .replace("<b e>", "<e b>").replace("<a c>", "<c a>").replace("<a f>", "<f a>"))
    P("bb", 11, VB.replace("e,2.(", "e,2.(\\p", 1), arts_add=["ten"])
    P("bk", 11, VB_LOW.replace("e,,2.(", "e,,2.(\\p", 1))
    P("gz", 15, "<e' b' e''>1\\p |")

    # ---------- Var. 3: тема Мокоши как контрапункт ----------
    P("da", 16, MOK_E.replace("b4(", "b4(\\p^\"Solo\"", 1), trem=True)
    P("bb", 16, "e,4-.\\pp r2 f,4-. | a,4-. r b,-. r | c4-. r2. | b,4-. r2 f,4-. | e,4-. r2. |")
    P("bnb", 16, VB.replace("e,2.(", "e,2.(\\ppp", 1))
    P("bn3", 16, "<e g>2.\\ppp <f a>4 | <e a>2 <d g>2 | <e g>1 | <d g>2. <f a>4 | <e g>1 |")
    P("gz", 16, "b8(\\pp e' g' b' e''2) | r1 | c'8( g' c'' e'' g''2) | r1 | b8( e' g' b' e''2) |")
    P("fl", 18, "r2 r4 e'''4(\\ppp | d'''1 | b''1) |")

    # ---------- Var. 4: тема вверху, шагающий бас ----------
    P("bn1 cl", 21, "e''2.(\\mp f''4 | a''2 b''2) | c'''1( | b''2. f''4 | e''1) |".replace("c'''1 | b''2. f''4 | e''1)",
                                                                                  "c'''1 | b''2. f''4 | e''1)"))
    P("da", 21, "g'1:\\mp | c''2: d''2: | e''1: | d''2.: a'4: | gis'1:\\< |")
    walk = "e,4\\mp g, b, d | a,4 c e, b, | c4 e g e | b,4 d g, f, | e,4 b, e gis |"
    P("bb", 21, walk)
    P("db", 21, walk)
    P("bk", 21, "e,,2\\mp e,, | a,,2 b,, | c,1 | b,,2 f,, | e,,2 e,,\\< |")
    P("bn2", 21, "<g b>1\\p | <a c'>2 <g b>2 | <g c'>1 | <g b>2. <f a>4 | <gis b>1 |")
    P("timp", 25, "e,1:\\pp\\< |")

    # ---------- Var. 5: Moderato inquieto ----------
    P("dp1 dp2", 26, "e''8-.\\mf f''-. e''-. b'-. e''-. f''-. e''-. b'-. | a''8-. b''-. a''-. e''-. b''-. c'''-. b''-. f''-. | "
                     "c'''8-. b''-. a''-. g''-. c'''-. b''-. a''-. g''-. | b''8-. a''-. g''-. f''-. e''-. f''-. g''-. f''-. | "
                     "e''8-. f''-. e''-. b'-. e''4-> r4 |")
    P("bb", 26, VB.replace("e,2.(", "e,2.(\\mf", 1), arts_add=["marc"])
    P("bk", 26, VB_LOW.replace("e,,2.(", "e,,2.(\\mf", 1), arts_add=["marc"])
    P("bs", 26, "r8 <e' b'>-.\\mp r q-. r q-. r <f' a'>-. | r8 <e' a'>-. r q-. r <d' g'>-. r q-. | "
                "r8 <e' g'>-. r q-. r q-. r q-. | r8 <d' g'>-. r q-. r q-. r <c' f'>-. | r8 <e' b'>-. r q-. q4-> r4 |")
    P("timp", 26, "e,4-.\\mp r e,-. r | a,4-. r b,-. r | a,4-. r a,-. r | b,4-. r r f,-. | e,4-> r r2 |")
    P("fg", 26, "r1 | r2 r4 e4(\\mp | f4 e4 d4 c4 | b,2. a,4 | gis,1) |".replace("gis,1", "b,1"))

    # ---------- Var. 6: тема в среднем голосе, пульс 3+3+2 ----------
    P("da", 31, "e2.(\\mf f4 | a2 b2 | c'1 | b2. f4 | e1) |", trem=True)
    P("fg", 31, "e2.(\\mf f4 | a2 b2) | c'1( | b2. f4 | e1) |")
    P("bk", 31, ("e,,8->\\mf e,, e,, e,,-> e,, e,, e,,-> e,, | " * 5).strip())
    P("bnb", 31, "e,,1\\mp~ | e,,1~ | e,,1~ | e,,1~ | e,,1 |")
    P("dp1", 31, "b''1:\\p\\< | c'''1: | c'''1:\\mf | b''1: | b''1:\\> |")
    P("dp2", 31, "g''1:\\p | e''1: | g''1: | fis''1: | e''1: |")
    P("timp", 31, ("e,8->\\mp r r e,-> r r e,-> r | " * 5).strip())
    P("bs", 31, "r4 <e' b'>4-.\\mp r4. q8-. | r4 <e' a'>4-. r4. q8-. | r4 <e' g'>4-. r4. q8-. | r4 <dis' fis'>4-. r4. <f' a'>8-. | "
                "r4 <e' b'>4-. r2 |")

    # ---------- Var. 7: тема на A; Мокошь в смятении ----------
    P("bb db", 36, "a,2.(\\f bes,4 | d2 e2 | f1 | e2. bes,4 | a,1) |")
    P("bk bnb", 36, "a,,2.(\\f bes,,4 | d,2 e,2 | f,1 | e,2. bes,,4 | a,,1) |")
    P("dp1", 36, "r4 e''4(\\f a''4. bes''8 | d'''2 e'''8 d''' c'''4~ | c'''2 bes''8 c''' a''4~ | a''4 g'' f'' e'' | e''1) |",
      trem=True)
    P("ob", 36, "r4 e''4(\\f a''4. bes''8 | d'''2 e'''8 d''' c'''4~ | c'''2) bes''8( c''' a''4~ | a''4 g'' f'' e'' | e''1) |")
    P("bs", 36, "<a c' e'>8\\mf q q q q q <bes d' f'> q | <a d' f'>8 q q q <c' e' g'> q q q | <a c' f'>8 q q q q q q q | "
                "<c' e' g'>8 q q q q q <bes d' f'> q | <a cis' e'>8 q q q q q q q |")
    P("ba", 36, "<a e'>4\\mf q <bes f'> q | <a d'>4 q <g e'> q | <a f'>4 q q q | <g e'>4 q <bes f'> q | <a e'>4 q q q |")
    P("bn1", 36, "<c'' e''>1\\mf | <d'' f''>2 <c'' e''>2 | <c'' f''>1 | <c'' e''>2. <bes' d''>4 | <cis'' e''>1 |")
    P("timp", 36, "a,4\\mf r a, r | a,4 r a, r | a,4 r a, r | a,4 r a, r | a,1:\\< |")
    P("p2", 40, "bd1:\\p\\< |")

    # ---------- Var. 8: унисон басов, удары на слабых долях ----------
    P("fg", 41, "e,2.(\\f f,4 | a,2 b,2) | c1( | b,2. f,4 | e,1) |", arts_add=["marc"])
    P("bb db bn3", 41, VB.replace("e,2.(", "e,2.(\\f", 1), arts_add=["marc"])
    P("bk bnb", 41, VB_LOW.replace("e,,2.(", "e,,2.(\\f", 1), arts_add=["marc"])
    P("timp", 41, "e,2.->\\f f,4-> | a,2-> b,2-> | a,1:-> | b,2.-> f,4-> | e,1:-> |")
    hits = ("r8 <e' a' d''>8->\\f r4 r8 q-> q-> r | <a' d'' g''>4-> r8 q8-> r4 q4-> | "
            "r4 <g' c'' f''>8-> q-> r8 q-> r4 | <f' b' e''>8-> r q-> r r q-> q4-> | <e' b' e''>2-> r2 |")
    P("bs", 41, hits.replace("<e' a' d''>", "<a d' e'>").replace("<a' d'' g''>", "<a d' g'>")
      .replace("<g' c'' f''>", "<c' f' g'>").replace("<f' b' e''>", "<b e' f'>").replace("<e' b' e''>", "<b e' e'>")
      .replace("<b e' e'>", "<b e'>"))
    P("bn1", 41, hits)
    P("bn2", 41, hits.replace("<e' a' d''>", "<e' a'>").replace("<a' d'' g''>", "<a' d''>")
      .replace("<g' c'' f''>", "<g' c''>").replace("<f' b' e''>", "<f' b'>").replace("<e' b' e''>", "<e' b'>"))
    P("dp1", 41, hits.replace("<e' a' d''>", "<a' d''>").replace("<a' d'' g''>", "<d'' g''>")
      .replace("<g' c'' f''>", "<c'' f''>").replace("<f' b' e''>", "<b' e''>").replace("<e' b' e''>", "<b' e''>"))
    P("dp2", 41, hits.replace("<e' a' d''>", "<e' a'>").replace("<a' d'' g''>", "<a' d''>")
      .replace("<g' c'' f''>", "<g' c''>").replace("<f' b' e''>", "<f' b'>").replace("<e' b' e''>", "<e' b'>"))
    P("p2", 41, "bd4->\\f r2. | bd4-> r2. | bd4-> r2. | bd4-> r2. | <bd tt>2->\\f r2 |")

    # ---------- Var. 9: свет в глубине ----------
    P("dp1 dp2", 46, "e''2.(\\pp f''4 | a''2 b''2 | c'''1 | b''2. f''4 | e''1) |", trem=True)
    P("fl", 46, "r1 | r2 r4 e'''4(\\ppp | e'''1 | d'''2. c'''4 | b''1) |")
    P("bn2", 46, "<g' b'>2.\\ppp <a' c''>4 | <a' c''>2 <g' d''>2 | <g' e''>1 | <g' d''>2. <a' c''>4 | <gis' b'>1 |")
    P("gz", 46, "<e' b'>1\\pp | r1 | <c' g' c''>1 | r1 | <e' b' e''>1 |")
    P("bk", 50, "e,,1:\\pp\\< |")
    P("p2", 50, "bd1:\\ppp\\< |")

    # ---------- Var.10: Grave 3/2 — увеличение ----------
    aug = "e,1(\\f f,2 | a,2. b,2. | c1. | b,1 f,2 | e,1.) |"
    P("bb db bn3", 51, aug, arts_add=["ten"])
    P("fg", 51, "e,1(\\f f,2 | a,2. b,2.) | c1. | b,1( f,2) | e,1. |")
    P("bk bnb", 51, "e,,1(\\f f,,2 | a,,2. b,,2. | c,1. | b,,1 f,,2 | e,,1.) |")
    top = "r2 b'2(\\f e''2 | f''2. a''2.) | b''1. | a''1( g''2) | e''1. |"
    P("dp1", 51, top, trem=True)
    P("ob cl", 51, top)
    P("fl", 51, "r2 b''2(\\f e'''2 | f'''2. a'''2.) | b'''1. | a'''1( g'''2) | e'''1. |")
    P("dp2", 51, "r2 g'2:\\f b'2: | a'2.: c''2.: | e''1.: | c''1: b'2: | b'1.: |")
    P("da", 51, "e'2:\\f g'2: g'2: | c'2.: e'2.: | g'1.: | f'1: d'2: | gis'1.: |")
    P("bs", 51, "<e' g' b'>2\\f q q | <f' a' c''>2. <d' g' b'>2. | <e' g' c''>2 q q | <c' f' a'>1 <d' g' b'>2 | <e' gis' b'>1.: |")
    P("ba", 51, "<e b>2\\f q q | <f c'>2. <g d'>2. | <g c'>2 q q | <f c'>1 <g d'>2 | <e b>1. |")
    P("bn1", 51, "<g' b'>1.\\f | <a' c''>2. <g' b'>2. | <g' c'' e''>1. | <f' a' c''>1 <g' b' d''>2 | <gis' b' e''>1. |")
    P("bn2", 51, "<e' g'>1.\\f | <f' a'>2. <d' g'>2. | <e' g'>1. | <c' f'>1 <d' g'>2 | <e' gis'>1. |")
    P("timp", 51, "e,1:\\f f,2 | a,2. b,2. | a,1.: | b,1 f,2 | e,1.:\\> |")
    P("p2", 51, "bd2->\\f r1 | bd2-> r1 | <bd tt>2->\\ff r1 | bd2-> r1 | tt1.\\f |")
    P("p3", 53, "sc1.:\\f | r1. | r1. |")
    P("gkr", 51, "b'16(\\f e'' g'' b'' e''' b'' g'' e'' b''2) r2 | r1. | "
                 "c''16( e'' g'' c''' e''' c''' g'' e'' c'''2) r2 | r1. | <e'' gis'' b'' e'''>1. |")
    P("gkl", 51, "e,1\\f f,2 | a,2. b,2. | c1. | b,1 f,2 | e,1. |", oct=1)

    # ---------- Кода: E–F сжимается в громовой пульс, E→D, зерно Перуна ----------
    P("bk", 56, "e,,4->\\mp f,,-> e,,-> f,,-> | e,,4-> f,,-> e,,-> f,,-> | e,,8-> f,, e,,-> f,, e,,-> f,, e,,-> f,, | "
                "e,,8-> f,, e,,-> f,, e,,-> f,, e,,-> f,, | e,,8\\< f,, e,, d, e,, f,, e,, d, | e,,8 f,, e,, d, e,, f,, e,, d, | "
                "d,1->\\f | d,4-> e,-> g,-> a,-> | d,1:\\ff | d,1:\\ff |".replace("d,", "d,").replace("e,,8 f,, e,, d,", "e,,8 f,, e,, d,"))
    P("bnb", 56, "<e,, b,,>1\\p | q1 | q1 | q1\\< | e,,2 d,2 | e,,2 d,2 | d,1\\f | d,4-> e,-> g,-> a,-> | d1\\ff~ | d1 |"
      .replace("<e,, b,,>", "<e,, b,,>"))
    P("timp", 56, "e,4->\\mp f, e, f, | e,4-> f, e, f, | e,8-> f, e, f, e,-> f, e, f, | e,8-> f, e, f, e,-> f, e, f, | "
                  "e,8\\< f, e, d, e, f, e, d, | e,8 f, e, d, e, f, e, d, | d,1:\\f | d,4-> e,-> r a,-> | d,1:\\ff | d,1:\\ff |")
    P("db bb fg", 63, "d4->\\ff e-> g-> a-> | d'2-> r2 | r1 |")
    P("db bb", 62, "d1:\\f |")
    P("fg", 62, "d1\\f |")
    P("da", 56, "f'1:\\pp | e'1: | f'1:\\< | e'1: | f'1:\\mp | e'2: d'2: | d'1:\\f | r1 | a1:\\ff | a1: |")
    P("dp2", 58, "b'1:\\pp\\< | c''1: | b'2: a'2: | b'2: a'2: | a'1:\\f | r1 | d''1:\\ff | d''1: |")
    P("dp1", 60, "e''1:\\p\\< | f''2: e''2: | e''1:\\f | r1 | a''1:\\ff | a''1:\\ff |")
    P("bs", 60, "<e' b'>8\\mp\\< q q q q q q q | <f' a'>8 q q q <e' a'> q q q | <d' a'>2->\\f r2 | r1 | <d' a'>1:\\ff | q1: |")
    P("bn1 bn2", 62, "<d' a'>1\\f | r1 | <d' a' d''>1\\ff | <d' a' d''>1\\ff |")
    P("p2", 56, "r1 | r1 | r1 | bd1:\\ppp\\< | bd1: | bd1: | bd2->\\f r2 | r1 | <bd tt>1:\\ff | bd1:\\ff |")
    P("p3", 64, "sc1:\\f\\< | sc1:\\ff |")
    return mv
