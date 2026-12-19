#!/usr/bin/env python3
"""Our own audio recordings of hosted editions (docs/SELF-HOSTING.md). Not part of npm run build.

    python3 tools/build_audio.py --work orthodoxy --voice bm_george --limit 1        # one chapter, to listen
    python3 tools/build_audio.py --work orthodoxy --voice bm_george --upload --record # whole book to R2 and the site data

For each chapter page (or a part of about 5,000 words where an edition has no chapter map) the tool speaks the section title
and the hosted text with an open-weight voice, encodes a 64 kbps mono MP3, and writes a playlist in the same shape as
data/librivox/<id>.json (`data/audio/<id>.json`). `--record` adds the recording to `data/audio.json` and `data/audio.js`
(window.BC_AUDIO), which the Listen dock reads before LibriVox. Works with our own audio no longer show LibriVox links.

Voices: Kokoro (Apache-2.0; narrators chosen December 18 to 19, 2026: Fable, Daniel, Isabella, and Bella), run on the
home PC GPU; `--backend piper --model VOICE.onnx` is the CPU fallback used for tests. Every recording is labelled as a
synthetic voice. MP3s go to R2 under a content-hashed key (audio/<work>-<edition>.<voice>.<NN>.<sha12>.mp3, immutable).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
FILES = 'https://files.bibliothecacatholica.com/'
VOICES = {  # voice id -> (name shown, Kokoro language code): every British Kokoro voice, so the narrators can change
    'bm_fable': ('Fable', 'b'), 'bm_daniel': ('Daniel', 'b'), 'bm_george': ('George', 'b'), 'bm_lewis': ('Lewis', 'b'),
    'bf_isabella': ('Isabella', 'b'), 'bf_emma': ('Emma', 'b'), 'bf_alice': ('Alice', 'b'), 'bf_lily': ('Lily', 'b'),
    'af_bella': ('Bella', 'a'),  # American; the fourth narrator
}
PART_WORDS = 5000
CACHE = 'public, max-age=31536000, immutable'


def split_text(raw):
    """Same blocks as splitText() in scripts/library.js (tools/build_text_pages.py)."""
    return [p.strip() for p in re.split(r'\n\s*\n', raw.replace('\r', '')) if p.strip()]


def speakable(block):
    """One block as it is read aloud: emphasis marks, footnote markers, and dashes made speakable. Words are not changed."""
    s = re.sub(r'\[(?:Footnote|Illustration|Transcriber)[^\]]*\]', ' ', block, flags=re.I)
    s = re.sub(r'\[\d+\]', ' ', s)
    s = re.sub(r'[_*]', '', s)
    s = s.replace('\u2014', ', ').replace('\u2013', ' to ').replace('--', ', ')
    return re.sub(r'\s+', ' ', s).strip()


def roman_to_int(num):
    """'IV' -> 4 so Kokoro says "Chapter four", not letters; anything that is not a roman numeral is returned unchanged."""
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    if not num or any(c not in vals for c in num):
        return num
    total = 0
    for c, nxt in zip(num, num[1:] + ' '):
        total += -vals[c] if nxt in vals and vals[nxt] > vals[c] else vals[c]
    return str(total)


def sections(work_id, edition, blocks, text_pages):
    """[(title, [block, ...])]: chapter pages when the edition has a map, else parts of about PART_WORDS words."""
    tp = (text_pages.get('works') or {}).get(work_id)
    if tp and tp.get('edition') == edition['id'] and tp.get('items'):
        out = []
        for it in tp['items']:
            body = blocks[it['start']:it['end'] + 1]
            lead = (tp.get('noun', 'Chapter') + ' ' + roman_to_int(it['num']) + '. ' if tp.get('kind') == 'ch' and it.get('num') else '') + it['title']
            out.append((it['title'], [lead + '.'] + body))
        return out
    out, cur, n = [], [], 0
    for b in blocks:
        cur.append(b)
        n += len(b.split())
        if n >= PART_WORDS:
            out.append(cur)
            cur, n = [], 0
    if cur:
        out.append(cur)
    return [('Part %d' % (i + 1), c) for i, c in enumerate(out)]


class Kokoro:
    def __init__(self, voice):
        from kokoro import KPipeline
        import numpy
        self.np, self.voice = numpy, voice
        self.pipe = KPipeline(lang_code=VOICES[voice][1])
        self.rate = 24000

    def wav(self, paragraphs, path):
        import soundfile
        chunks = []
        gap = self.np.zeros(int(self.rate * 0.45), dtype='float32')
        for p in paragraphs:
            for _, _, audio in self.pipe(p, voice=self.voice, speed=0.95):
                chunks.append(audio.numpy() if hasattr(audio, 'numpy') else audio)
            chunks.append(gap)
        soundfile.write(str(path), self.np.concatenate(chunks), self.rate)


class Piper:
    def __init__(self, model, speaker=None):
        from piper import PiperVoice, SynthesisConfig
        self.v = PiperVoice.load(model)
        sid = None
        if speaker is not None:
            m = self.v.config.speaker_id_map
            sid = m[speaker] if speaker in m else int(speaker)
        self.cfg = SynthesisConfig(speaker_id=sid)

    def wav(self, paragraphs, path):
        with wave.open(str(path), 'wb') as w:
            first = True
            for p in paragraphs:
                for c in self.v.synthesize(p, syn_config=self.cfg):
                    if first:
                        w.setnchannels(1), w.setsampwidth(2), w.setframerate(c.sample_rate)
                        first = False
                    w.writeframes(c.audio_int16_bytes)


def encode(wav, mp3):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(wav), '-ac', '1', '-b:a', '64k', str(mp3)], check=True)


def seconds(mp3):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(mp3)],
                         check=True, capture_output=True, text=True).stdout
    return round(float(out))


def clock(total):
    h, m = divmod(total // 60, 60)
    return '%d:%02d:%02d' % (h, m, total % 60)


def record(rec, playlist):
    """Write the playlist and add the recording to data/audio.json and data/audio.js."""
    (ROOT / 'data/audio').mkdir(exist_ok=True)
    (ROOT / 'data/audio' / (rec['id'] + '.json')).write_text(json.dumps(playlist, ensure_ascii=False, indent=1) + '\n')
    p = ROOT / 'data/audio.json'
    data = json.loads(p.read_text()) if p.exists() else {'note': 'Generated by tools/build_audio.py: our own synthetic-voice recordings of hosted editions.', 'work': {}}
    lst = [r for r in data['work'].get(rec['work'], []) if r['id'] != rec['id']] + [rec]
    data['work'][rec['work']] = sorted(lst, key=lambda r: r['id'])
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    (ROOT / 'data/audio.js').write_text('window.BC_AUDIO=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--work', required=True)
    ap.add_argument('--voice', default='auto', help='a Kokoro voice id, or auto: the narrator tools/audio_voice.py assigns to this work')
    ap.add_argument('--backend', choices=['kokoro', 'piper'], default='kokoro')
    ap.add_argument('--model', help='Piper voice .onnx')
    ap.add_argument('--speaker')
    ap.add_argument('--limit', type=int, help='only the first N sections (to listen before running a whole book)')
    ap.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'bc-audio-build'))
    ap.add_argument('--resume', action='store_true', help='keep chapters whose MP3 already exists in --out (a stopped run continues)')
    ap.add_argument('--from-dir', action='store_true', help='make no audio: take the NN.mp3 files already in --out/<work>, upload them, and record (for MP3s rendered on another machine)')
    ap.add_argument('--upload', action='store_true', help='PUT each MP3 to R2 (needs CLOUDFLARE_API_TOKEN)')
    ap.add_argument('--record', action='store_true', help='write the playlist and data/audio.json and .js')
    a = ap.parse_args(argv)

    lib = json.loads((ROOT / 'data/library.json').read_text())
    work = next((w for w in lib['works'] if w['id'] == a.work), None)
    ed = work and next((e for e in work['editions'] if e.get('text') and not e.get('retired')), None)
    if not ed:
        sys.exit('no hosted edition for ' + a.work)
    if a.voice == 'auto':
        from audio_voice import voice_for
        a.voice = voice_for(work)
    text_pages = json.loads((ROOT / 'data/text-pages.json').read_text())
    blocks = split_text((ROOT / ed['text']).read_text(encoding='utf-8'))
    secs = sections(a.work, ed, blocks, text_pages)[:a.limit]
    name = VOICES.get(a.voice, (a.voice, ''))[0]
    engine = None
    out = Path(a.out) / a.work
    out.mkdir(parents=True, exist_ok=True)
    client = None
    if a.upload:
        import r2_upload
        client = r2_upload.client_from_env(json.loads((ROOT / 'data/r2-manifest.json').read_text()))
    rid = 'bc-%s-%s' % (a.work, a.voice)
    tracks, total = [], 0
    for i, (title, body) in enumerate(secs, 1):
        paras = [t for t in (speakable(b) for b in body) if t]
        wav, mp3 = out / ('%02d.wav' % i), out / ('%02d.mp3' % i)
        if a.from_dir and not mp3.exists():
            sys.exit('--from-dir: missing ' + str(mp3))
        if not (a.from_dir or (a.resume and mp3.exists())):
            if engine is None:
                engine = Kokoro(a.voice) if a.backend == 'kokoro' else Piper(a.model, a.speaker)
            engine.wav(paras, wav)
            encode(wav, mp3)
            wav.unlink()
        secs_n = seconds(mp3)
        total += secs_n
        data = mp3.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        key = 'audio/%s-%s.%s.%02d.%s.mp3' % (a.work, ed['id'], a.voice, i, digest[:12])
        if client:
            client.put(key, data, 'audio/mpeg', CACHE)
            got, n, ctype, cache = client.get(key)
            if got != digest or n != len(data):
                sys.exit('verification failed after upload: ' + key)
        t = {'n': i, 't': title, 'mp3': FILES + key, 's': secs_n, 'r': name + ' (synthetic voice)'}
        tracks.append(t)
        print('%02d %-50s %6ds %s' % (i, title[:50], secs_n, 'uploaded' if client else 'local'))
    rec = {'id': rid, 'work': a.work, 'edition': ed['id'], 'title': 'Read by %s (synthetic voice)' % name, 'voice': a.voice,
           'url': '/work/%s/' % a.work, 'lang': 'English', 'time': clock(total), 'tracks': len(tracks), 'own': True}
    playlist = {'id': rid, 'title': rec['title'], 'url': rec['url'], 'sections': tracks}
    if a.record:
        if not client:
            sys.exit('--record needs --upload: the playlist must point at files that are on R2')
        if len(tracks) < len(sections(a.work, ed, blocks, text_pages)):
            sys.exit('--record needs the whole book (no --limit)')
        record(rec, playlist)
        print('recorded', rid, rec['time'])
    else:
        (out / 'playlist.json').write_text(json.dumps(playlist, ensure_ascii=False, indent=1) + '\n')
        print('playlist at', out / 'playlist.json')


if __name__ == '__main__':
    main()
