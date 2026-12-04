"""Состав и MIDI-раскладка (PLAN §5.2). Каналы 1-based, как в плане; порт 0/1."""
from collections import namedtuple

Instr = namedtuple('Instr', 'name program port channel lo hi poly pan vol family')

INSTR = [
    Instr('Piccolo',         72, 0, 1,  74, 108, 1, 0,   90, 'ww'),
    Instr('Flutes 1-2',      73, 0, 2,  60, 96,  2, -5,  90, 'ww'),
    Instr('Oboes 1-2',       68, 0, 3,  58, 91,  2, 5,   90, 'ww'),
    Instr('Clarinets 1-2',   71, 0, 4,  50, 91,  2, -8,  90, 'ww'),
    Instr('Bassoons 1-2',    70, 0, 5,  34, 72,  2, 8,   90, 'ww'),
    Instr('Alto Sax 1-2',    65, 0, 6,  49, 81,  2, -10, 88, 'sax'),
    Instr('Tenor Sax 1-2',   66, 0, 7,  44, 76,  2, 0,   88, 'sax'),
    Instr('Baritone Sax',    67, 0, 8,  36, 69,  1, 10,  88, 'sax'),
    Instr('Horns 1-4',       60, 0, 9,  34, 77,  4, -25, 90, 'brass'),
    Instr('Drum Kit',        40, 0, 10, 27, 87,  6, 0,   85, 'kit'),
    Instr('Trumpets 1-3',    56, 0, 11, 54, 82,  3, 10,  90, 'brass'),
    Instr('Trombones 1-3',   57, 0, 12, 40, 72,  3, 25,  90, 'brass'),
    Instr('Tuba',            58, 0, 13, 28, 58,  1, 30,  90, 'brass'),
    Instr('Timpani',         47, 0, 14, 40, 57,  2, 0,   95, 'perc'),
    Instr('Harp',            46, 0, 15, 24, 103, 8, -50, 95, 'pluck'),
    Instr('Piano Solo',      0,  0, 16, 21, 108, 16, 0,  110, 'solo'),
    Instr('Percussion',      48, 1, 10, 27, 87,  4, 0,   85, 'kit'),
    Instr('Celesta',         8,  1, 1,  60, 108, 6, -30, 95, 'pluck'),
    Instr('Vibraphone',      11, 1, 2,  53, 89,  4, 20,  90, 'pluck'),
    Instr('Guitar (nylon)',  24, 1, 3,  40, 83,  6, 15,  85, 'rhythm'),
    Instr('Bass Guitar',     35, 1, 4,  28, 60,  1, 0,   95, 'rhythm'),
    Instr('Violin Solo',     40, 1, 5,  55, 103, 2, -20, 110, 'solo'),
    Instr('Violins I',       48, 1, 6,  55, 103, 4, -40, 100, 'str'),
    Instr('Violins II',      48, 1, 7,  55, 96,  4, -15, 100, 'str'),
    Instr('Violas',          48, 1, 8,  48, 88,  4, 15,  100, 'str'),
    Instr('Cellos',          48, 1, 9,  36, 76,  4, 35,  100, 'str'),
    Instr('Contrabasses',    48, 1, 11, 28, 55,  2, 45,  100, 'str'),
    Instr('Strings Pizz',    45, 1, 12, 28, 96,  8, 0,   100, 'str'),
    Instr('Strings Trem',    44, 1, 13, 28, 96,  8, 0,   100, 'str'),
]
BY_NAME = {i.name: i for i in INSTR}
WINDS = {i.name for i in INSTR if i.family in ('ww', 'sax', 'brass')}
