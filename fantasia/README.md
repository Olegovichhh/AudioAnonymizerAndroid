# Фантазия «Сон о сиреневой луне» — генератор MIDI

План: `PLAN.md`. Источник: `source.mid`.

```
pip install -r requirements.txt
python3 analysis/extract.py          # Фаза 1: melody.json, counterline.json
python3 src/build_particella.py      # Фаза 3: out/particella.mid, out/PARTICELLA_NOTES.md
python3 checks/validate.py           # проверки -> out/VALIDATION_particella.md
```

Структура: `src/model.py` (модель, таймлайн), `src/harmony.py` (аккорды, голосоведение), `src/motifs.py` (M1–M5, трансформации, новые темы),
`src/texture.py` (фактура, темп), `src/sections/s0N_*.py` (разделы I–VI и каденция), `src/form.py` (форма), `src/smf.py` (запись SMF).
Результаты — в `out/`, решения — `out/DECISIONS.md`.

```
python3 src/build_daw.py I II        # Фаза 4: out/Fantasia_DAW_I-II.mid, out/Fantasia_GM16_I-II.mid, out/VALIDATION_DAW_I-II.md
```
Оркестровка: `src/instruments.py` (29 треков, порты/каналы), `src/orchestrate.py`, `src/expression.py`, `src/gm16.py`.
