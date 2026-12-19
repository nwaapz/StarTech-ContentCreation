"""Persian captions and connected right-to-left text for the TU5 reels.

Render on macOS with Liana ExtraBold installed in ~/Library/Fonts:
uv run --with opencv-python-headless --with pillow --with imageio-ffmpeg python reel.py --farsi
"""
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from PIL import Image, ImageFont

FARSI = '--farsi' in sys.argv
LIANA = 'Liana-ExtraBold.ttf'

TRANSLATIONS = {
    'TU5    /    1.6  16V': '\u200f۱۶ سوپاپ  |  ۱٫۶ لیتر  |  TU5',
    'FOUR-STROKE CYCLE': 'چرخهٔ چهارزمانه',
    'Intake': 'مکش',
    'Compression': 'تراکم',
    'Power': 'احتراق و انبساط',
    'Exhaust': 'تخلیه',
    'The piston draws in air and fuel.': 'پیستون، هوا و سوخت را به داخل می‌کشد.',
    'The piston compresses the mixture.': 'پیستون، مخلوط هوا و سوخت را فشرده می‌کند.',
    'Expanding gases push the piston down.': 'انبساط گازها، پیستون را به پایین می‌راند.',
    'The piston pushes exhaust gases out.': 'پیستون، گازهای سوخته را بیرون می‌راند.',
    'The spark ignites the mixture.': 'جرقهٔ شمع، مخلوط را شعله‌ور می‌کند.',
    'INTAKE': 'سوپاپ ورودی',
    'EXHAUST': 'سوپاپ خروجی',
    'OPEN': 'باز',
    'CLOSED': 'بسته',
    'HEALTHY CYCLE   1 / 2': 'چرخهٔ سالم ۱ از ۲',
    'HEALTHY CYCLE   2 / 2': 'چرخهٔ سالم ۲ از ۲',
    'Timing belt': 'تسمه تایم',
    'SLOW MOTION': 'حرکت آهسته',
    'The crank drives both camshafts.': 'میل‌لنگ، هر دو میل‌سوپاپ را می‌چرخاند.',
    'Watch the belt between them.': 'به تسمهٔ بین آن‌ها دقت کنید.',
    'The belt snaps': 'تسمه پاره می‌شود',
    'The cams lose their drive.': 'انتقال حرکت به میل‌سوپاپ‌ها قطع می‌شود.',
    'The intake valves stay open.': 'سوپاپ‌های ورودی باز می‌مانند.',
    'Still turning': 'میل‌لنگ هنوز می‌چرخد',
    'Momentum keeps the crank turning.': 'اینرسی، میل‌لنگ را در حرکت نگه می‌دارد.',
    'The piston starts to rise.': 'پیستون شروع به بالا آمدن می‌کند.',
    'Out of time': 'زمان‌بندی به هم می‌خورد',
    'The piston is coming up.': 'پیستون در حال بالا آمدن است.',
    'The intake valve is still in its path.': 'سوپاپ ورودی هنوز در مسیر آن است.',
    'Contact': 'برخورد',
    'The piston catches the valve edge': 'پیستون به لبهٔ سوپاپ برخورد می‌کند',
    'and bends the stem.': 'و ساق سوپاپ را خم می‌کند.',
    'Healthy timing': 'زمان‌بندی سالم',
    'REPLAY   1 / 2': 'بازپخش ۱ از ۲',
    'The intake valve has closed.': 'سوپاپ ورودی بسته شده است.',
    'The piston clears it.': 'پیستون بدون برخورد بالا می‌آید.',
    'Broken belt': 'تسمهٔ پاره‌شده',
    'REPLAY   2 / 2': 'بازپخش ۲ از ۲',
    'At the same crank angle,': 'در همان زاویهٔ میل‌لنگ،',
    'the open valve gets hit.': 'پیستون به سوپاپ باز برخورد می‌کند.',
    'Valve damage': 'آسیب سوپاپ',
    'INSPECTION': 'بررسی آسیب',
    'A bent valve may no longer seal.': 'سوپاپ خم‌شده ممکن است کامل بسته نشود.',
    'The cylinder can lose compression.': 'در نتیجه، فشار تراکم سیلندر افت می‌کند.',
    'TIMING BELT': 'تسمه تایم',
    'BENT STEM': 'ساق خم‌شده',
    'STRAIGHT': 'سالم',
    'BENT': 'خم‌شده',
}
TRANSLATIONS.update({f'0{i}   /   04': f'{str(i).translate(str.maketrans("1234", "۱۲۳۴"))} از ۴' for i in range(1, 5)})

def caption_masks(strings, face=LIANA):
    # Shape all strings in one CoreText pass, preserving native Persian joins.
    with TemporaryDirectory() as tmp:
        subprocess.run(['swift', Path(__file__).with_name('hook_type.swift'),
                        Path.home()/'Library/Fonts'/face, tmp, *strings], check=True)
        masks = []
        for i in range(len(strings)):
            with Image.open(Path(tmp)/f'caption-{i}.png') as image:
                alpha=image.getchannel('A')
            masks.append(alpha.crop(alpha.getbbox()))
        return masks

@lru_cache(maxsize=1)
def text_masks():
    return dict(zip(TRANSLATIONS, caption_masks(list(TRANSLATIONS.values()))))

@lru_cache(maxsize=128)
def fit_mask(text, size, max_width):
    mask = text_masks()[text]
    # CoreText renders at 256 points. Limit height as well for tall diacritics.
    scale = min(size / 256, max_width / mask.width, size / mask.height)
    return mask.resize((round(mask.width*scale), round(mask.height*scale)), Image.Resampling.LANCZOS)

def draw_text(draw, xy, text, font, fill, anchor='lm', max_width=None):
    if not FARSI:
        draw.text(xy, text, font=font, fill=fill, anchor=anchor)
        return
    mask=fit_mask(text,font,max_width)
    x,y=xy
    x -= {'l':0, 'm':mask.width/2, 'r':mask.width}[anchor[0]]
    draw.bitmap((round(x),round(y-mask.height/2)), mask, fill=fill)

def font(size, index=0):
    if FARSI:
        # Liana has compact numerals and a low x-height at label sizes.
        return round(size * (2.35 if size <= 22 else 2))
    return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', size * 2, index=index)
