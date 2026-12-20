"""Builds Nintendo Switch button prompts from the game's own Xbox prompt pixel art.

The Switch runtime maps buttons by position (Xbox layout): bottom = Godot A, right = B,
left = X, top = Y. So each prompt keeps its position and gets the Switch label:
  Xbox A (bottom) -> Switch B     Xbox B (right) -> Switch A
  Xbox X (left)   -> Switch Y     Xbox Y (top)   -> Switch X
  LB/RB -> L/R, LT/RT -> ZL/ZR, Start (Pause) -> +, Back (View) -> -

Input: dict name -> ctex bytes. Output: dict name -> new ctex bytes (same size/format header).
"""
import io
import struct

from PIL import Image

WHITE = (255, 255, 255, 255)
BLACK = (0, 0, 0, 255)


def ctex_to_image(b):
    n = struct.unpack('<I', b[52:56])[0]
    return Image.open(io.BytesIO(b[56:56 + n])).convert('RGBA')


def image_to_ctex(template, im):
    old_n = struct.unpack('<I', template[52:56])[0]
    buf = io.BytesIO()
    im.save(buf, 'WEBP', lossless=True, quality=100, method=6)
    data = buf.getvalue()
    return template[:52] + struct.pack('<I', len(data)) + data + template[56 + old_n:]


def is_glyph(p):
    return p[3] and p[:3] not in ((0, 0, 0), (255, 255, 255))


def glyph(im):
    return {(x, y) for x in range(18) for y in range(18) if is_glyph(im.getpixel((x, y)))}


def swap_letter(base, src_glyph):
    im = base.copy()
    for (x, y) in glyph(base):
        im.putpixel((x, y), BLACK)
    for (x, y) in src_glyph:
        im.putpixel((x, y), WHITE)
    return im


def clear_box(im, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if im.getpixel((x, y))[:3] == (255, 255, 255):
                im.putpixel((x, y), BLACK)


def paint(im, pts):
    for x, y in pts:
        im.putpixel((x, y), WHITE)


def letter_L(x, y):
    return [(x, y + i) for i in range(6)] + [(x + i, y + 5) for i in range(1, 4)]


def letter_Z(x, y):
    return ([(x + i, y) for i in range(4)] + [(x + 3, y + 1), (x + 2, y + 2), (x + 1, y + 3), (x, y + 4)]
            + [(x + i, y + 5) for i in range(4)])


def white_pts(im, x0, y0, x1, y1):
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if im.getpixel((x, y))[:3] == (255, 255, 255) and im.getpixel((x, y))[3]]


def build(ctex):
    img = {k: ctex_to_image(v) for k, v in ctex.items()}
    out = {}
    gA, gB, gX, gY = glyph(img['Select']), glyph(img['Cancel']), glyph(img['Menu']), glyph(img['Quit'])
    out['Select'] = swap_letter(img['Select'], gB)   # bottom -> B
    out['Cancel'] = swap_letter(img['Cancel'], gA)   # right  -> A
    out['Menu'] = swap_letter(img['Menu'], gY)       # left   -> Y
    out['Quit'] = swap_letter(img['Quit'], gX)       # top    -> X
    out['Wipe'] = swap_letter(img['Wipe'], gX)       # top    -> X

    r_glyph = [(x - 5, y) for (x, y) in white_pts(img['RB'], 5, 7, 8, 12)]  # R of "RB", origin 0,0

    im = img['LB'].copy(); clear_box(im, 2, 7, 15, 12); paint(im, letter_L(7, 7)); out['LB'] = im
    im = img['RB'].copy(); clear_box(im, 2, 7, 15, 12); paint(im, [(x + 7, y) for x, y in r_glyph]); out['RB'] = im
    lt, rt = 'spr_controllersetup_xinput_8', 'spr_controllersetup_xinput_9'
    im = img[lt].copy(); clear_box(im, 2, 9, 15, 14); paint(im, letter_Z(3, 9) + letter_L(9, 9)); out[lt] = im
    im = img[rt].copy(); clear_box(im, 2, 9, 15, 14); paint(im, letter_Z(3, 9) + [(x + 9, y + 2) for x, y in r_glyph]); out[rt] = im

    plus = [(8, 7 + i) for i in range(5)] + [(6 + i, 9) for i in range(5)]
    im = img['Pause'].copy(); clear_box(im, 3, 6, 13, 12); paint(im, plus); out['Pause'] = im
    bk = 'spr_controllersetup_xinput_13'
    im = img[bk].copy(); clear_box(im, 3, 5, 13, 13); paint(im, [(6 + i, 9) for i in range(5)]); out[bk] = im

    return {k: image_to_ctex(ctex[k], v) for k, v in out.items()}, out
