#!/usr/bin/env python3
"""3D 파스텔 클레이 아이콘 6종을 흰 배경에서 오려 192x192 투명 WebP로 저장한다.

    work/teenieping/icons_src/{blank,maze,find,balloon,memory,trace}.png
      -> work/teenieping/images/modes/*.webp

방식은 work/frozen/make_game_icons.py와 같다: 테두리에서 이어진 흰 영역만 배경으로
보고 flood-fill로 투명화한 뒤, 오린 가장자리를 페더링하고 흰색에 대해
언프리멀티플라이해서 흰 테두리(헤일로)가 남지 않게 한다.
"""
import pathlib

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "icons_src"
OUT = ROOT / "images" / "modes"
SIZE = 192
PAD = 0.035          # 캔버스 안 여백
WHITE = 236          # 배경 흰색으로 볼 최소 채널 값

NAMES = ["blank", "maze", "find", "balloon", "memory", "trace"]


def cut(path):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"cannot read {path}")
    minc = img.min(axis=2)
    whiteish = (minc >= WHITE).astype(np.uint8)

    n, labels = cv2.connectedComponents(whiteish, connectivity=4)
    border = np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]])
    border = set(int(v) for v in border if v != 0)
    bg = np.isin(labels, list(border))

    a = np.where(bg, 0.0, 1.0).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 1.6)
    inner = bg & (minc > 251)
    a[inner] = 0.0

    bgr = img.astype(np.float32)
    af = np.clip(a, 0.002, 1.0)[:, :, None]
    bgr = (bgr - (1.0 - af) * 255.0) / af
    bgr = np.clip(bgr, 0, 255)
    rgba = np.dstack([bgr, a[:, :, None] * 255.0]).astype(np.uint8)

    ys, xs = np.where(a > 0.06)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return rgba[y0:y1, x0:x1]


def place(rgba):
    h, w = rgba.shape[:2]
    side = max(h, w)
    canvas = np.zeros((side, side, 4), np.uint8)
    canvas[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = rgba
    inner = int(round(SIZE * (1 - 2 * PAD)))
    small = cv2.resize(canvas, (inner, inner), interpolation=cv2.INTER_AREA)
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    off = (SIZE - inner) // 2
    out[off:off + inner, off:off + inner] = small
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        rgba = place(cut(SRC / f"{name}.png"))
        dst = OUT / f"{name}.webp"
        if not cv2.imwrite(str(dst), rgba, [cv2.IMWRITE_WEBP_QUALITY, 92]):
            raise SystemExit(f"failed to write {dst}")
        print(f"{name}: {dst.relative_to(ROOT)}  {dst.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
