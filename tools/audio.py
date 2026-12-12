"""Render Caldera Command's original score and effects. Requires numpy, scipy and ffmpeg."""
from pathlib import Path
import subprocess
import wave

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1] / 'games/CalderaCommand.sdd/sounds'
SR = 44100
TAU = np.pi * 2
# Pin the score's original PCG64 stream position independently of SFX changes.
rng = np.random.default_rng(2104)
rng.bit_generator.advance(731177)


def times(length):
    return np.arange(round(length * SR)) / SR


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def tone(freq, t, phase=0):
    return np.sin(TAU * freq * t + phase)


def sweep(t, start, end, decay):
    return tone(end, t, TAU * (start - end) * decay * (1 - np.exp(-t / decay)))


def env(t, decay, attack=.002):
    return -np.expm1(-t / attack) * np.exp(-t / decay)


def band(a, low, high):
    return signal.sosfilt(signal.butter(2, [low, high], 'bandpass', fs=SR, output='sos'), a)


def hiss(t, low, high, source=rng):
    noise = band(source.standard_normal(t.shape), low, high)
    return noise / np.std(noise)


def fade(a, length=.008):
    n = min(len(a), round(length * SR))
    a[-n:] *= np.linspace(1, 0, n)
    return a


def bell(t, f):
    # Each upper partial decays more quickly than the last.
    return (tone(f, t) * env(t, .28) + .36 * tone(f * 2.01, t) * env(t, .13)
            + .16 * tone(f * 3.56, t) * env(t, .052)
            + .17 * tone(f * .5, t) * env(t, .19))


def effect(name, a, peak=.79, drive=.4):
    a = band(a, 32, 14300)
    # Soft transients with a peak margin for OpenAL mixing.
    a = fade(np.tanh(a * (drive / max(.1, a.std()))))
    a *= peak / abs(a).max()
    with wave.open(str(ROOT / (name + '.wav')), 'wb') as fp:
        fp.setparams((1, 2, SR, 0, 'NONE', 'NONE'))
        fp.writeframes(np.round(32767 * a).astype('<i2').tobytes())


def effects():
    ui = np.random.default_rng(2104)
    t = times(.085)
    effect('click', .7 * sweep(t, 2100, 830, .003) * env(t, .012, .0005)
           + .3 * hiss(t, 980, 6500, ui) * env(t, .008), .40)
    t = times(.21)
    effect('order', (sweep(t, 330, 555, .019) + .35 * tone(1109, t)) * env(t, .036)
           + .28 * bell(np.maximum(t - .057, 0), 831), .51)
    # Related major/minor phrases for the command interface.
    for key, notes, spacing, tail in [
        ('ready', [66, 73], .094, .39),
        ('capture', [69, 73, 76, 78], .103, .59),
        ('lost', [69, 65, 61], .129, .56),
        ('win', [54, 61, 66, 69, 73, 78, 81, 85], .175, 1.08),
        ('defeat', [61, 57, 56, 52, 49], .305, 1.09),
    ]:
        t = times(spacing * len(notes) + tail)
        a = np.zeros_like(t)
        for i, note in enumerate(notes):
            dt = np.maximum(0, t - i * spacing)
            f = hz(note)
            a += .62 * bell(dt, f)
            a += .34 * tone(.5 * f, dt) * env(dt, tail * .6, .054)
            a += .22 * tone(f * 1.003, dt) * env(dt, tail * .4, .024)
        effect(key, fade(a, .15), .72)
    t = times(.91)
    a = (sweep(t, 90, 430, .34) + .4 * sweep(t, 218, 864, .34)) * env(t, .43, .15)
    t2 = np.maximum(t - .42, 0)
    a += (sweep(t2, 285, 62, .044) + .39 * hiss(t, 740, 1850, ui)) * env(t2, .125)
    effect('deploy', fade(a, .12))


def reflections(sound, first, gain):
    """Short, progressively darker returns from the valley walls."""
    mixed = sound.copy()
    for ratio, weight, cutoff in [(1, 1, 3650), (1.18, .49, 2600), (1.85, .6, 1740),
                                   (2.53, .38, 1260), (3.1, .27, 875)]:
        i = round(SR * ratio * first)
        mixed[i:] += gain * weight * band(sound[:-i], 89, cutoff)
    return mixed


