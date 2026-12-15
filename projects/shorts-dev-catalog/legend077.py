"""Only two labels change after checking the 375 px proof. Keep the shot and marker geometry."""
from PIL import ImageDraw
import grid077 as first

def grid(c, v, engine):
    i = c['id']
    im = first.grid(c, v, engine)
    if i == 33:
        assert first.titles[i] == '갈기보다 솔 같죠?'
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((35, 4, 867, 79), 18, fill=first.ink)
        first.say(d, 451, 41, '빗살처럼 곧죠?', first.white, 40, 806)
    elif i == 86:
        raw = first.plate(engine['folder'], c['views'][v][2])
        rect = (35, 710, 867, 800)
        im.paste(raw.crop(rect), rect)
        first.tag(ImageDraw.Draw(im), 451, 755, '3.8 ÷ 16.7 → 약 23%', first.gold, 38, 785)
    return im
