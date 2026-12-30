# -*- coding: utf-8 -*-
"""把原始屏幕录制加工成带旁白、字幕和片头片尾的演示视频"""
import json
import os
import subprocess
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(ROOT, 'ppt', 'demo')
ASSETS = os.path.join(ROOT, 'ppt', 'assets')
RAW = os.path.join(DEMO, 'demo_raw.mp4')
EVENTS = os.path.join(DEMO, 'demo_events.json')
SILENT = os.path.join(DEMO, 'demo_silent.mp4')
AUDIO = os.path.join(DEMO, 'demo_audio.wav')
OUT = os.path.join(ROOT, 'ppt', 'DPGuard-程序演示.mp4')
TTS_DIR = os.path.join(DEMO, 'tts')
TTS_PS1 = os.path.join(ROOT, 'tools', 'tts.ps1')
os.makedirs(TTS_DIR, exist_ok=True)

W, APP_H, BAND_H = 1280, 820, 100
OUT_FPS = 12
FONT = r'C:\Windows\Fonts\msyh.ttc'
FONT_B = r'C:\Windows\Fonts\msyhbd.ttc'
MONO = r'C:\Windows\Fonts\consola.ttf'
NAVY = (11, 27, 43)
TEAL = (14, 159, 138)
WHITE = (255, 255, 255)
MUTED = (143, 166, 184)
LINE = (31, 58, 77)

with open(EVENTS, encoding='utf-8') as f:
    E = json.load(f)

TEXTS = {
    'intro': '这是 DPGuard：把成员推断攻击、DP-SGD 和隐私预算，放进同一个桌面程序。',
    'plain_train': '左边配置参数，右边实时训练。先训练普通模型，最终测试精度大约 92.5%。',
    'attack_wait': '接着运行成员推断。程序训练 4 个影子模型，再用阈值和逻辑回归两种攻击器判断成员。',
    'plain_result': '非私有模型的攻击优势是 8.9 个百分点，AUC 0.574，说明输出确实泄露了成员信息。',
    'dp_train': '切换到 DP-SGD，设置 epsilon 等于 2。每个样本梯度先裁剪到 C，再加入高斯噪声。',
    'dp_attack_wait': '现在对 DP 模型再跑一次同样的攻击，不重新调参，看看噪声是否削弱了成员信号。',
    'dp_result': 'DP 模型的攻击优势降到 1.9 个百分点，AUC 0.511，已经基本回到随机猜测。',
    'budget': '隐私预算页给出 epsilon 和噪声乘子的关系，sigma 由目标 epsilon 通过 RDP 反解。',
    'outro': '演示结束。完整实验、结果分析和代码说明都在项目文档里。',
}

CAPTIONS = {
    'plain_train': ('1 / 7  训练普通模型', 'n=4000 · 60 epochs · 训练中'),
    'attack_wait': ('2 / 7  成员推断攻击', '4 个影子模型 + 阈值 / 逻辑回归双攻击器'),
    'plain_result': ('3 / 7  非私有模型结果', '攻击优势 8.9% · AUC 0.574'),
    'dp_train': ('4 / 7  DP-SGD 训练', 'ε=2 · C=2 · 40 epochs'),
    'dp_attack_wait': ('5 / 7  对 DP 模型再攻击', '同一攻击器，不重新调参'),
    'dp_result': ('6 / 7  DP 模型结果', '攻击优势 1.9% · AUC 0.511'),
    'budget': ('7 / 7  隐私预算', 'ε-σ 曲线 · σ 由 RDP 反解'),
}


def tts(name):
    wav = os.path.join(TTS_DIR, name + '.wav')
    if os.path.exists(wav):
        return wav
    txt = os.path.join(TTS_DIR, name + '.txt')
    with open(txt, 'w', encoding='utf-8') as f:
        f.write(TEXTS[name])
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass',
                    '-File', TTS_PS1, '-TextFile', txt, '-WavFile', wav],
                   check=True, capture_output=True)
    return wav


def wav_info(path):
    with wave.open(path, 'rb') as w:
        return w.getnframes() / w.getframerate(), w.getframerate(), w.getnchannels(), w.getsampwidth()


def load_audio(path):
    with wave.open(path, 'rb') as w:
        return w.readframes(w.getnframes()), w.getframerate(), w.getnchannels(), w.getsampwidth()