def combat():
    noise = np.random.default_rng(972)

    def crackle(t, count, span):
        # Scatter grit and sparks across the tail. Each impact decays in milliseconds.
        hits = np.zeros_like(t)
        at = noise.uniform(.012, span, count)
        hits[np.round(at*SR).astype(int)] = noise.uniform(.25, 1, count)*np.exp(-2*at/span)
        dust = signal.lfilter([1], [1, -.993], hits)
        return dust * hiss(t, 1290, 10100, noise)

    def clank(t, pitch):
        # A latch snapping shut excites unrelated resonances in two metal plates.
        a = .64 * hiss(t, 580, 8270, noise) * env(t, .008, .0003)
        for ratio, amount, decay in [(1, .58, .026), (1.63, .35, .037), (2.41, .2, .021),
                                     (3.89, .2, .012), (5.31, .12, .018)]:
            a += amount * tone(pitch*ratio, t) * env(t, decay, .00036)
        return a

    def report(t, bass, tail):
        # A dry snap, broad body and slower sub-bass pressure wave.
        snap = hiss(t, 1250, 9200, noise) * env(t, .011, .00022)
        body = hiss(t, 175, 1590, noise) * env(t, .36*tail, .00065)
        low = hiss(t, bass*.76, bass*2.51, noise) * env(t, tail, .006)
        wave = sweep(t, bass*2.8, bass, .013) * env(t, .81*tail, .0013)
        return snap*.57 + body*.64 + low*.48 + wave*.78

    def finish(name, a, echo, gain, peak):
        effect(name, fade(reflections(a, echo, gain), .066), peak, drive=.28)

    # Fast light units need a crisp onset that clears before the next volley.
    t = times(.268)
    a = report(t, 149, .041)
    a += .52*clank(np.maximum(t-.038, 0), 806)
    a += .26*clank(np.maximum(t-.081, 0), 561)
    finish('pulse', a, .053, .21, .67)

    # An electrical discharge with an abrupt gate closing after the short beam.
    t = times(.49)
    a = report(t, 126, .064)
    gate = np.interp(t, [0, .005, .031, .127, .15], [0, .42, .26, .15, 0])
    a += gate * (hiss(t, 623, 4190, noise) + .56 * hiss(t, 1770, 2030, noise))
    a += .31 * clank(np.maximum(t-.14, 0), 1108) + .62 * crackle(t, 28, .24)
    finish('beam', a, .093, .25, .69)

    t = times(.62)
    a = report(t, 79, .097)
    a += .32 * hiss(t, 410, 3640, noise) * env(t, .076, .007)
    a += .41 * clank(np.maximum(t-.076, 0), 421) + .5 * crackle(t, 34, .3)
    finish('plasma', a, .132, .26, .8)

    t = times(1.13)
    a = report(t, 53, .193)
    a += .54 * report(np.maximum(t-.024, 0), 94, .119)
    a += .45 * clank(np.maximum(t-.171, 0), 334) + .58 * crackle(t, 44, .44)
    finish('siege', a, .185, .32, .85)

    # Tempest volleys play overlapping samples 210 ms apart. The noisy exhaust
    # recedes and loses high frequencies before the next ignition.
    t = times(.71)
    a = .84 * report(t, 116, .061) + .39 * clank(t, 567)
    roar = .58*hiss(t, 110, 620, noise) + .38*hiss(t, 540, 1790, noise)
    roar += .49 * hiss(t, 1350, 7200, noise) * np.exp(-t/.126)
    flutter = np.clip(1 + .17*hiss(t, 14, 39, noise), .5, 1.5)
    a += roar * flutter * env(t, .133, .03)
    finish('launch', a, .134, .18, .64)

    # A single Titan discharge. Recoil schedules the paired shot separately.
    t = times(.82)
    a = report(t, 59, .129)
    a += .59 * sweep(t, 156, 89, .015) * env(t, .091, .007)
    a += .43 * hiss(t, 87, 440, noise) * env(t, .14, .019)
    a += .58 * clank(np.maximum(t-.103, 0), 294)
    a += .35 * clank(np.maximum(t-.164, 0), 504) + .49 * crackle(t, 20, .24)
    finish('thunder', a, .139, .25, .80)

    t = times(1.47)
    a = report(t, 45, .28) + .57 * hiss(t, 38, 147, noise) * env(t, .32, .016)
    for delay in [.042, .115, .248, .453]:
        dt = np.maximum(t-delay, 0)
        a += report(dt, noise.uniform(61, 130), .106) * np.exp(-delay/.27) * .82
    a += .67 * crackle(t, 138, 1.02)
    finish('blast', fade(a, .29), .204, .32, .86)


