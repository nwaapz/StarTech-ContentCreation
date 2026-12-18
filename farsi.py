"""Persian captions and connected right-to-left text for the TU5 reels.

Render: uv run --with opencv-python-headless --with pillow --with imageio-ffmpeg
    --with arabic-reshaper --with python-bidi python reel.py --farsi
"""
import sys
from PIL import ImageFont

FARSI = '--farsi' in sys.argv
if FARSI:
    import arabic_reshaper
    from bidi.algorithm import get_display

TRANSLATIONS = {
    'TU5    /    1.6  16V': 'TU5 | ۱٫۶ لیتر | ۱۶ سوپاپ',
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

def draw_text(draw, xy, text, font, fill, anchor='lm', max_width=None):
    if FARSI:
        # Shape Arabic-script glyphs, then resolve mixed Persian/Latin direction.
        # The default Pillow build on this Mac has no libraqm support.
        text = get_display(arabic_reshaper.reshape(TRANSLATIONS[text]), base_dir='R')
        if max_width:
            while draw.textlength(text, font=font) > max_width and font.size > 16:
                font = font.font_variant(size=font.size - 1)
    draw.text(xy, text, font=font, fill=fill, anchor=anchor)

def font(size, index=0):
    if FARSI:
        name = 'Tahoma Bold.ttf' if index == 0 else 'Tahoma.ttf'
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/' + name, size * 2)
    return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', size * 2, index=index)
