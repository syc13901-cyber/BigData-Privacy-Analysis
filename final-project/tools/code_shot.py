# -*- coding: utf-8 -*-
"""
把源文件的指定行区间渲染成编辑器风格的截图（白色背景、行号、Consolas 等宽字体，
中文注释自动回退到微软雅黑）。截图直接取自真实源文件，保证图片与代码完全一致。

用法：python tools/code_shot.py <源文件> <起始行> <结束行> <输出图片> [字号像素]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

FONT_DIR = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')
MONO = os.path.join(FONT_DIR, 'consola.ttf')
CJK = os.path.join(FONT_DIR, 'msyh.ttc')

# 浅色主题的语法配色（接近 VS Code Light）
COLORS = {
    Token.Comment: '#6B6B6B',
}
DEFAULT_COLOR = '#111111'
LINE_NO_COLOR = '#9A9A9A'


def is_cjk(ch):
    """中日韩文字及全角标点用中文字体显示"""
    o = ord(ch)
    return o >= 0x2E80 or o in (0x00B7,)


def token_color(ttype):
    while ttype is not None:
        if ttype in COLORS:
            return COLORS[ttype]
        ttype = ttype.parent
    return DEFAULT_COLOR


def split_runs(text):
    """按"是否中文"把一段文本切成若干小段"""
    runs, cur, cur_cjk = [], '', None
    for ch in text:
        flag = is_cjk(ch)
        if cur_cjk is None or flag == cur_cjk:
            cur += ch
        else:
            runs.append((cur, cur_cjk))
            cur, flag = ch, flag
            cur = cur
        cur_cjk = flag
    if cur:
        runs.append((cur, cur_cjk))
    return runs


def render(code, start_line, out_path, font_px=26, max_chars=96):
    mono = ImageFont.truetype(MONO, font_px)
    cjk = ImageFont.truetype(CJK, font_px)
    char_w = mono.getlength('0')
    line_h = int(font_px * 1.52)
    gutter_w = int(char_w * (len(str(start_line + 80)) + 1))

    # 逐行整理 token
    lines = [[]]
    for ttype, value in lex(code, PythonLexer()):
        color = token_color(ttype)
        parts = value.split('\n')
        for i, part in enumerate(parts):
            if i > 0:
                lines.append([])
            if part:
                lines[-1].append((part, color))

    while len(lines) > 1 and not lines[-1]:
        lines.pop()
    n_lines = len(lines)
    width = int(gutter_w + char_w * max_chars + font_px * 1.2)
    height = int(line_h * n_lines + font_px * 0.9)
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    y = int(font_px * 0.45)
    for i, toks in enumerate(lines):
        no = str(start_line + i)
        draw.text((gutter_w - char_w - draw.textlength(no, font=mono), y + font_px * 0.12),
                  no, font=mono, fill=LINE_NO_COLOR)
        x = float(gutter_w)
        for text, color in toks:
            for run, use_cjk in split_runs(text):
                font = cjk if use_cjk else mono
                draw.text((x, y + (font_px * 0.1 if use_cjk else 0)), run, font=font, fill=color)
                x += font.getlength(run)
        y += line_h
    img.save(out_path)
    return img.size


def shot(src, start, end, out_path, font_px=26):
    """截取源文件第 start~end 行（从 1 开始，含两端）"""
    with open(src, encoding='utf-8') as f:
        all_lines = f.read().split('\n')
    code = '\n'.join(all_lines[start - 1:end])
    return render(code, start, out_path, font_px)


if __name__ == '__main__':
    src, s, e, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    size = int(sys.argv[5]) if len(sys.argv) > 5 else 26
    print('saved', out, shot(src, s, e, out, size))