BEAT = 60 / 96
BAR = 4 * BEAT
LENGTH = round(48 * BAR * SR)


def add(bus, pos, a, level, pan=0):
    """Place a mono voice on the circular stereo mix, including its release."""
    start = round(pos * BEAT * SR) % LENGTH
    n = min(len(a), LENGTH - start)
    for chan, gain in enumerate((np.sqrt(1 - pan), np.sqrt(1 + pan))):
        bus[chan, start:start + n] += a[:n] * (level * gain)
        if n < len(a):
            bus[chan, :len(a)-n] += a[n:] * (level * gain)


def pad(note):
    # Detuned banks of bowed partials with a slow, moving spectral envelope.
    t = times(3 * BAR)
    f = hz(note)
    a = np.zeros_like(t)
    for i, amp in enumerate([1., .43, .24, .11, .083, .033], 1):
        vib = .0015 * f * tone(.21, t, rng.uniform(0, TAU))
        a += amp * tone(f * i * rng.uniform(.998, 1.002), t, vib + rng.uniform(0, TAU))
    return a * np.interp(t, [0, .89, 3.2, 4.88, 7.5], [0, .95, .76, .81, 0])


def lead(note, duration):
    t = times(duration * BEAT + 1.4)
    f = hz(note)
    phase = .136 * tone(4.76, t) + .8 * tone(.45, t)
    a = tone(f, t, phase) + .42 * tone(2.003 * f, t, phase) + .22 * tone(f * 3.001, t)
    return fade(a * env(t, 1.6, .096), 1.35)


def kit():
    t = times(.79)
    kick = np.tanh(1.6 * sweep(t, 164, 46, .024) * env(t, .117, .0005))
    kick += .21 * hiss(t, 1300, 5900) * env(t, .012, .0004)
    snare = hiss(t, 640, 5200) * env(t, .104) * .51 + sweep(t, 392, 176, .025) * env(t, .076)
    hat = hiss(t, 5600, 11600) * env(t, .043, .004)
    tom = sweep(t, 158, 79, .06) * env(t, .16) + .35 * hiss(t, 370, 1170) * env(t, .062)
    return kick, snare, hat, tom


def diffuse(bus):
    wet = np.zeros_like(bus)
    for chan in range(2):
        # Ping-pong dotted echoes, then a diffuse stereo reverb with predelay.
        for i, gain in enumerate([.29, .18, .11, .065], 1):
            wet[chan] += gain * np.roll(bus[(chan+i) % 2], round(.75 * i * SR * BEAT))
        t = times(4.7)
        ir = band(rng.standard_normal(t.shape), 225, 4510) * env(t, .71, .069)
        ir[:round(.03 * SR)] = 0
        ir *= .61 / np.linalg.norm(ir)
        conv = signal.oaconvolve(.71 * bus[chan] + .29 * bus[1-chan], ir)
        wet[chan] += conv[:LENGTH]
        wet[chan, :len(ir)-1] += conv[LENGTH:]
    return wet


