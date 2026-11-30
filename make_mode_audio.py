# -*- coding: utf-8 -*-
"""티니핑 한글 - 놀이 이름 소리 6개 (v13)  예) '그림 빈칸!'
word-*.mp3 / wordof-*.mp3 와 같은 목소리·후처리 (ko-KR-SunHiNeural, 44.1kHz 128kbps).
출력: /workspace/work/teenieping/audio/mode-<mode>.mp3
"""
import asyncio
import array
import math
import os
import subprocess
import sys

sys.path.insert(0, '/workspace/work/teenieping-audio/edgetts96')
import edge_tts  # noqa: E402

FFDIR = '/workspace/.local/ffmpeg/ffmpeg-7.0.2-amd64-static'
FFMPEG = os.path.join(FFDIR, 'ffmpeg')
OUT = '/workspace/work/teenieping/audio'
RAW = '/workspace/work/teenieping-audio/raw96'
TMP = '/workspace/work/teenieping-audio/tmp_trim'
VOICE = 'ko-KR-SunHiNeural'
SR = 44100
LEAD_PAD = 0.040
TAIL_PAD = 0.150
RMS_TARGET = -20.0
LIMIT_DB = -4.0
TRIM_TH = '-55dB'

MODES = [
    ('blank', '그림 빈칸!'),
    ('maze', '모음 미로!'),
    ('find', '숨은 모음 찾기!'),
    ('balloon', '풍선 톡톡!'),
    ('memory', '짝꿍 뒤집기!'),
    ('trace', '따라 쓰기!'),
]

os.makedirs(RAW, exist_ok=True)
os.makedirs(TMP, exist_ok=True)


async def tts(key, text):
    path = os.path.join(RAW, 'mode-%s.mp3' % key)
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return True
    for attempt in range(6):
        try:
            c = edge_tts.Communicate(text, VOICE, rate='+0%', pitch='+0Hz')
            await c.save(path)
            if os.path.getsize(path) > 2000:
                print('tts ok', key, text, os.path.getsize(path), flush=True)
                return True
        except Exception as e:
            print('tts retry', key, attempt, type(e).__name__, e, flush=True)
        await asyncio.sleep(1.0 + attempt * 1.5)
    print('tts FAIL', key, flush=True)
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


def process(key):
    raw = os.path.join(RAW, 'mode-%s.mp3' % key)
    tmp = os.path.join(TMP, 'mode-%s.wav' % key)
    out = os.path.join(OUT, 'mode-%s.mp3' % key)
    sh([FFMPEG, '-y', '-v', 'error', '-i', raw, '-af',
        'silenceremove=start_periods=1:start_duration=0.02:start_threshold=%s:detection=peak:start_silence=0.01,'
        'areverse,'
        'silenceremove=start_periods=1:start_duration=0.02:start_threshold=%s:detection=peak:start_silence=0.01,'
        'areverse,highpass=f=80' % (TRIM_TH, TRIM_TH),
        '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', tmp])
    rms, dur = rms_db(tmp)
    gain = RMS_TARGET - rms
    fade_st = max(0.0, dur - 0.020)
    af = ('volume=%.2fdB,alimiter=limit=%.4f:level=disabled:attack=5:release=50,'
          'afade=t=in:st=0:d=0.015,afade=t=out:st=%.3f:d=0.020,'
          'adelay=delays=%d:all=1,apad=pad_dur=%.3f'
          % (gain, 10 ** (LIMIT_DB / 20.0), fade_st, int(LEAD_PAD * 1000), TAIL_PAD))
    sh([FFMPEG, '-y', '-v', 'error', '-i', tmp, '-af', af,
        '-ar', str(SR), '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '128k', out])
    return dur


async def main():
    oks = await asyncio.gather(*[tts(k, t) for k, t in MODES])
    if not all(oks):
        return 1
    for k, t in MODES:
        print('proc %-8s %-14s %.3fs' % (k, t, process(k)), flush=True)
    print('done')
    return 0

sys.exit(asyncio.run(main()))
