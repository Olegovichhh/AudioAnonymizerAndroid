#!/usr/bin/env python3
"""Preview audio render of output/Medley_Orchestra_Logic.mid with FluidSynth + GM soundfont.

Render-only copies get GM programs / CC7 balance (the Logic MIDI stays program-free).
Tracks are split into groups with unique channels (16-channel limit), rendered separately and mixed.
Usage: python3 build/render_audio.py [tempo_factor ...]   (default: 1.0 1.05)
Output: intermediate/render/medley_render_x<factor>.wav (+ .mp3)
"""
import subprocess, sys, wave
from pathlib import Path
import mido
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'output' / 'Medley_Orchestra_Logic.mid'
OUT = ROOT / 'intermediate' / 'render'
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
SR = 44100
DRUMS = {'33 RHY Drum Kit', '24 PRC Orchestral Percussion', '40 RHY Aux Percussion'}
# (GM program, CC7 volume)
GM = {'Piccolo': (72, 84), 'Flute': (73, 96), 'Oboe': (68, 96), 'English Horn': (69, 96), 'Bass Clarinet': (71, 92),
      'Clarinet': (71, 96), 'Bassoon': (70, 96), 'Horn': (60, 92), 'Trumpet': (56, 90), 'Bass Trombone': (57, 92),
      'Trombone': (57, 92), 'Tuba': (58, 96), 'Timpani': (47, 104), 'Tubular Bells': (14, 80), 'Concert Piano': (0, 92),
      'Harp': (46, 96), 'Violin I': (48, 108), 'Violin II': (48, 100), 'Viola': (48, 98), 'Cello': (48, 104),
      'Contrabass': (43, 104), 'Electric Bass': (33, 100), 'Electric Guitar': (29, 72), 'Acoustic Guitar': (25, 84),
      'Pop Keys': (4, 80), 'Synth Lead': (81, 74), 'Synth Pad': (89, 70)}
DRUM_VOL = {'33 RHY Drum Kit': 100, '24 PRC Orchestral Percussion': 92, '40 RHY Aux Percussion': 78}

def prog(name):
    for k, v in GM.items():
        if k in name:
            return v
    raise KeyError(name)

def group_files(factor):
    mf = mido.MidiFile(SRC)
    cond = mido.MidiTrack()
    for m in mf.tracks[0]:
        if m.type == 'set_tempo':
            m = m.copy(tempo=int(round(m.tempo / factor)))
        cond.append(m)
    pitched = [t for t in mf.tracks[1:] if t.name not in DRUMS]
    drums = [t for t in mf.tracks[1:] if t.name in DRUMS]
    chans = [c for c in range(16) if c != 9]
    groups = [pitched[i:i + 15] for i in range(0, len(pitched), 15)]
    files = []
    for gi, grp in enumerate(groups):
        out = mido.MidiFile(type=1, ticks_per_beat=mf.ticks_per_beat)
        out.tracks.append(cond)
        members = [(t, chans[i]) for i, t in enumerate(grp)] + ([(t, 9) for t in drums] if gi == 0 else [])
        for t, ch in members:
            nt = mido.MidiTrack()
            if ch == 9:
                vol = DRUM_VOL[t.name]; nt.append(mido.Message('control_change', channel=9, control=7, value=vol, time=0))
            else:
                p, vol = prog(t.name)
                nt.append(mido.Message('program_change', channel=ch, program=p, time=0))
                nt.append(mido.Message('control_change', channel=ch, control=7, value=vol, time=0))
            for m in t:
                if hasattr(m, 'channel'):
                    m = m.copy(channel=ch)
                nt.append(m)
            out.tracks.append(nt)
        f = OUT / f'grp{gi}_x{factor:g}.mid'
        out.save(f); files.append(f)
    return files

def read_wav(p):
    with wave.open(str(p)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return a.reshape(-1, w.getnchannels())

def render(factor):
    OUT.mkdir(parents=True, exist_ok=True)
    mix = None
    for f in group_files(factor):
        wf = f.with_suffix('.wav')
        subprocess.run(['fluidsynth', '-ni', '-g', '0.35', '-r', str(SR), '-R', '1', '-C', '1',
                        '-o', 'synth.reverb.room-size=0.6', '-o', 'synth.reverb.level=0.5',
                        '-F', str(wf), SF2, str(f)], check=True, capture_output=True)
        a = read_wav(wf)
        if mix is None:
            mix = a
        else:
            n = max(len(mix), len(a))
            mix = np.pad(mix, ((0, n - len(mix)), (0, 0))) + np.pad(a, ((0, n - len(a)), (0, 0)))
        wf.unlink()
    # cut 2 s after the final cut-off (198:3.5) with a 1.5 s fade (keeps the x1.05 file under Suno's 360 s), normalize to -1 dBFS
    end = mido.MidiFile(SRC).length / factor
    n = min(len(mix), int((end + 2.0) * SR)); mix = mix[:n]
    fl = int(1.5 * SR); mix[-fl:] *= np.linspace(1, 0, fl)[:, None]
    mix *= 10 ** (-1 / 20) / np.abs(mix).max()
    out = OUT / f'medley_render_x{factor:g}.wav'
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out), '-b:a', '320k', str(out.with_suffix('.mp3'))], check=True)
    print(f'{out.name}: {len(mix) / SR:.2f} s')

if __name__ == '__main__':
    for fac in [float(x) for x in sys.argv[1:]] or [1.0, 1.05]:
        render(fac)