def score():
    # Six eight-bar movements. Each voicing lists a bass note, then four pad voices.
    chords = {
        'f': (30, 49, 57, 64, 68),   # F#m9
        'd': (38, 49, 57, 62, 64),   # Dmaj9
        'b': (35, 50, 57, 61, 64),   # Bm11
        'c': (37, 52, 56, 59, 64),   # C#m7
        'e': (40, 47, 56, 61, 66),   # E6/9
        'a': (33, 52, 57, 61, 71),   # Aadd9
        's': (37, 49, 56, 59, 66),   # C#7sus4
    }
    form = 'fdbc' 'bdfe' 'daef' 'defc' 'fdeb' 'debs'
    # The rising fifth of the opening returns one octave higher over the final pulse.
    melody = [
        [(4, 61, 2), (7, 68, 1), (10, 66, 3), (20, 64, 2), (24, 61, 4)],
        [(2, 62, 2), (6, 64, 1), (9, 69, 4), (16, 68, 3), (21, 66, 1), (24, 61, 4)],
        [(0, 69, 3), (4, 73, 1), (6, 76, 3), (11, 73, 2), (16, 71, 3), (19, 68, 2),
         (22, 66, 1), (24, 68, 3), (27, 66, 4)],
        [(3, 61, 4), (10, 59, 3), (16, 57, 3), (20, 61, 3), (26, 56, 4)],
        [(0, 73, 3), (4, 80, 1), (7, 78, 2), (11, 76, 3), (16, 71, 2), (19, 73, 3),
         (24, 74, 2), (28, 73, 2), (30, 69, 1)],
        [(0, 66, 3), (7, 64, 4), (16, 62, 3), (21, 61, 1), (24, 59, 2)],
    ]
    space = np.zeros((2, LENGTH), dtype='f')
    dry = np.zeros_like(space)
    kick, snare, hat, tom = kit()
    for section, phrase in enumerate(melody):
        offset = section * 32
        intensity = [.15, .59, .85, .23, 1., .56][section]
        for start, note, length in phrase:
            add(space, offset + start, lead(note, length), .096 + .055*intensity, -.11)
            add(space, offset + start, bell(times(1.84), hz(note + 12)), .066, .28)
        # Filtered air sweeps bridge each phrase.
        t = times(5.6)
        for p in [-.8, .8]:
            swell = hiss(t, 820, 4880) * np.interp(t, [0, 2.5, 4.87, 5.6], [0, .13, 1, 0])
            add(space, offset-8, swell, .027*intensity, p)
        for j in range(4):
            root, *notes = chords[form[section*4+j]]
            beat = offset + 8*j
            for note, p in zip(notes, [-.54, .67, -.4, .26]):
                add(space, beat - .64, pad(note), .064, p)
            t = times(8 * BEAT)
            base = tone(hz(root), t) + .47*tone(2*hz(root), t) + .19*tone(3*hz(root), t)
            base *= np.interp(t, [0, .31, 4.7, 5], [0, 1, .8, 0])
            add(dry, beat, base, .178)
            # Muted octaves, evolving sixteenth-note figures, sparse glass reflections.
            for i, step in enumerate([0, 3, 6, 7, 10, 12, 15]):
                if section in (0, 3) or section == 5 and j > 1:
                    break
                t = times(.58)
                f = hz(root + (24 if step in (7,15) else 12))
                pulse = np.tanh(tone(f, t) + .47*tone(2*f, t) + .23*tone(3*f, t))
                add(dry, beat + step/2, pulse * env(t, .119), .2*intensity)
            for k in range(16):
                if section == 5 and j > 1 or rng.random() > .18 + intensity*.75:
                    continue
                n = notes[[0,2,1,3,2,1,3,1][k%8]] + 12
                t = times(1.1)
                voice = tone(hz(n), t, .81*tone(hz(n)*2, t)*np.exp(-t/.052)) * env(t, .121)
                add(space, beat+k/2, voice, rng.uniform(.039,.089), .65*np.sin(k*1.6))
            for k in range(2):
                bar = beat + k*4
                if section == 0 or section == 5 and j > 1:
                    continue
                if section == 3:
                    add(space, bar, tom, .105)
                    continue
                for count in ([0, 1.5, 3] if k == 0 else [0, 1.5, 2.75, 3.5]):
                    add(dry, bar + count, kick, .38*intensity*(1 if count==0 else .74))
                add(dry, bar+2, snare, .18*intensity)
                add(space, bar+2, snare, .09*intensity)
                for pos in [.5, 1.25, 1.5, 2.5, 3.5, 3.75]:
                    add(dry, bar+pos, hat, intensity*rng.uniform(.021,.05), rng.uniform(-.5,.5))
                if j % 2 and k:
                    for count in [2.75,3.25,3.5]:
                        add(space, bar + count, tom, intensity*.14, rng.uniform(-.3,.3))
    mix = dry + space + diffuse(space)
    mix = np.tanh(mix * 1.03)
    mix *= .82 / np.max(abs(mix))
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',
                    '-map_metadata','-1','-c:a','libvorbis','-q:a','5','-fflags','+bitexact',
                    '-flags:a','+bitexact',str(ROOT/'caldera.ogg')],
                   input=mix.T.astype('<f4').tobytes(), check=True)


if __name__ == '__main__':
    ROOT.mkdir(exist_ok=True, parents=True)
    effects()
    combat()
    score()
