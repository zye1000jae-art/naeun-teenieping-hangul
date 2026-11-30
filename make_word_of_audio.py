# -*- coding: utf-8 -*-
"""티니핑 한글 - '유채꽃의 유' 처럼 단어+조사+첫글자 안내 음성 100개 만들기 (v13)

기존 word-*.mp3 와 같은 목소리·같은 후처리:
  ko-KR-SunHiNeural, rate=+0%, pitch=+0Hz 96kbps 로 받아
  무음 다듬기 -> highpass 80 -> 페이드 -> 앞여백 40ms -> 꼬리 무음 200ms
  -> 발화 -20dB RMS 통일 -> -4dB 리미터 -> 44.1kHz 128kbps 모노 MP3

출력: /workspace/work/teenieping/audio/wordof-<slug>.mp3
"""
import asyncio
import array
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, '/workspace/work/teenieping-audio/edgetts96')
sys.path.insert(0, '/workspace/work/teenieping-audio')
import edge_tts  # noqa: E402

FFDIR = '/workspace/.local/ffmpeg/ffmpeg-7.0.2-amd64-static'
FFMPEG = os.path.join(FFDIR, 'ffmpeg')
OUT = '/workspace/work/teenieping/audio'
RAW = '/workspace/work/teenieping-audio/raw96'
TMP = '/workspace/work/teenieping-audio/tmp_trim'
VOICE = 'ko-KR-SunHiNeural'
RATE = '+0%'
PITCH = '+0Hz'
SR = 44100
LEAD_PAD = 0.040
TAIL_PAD = 0.200
RMS_TARGET = -20.0
LIMIT_DB = -4.0
TRIM_TH = '-55dB'

pairs = json.load(open('/workspace/work/teenieping/word_slugs.json'))
items = []
for word, fname in pairs:
    slug = fname[len('word-'):-len('.mp3')]
    items.append((slug, word, '%s의 %s' % (word, word[0])))
assert len(items) == 100, len(items)

if len(sys.argv) > 1:
    want = set(sys.argv[1:])
    items = [i for i in items if i[0] in want]

os.makedirs(RAW, exist_ok=True)
os.makedirs(TMP, exist_ok=True)


async def tts(slug, text, sem):
    path = os.path.join(RAW, 'wordof-%s.mp3' % slug)
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return True
    async with sem:
        for attempt in range(6):
            try:
                c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
                await c.save(path)
                if os.path.getsize(path) > 2000:
                    print('tts ok', slug, text, os.path.getsize(path), flush=True)
                    return True
            except Exception as e:
                print('tts retry', slug, attempt, type(e).__name__, e, flush=True)
            await asyncio.sleep(1.0 + attempt * 1.5)
        print('tts FAIL', slug, flush=True)
        return False


def sh(args):
    r = subprocess.run(args, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(' '.join(args[:6]) + ' :: ' + r.stderr.decode('utf-8', 'ignore')[-600:])


def rms_db(path):
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    a = array.array('f')
    a.frombytes(raw)
    if not len(a):
        raise RuntimeError('empty decode ' + path)
    s = 0.0
    for v in a:
        s += v * v
    return 10.0 * math.log10(s / len(a) + 1e-24), len(a) / SR


def process(slug):
    raw = os.path.join(RAW, 'wordof-%s.mp3' % slug)
    tmp = os.path.join(TMP, 'wordof-%s.wav' % slug)
    out = os.path.join(OUT, 'wordof-%s.mp3' % slug)

    sh([FFMPEG, '-y', '-v', 'error', '-i', raw, '-af',
        'silenceremove=start_periods=1:start_duration=0.02:start_threshold=%s:detection=peak:start_silence=0.01,'
        'areverse,'
        'silenceremove=start_periods=1:start_duration=0.02:start_threshold=%s:detection=peak:start_silence=0.01,'
        'areverse,'
        'highpass=f=80' % (TRIM_TH, TRIM_TH),
        '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', tmp])

    rms, dur = rms_db(tmp)
    gain = RMS_TARGET - rms
    fade_st = max(0.0, dur - 0.020)
    af = ('volume=%.2fdB,'
          'alimiter=limit=%.4f:level=disabled:attack=5:release=50,'
          'afade=t=in:st=0:d=0.015,'
          'afade=t=out:st=%.3f:d=0.020,'
          'adelay=delays=%d:all=1,'
          'apad=pad_dur=%.3f'
          % (gain, 10 ** (LIMIT_DB / 20.0), fade_st, int(LEAD_PAD * 1000), TAIL_PAD))
    sh([FFMPEG, '-y', '-v', 'error', '-i', tmp, '-af', af,
        '-ar', str(SR), '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '128k', out])
    return dur, gain


async def main():
    sem = asyncio.Semaphore(4)
    oks = await asyncio.gather(*[tts(s, t, sem) for s, _w, t in items])
    if not all(oks):
        print('TTS incomplete', flush=True)
        return 1
    bad = 0
    for slug, word, text in items:
        try:
            dur, gain = process(slug)
            print('proc %-14s %-12s speech %.3f gain %+.1f' % (slug, text, dur, gain), flush=True)
        except Exception as e:
            bad += 1
            print('PROC FAIL', slug, e, flush=True)
    print('processed', len(items) - bad, '/', len(items), flush=True)
    return 0 if bad == 0 else 1

sys.exit(asyncio.run(main()))