def make_intro():
    bg = Image.open(os.path.join(ASSETS, 'cover_bg.png')).convert('RGB').resize((W, 720), Image.LANCZOS)
    img = Image.new('RGB', (W, APP_H + BAND_H), NAVY)
    img.paste(bg, (0, 0))
    d = ImageDraw.Draw(img)
    d.text((66, 76), 'DPGuard · 课程项目演示', font=ImageFont.truetype(FONT, 24), fill=(127, 179, 200))
    d.text((66, 132), '基于差分隐私 SGD 的', font=ImageFont.truetype(FONT, 34), fill=(215, 227, 238))
    d.text((66, 184), '隐私保护机器学习系统', font=ImageFont.truetype(FONT_B, 54), fill=WHITE)
    d.text((66, 270), '成员推断攻击  ×  DP-SGD  ×  RDP 隐私预算', font=ImageFont.truetype(FONT, 24),
           fill=(127, 224, 212))
    d.text((66, 340), '陈思妍 · 2023141420127 · 网络空间安全学院', font=ImageFont.truetype(FONT, 20),
           fill=(185, 201, 216))
    d.text((66, 800), '屏幕录制演示 · 真实运行程序', font=ImageFont.truetype(FONT, 18), fill=(143, 166, 184))
    return img


def make_outro():
    img = Image.new('RGB', (W, APP_H + BAND_H), NAVY)
    d = ImageDraw.Draw(img)
    d.text((66, 120), '演示结束', font=ImageFont.truetype(FONT_B, 56), fill=WHITE)
    d.text((66, 205), '完整实验、结果分析与代码说明见项目文档', font=ImageFont.truetype(FONT, 24),
           fill=(185, 201, 216))
    # metric strip
    d.line([(66, 300), (1214, 300)], fill=LINE, width=2)
    metrics = [('92.5% → 89.5%', 'ε=8 测试精度'), ('8.9% → 2.7%', '攻击优势'), ('−70%', '成员推断风险')]
    for i, (val, lab) in enumerate(metrics):
        x = 70 + i * 390
        d.text((x, 340), val, font=ImageFont.truetype(FONT_B, 34), fill=(127, 224, 212) if i == 2 else WHITE)
        d.text((x, 395), lab, font=ImageFont.truetype(FONT, 18), fill=(143, 166, 184))
    d.text((66, 520), '下一步：CIFAR-10 / CNN、白盒攻击、自适应裁剪', font=ImageFont.truetype(FONT, 20),
           fill=(185, 201, 216))
    d.text((66, 800), '谢谢观看', font=ImageFont.truetype(FONT, 18), fill=(127, 224, 212))
    return img


def band_image(key, idx, total):
    img = Image.new('RGB', (W, BAND_H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 4], fill=TEAL)
    title, desc = CAPTIONS[key]
    d.text((38, 16), title, font=ImageFont.truetype(FONT_B, 18), fill=(127, 224, 212))
    d.text((38, 46), desc, font=ImageFont.truetype(FONT, 24), fill=WHITE)
    d.text((W - 210, 22), '%02d / %02d' % (idx, total), font=ImageFont.truetype(MONO, 16), fill=MUTED)
    return img


def get_phase_frames(cap, start, end):
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(start * fps))
    n = max(1, int(round((end - start) * fps)))
    out = []
    for _ in range(n):
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def main():
    for k in TEXTS:
        tts(k)
    audios = {k: load_audio(tts(k)) for k in TEXTS}
    adur = {k: wav_info(tts(k))[0] for k in TEXTS}
    print('audio durations', {k: round(v, 1) for k, v in adur.items()}, flush=True)

    # phase plan: (key, source_start, source_end, speed, target_min, is_card)
    phases = [
        ('intro', None, None, 1, 5, 'intro'),
        ('plain_train', E['plain_start'], E['plain_done'], 2.0, 9, 'video'),
        ('attack_wait', E['plain_done'], E['attack_done'], 3.0, 12, 'video'),
        ('plain_result', E['attack_done'], E['dp_start'], 1.0, 4, 'video'),
        ('dp_train', E['dp_start'], E['dp_attack_start'], 2.0, 8, 'video'),
        ('dp_attack_wait', E['dp_attack_start'], E['dp_attack_done'], 3.0, 10, 'video'),
        ('dp_result', E['dp_attack_done'], E['budget_start'], 1.0, 8, 'video'),
        ('budget', E['budget_start'], E['end'], 1.0, 4, 'video'),
        ('outro', None, None, 1, 4, 'outro'),
    ]
    total = len([p for p in phases if p[0] not in ('intro', 'outro')])
    cap = cv2.VideoCapture(RAW)
    writer = cv2.VideoWriter(SILENT, cv2.VideoWriter_fourcc(*'mp4v'), OUT_FPS, (W, APP_H + BAND_H))

    intro = np.array(make_intro())[:, :, ::-1]
    outro = np.array(make_outro())[:, :, ::-1]
    total_frames = 0
    idx = 0

    # intro
    dur = max(phases[0][4], adur['intro'] + 0.5)
    n = int(round(dur * OUT_FPS))
    for i in range(n):
        progress = (total_frames + i) / max(1, 1)
        writer.write(intro)
    total_frames += n

    # precompute total duration for progress bar requires estimating; use time-based later approximate
    # compute total frames first by rough pass
    planned = []
    for key, s, e, speed, target, kind in phases[1:-1]:
        dur = max(target, adur[key] + 0.5)
        planned.append((key, s, e, speed, dur, kind))
    outro_dur = max(phases[-1][4], adur['outro'] + 0.5)
    all_dur = n / OUT_FPS + sum(p[4] for p in planned) + outro_dur
    total_all = int(round(all_dur * OUT_FPS))
    cum = n

    for pi, (key, s, e, speed, dur, kind) in enumerate(planned, start=1):
        frames = None
        if kind == 'still':
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(s * cap.get(cv2.CAP_PROP_FPS)))
            ok, f = cap.read()
            frames = [f] if ok else [np.zeros((APP_H, W, 3), np.uint8)]
        else:
            frames = get_phase_frames(cap, s, e)
        if not frames:
            frames = [np.zeros((APP_H, W, 3), np.uint8)]
        band = np.array(band_image(key, pi, total))[:, :, ::-1]
        n = int(round(dur * OUT_FPS))
        for j in range(n):
            src = int(j * len(frames) / max(1, n))
            src = min(src, len(frames) - 1)
            canvas = np.empty((APP_H + BAND_H, W, 3), np.uint8)
            canvas[:APP_H] = frames[src]
            canvas[APP_H:] = band
            # progress bar at very bottom
            p = min(1.0, (cum + j) / max(1, total_all))
            cv2.rectangle(canvas, (0, APP_H + BAND_H - 5), (int(W * p), APP_H + BAND_H), TEAL, -1)
            writer.write(canvas)
        cum += n

    # outro
    n = int(round(outro_dur * OUT_FPS))
    for i in range(n):
        writer.write(outro)
    writer.release()
    cap.release()

    # build audio
    with wave.open(AUDIO, 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(22050)
        # intro
        data, rate, ch, sw = audios['intro']
        out.writeframes(data)
        pad = max(0, int((dur * 0 + max(phases[0][4], adur['intro'] + 0.5) - adur['intro']) * rate))
        # recompute intro duration exactly
        intro_dur = max(phases[0][4], adur['intro'] + 0.5)
        pad = max(0, int((intro_dur - adur['intro']) * rate))
        out.writeframes(b'\x00' * pad * sw)
        for key, s, e, speed, dur, kind in planned:
            data, rate, ch, sw = audios[key]
            out.writeframes(data)
            pad = max(0, int((dur - adur[key]) * rate))
            out.writeframes(b'\x00' * pad * sw)
        data, rate, ch, sw = audios['outro']
        out.writeframes(data)
        pad = max(0, int((outro_dur - adur['outro']) * rate))
        out.writeframes(b'\x00' * pad * sw)

    print('silent', os.path.getsize(SILENT), 'audio', os.path.getsize(AUDIO),
          'duration', all_dur, flush=True)

    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, '-y', '-i', SILENT, '-i', AUDIO,
           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
           '-c:a', 'aac', '-b:a', '160k', '-shortest', OUT]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print('ffmpeg', r.returncode, r.stderr[-800:], flush=True)


if __name__ == '__main__':
    main()
