"""Store paketi simgeleri (logodaki A harfi, yesil zemin)."""
import sys
from PIL import Image, ImageDraw
def ciz(en, boy, oran=.62):
    k = 4; g = Image.new('RGBA', (en * k, boy * k), '#164A3C'); c = ImageDraw.Draw(g)
    b = min(en, boy) * k * oran / 64; ox = en * k / 2 - 50 * b; oy = boy * k / 2 - 50 * b
    c.polygon([(ox + x * b, oy + y * b) for x, y in ((50, 18), (80, 82), (65, 82), (50, 49), (35, 82), (20, 82))], fill='#fff')
    c.ellipse([ox + 42 * b, oy + 66 * b, ox + 58 * b, oy + 82 * b], fill='#F0702F')
    return g.resize((en, boy), Image.LANCZOS)
y = sys.argv[1]
ciz(50, 50, .72).save(y + '/StoreLogo.png')
ciz(44, 44, .72).save(y + '/Square44x44Logo.png')
ciz(150, 150).save(y + '/Square150x150Logo.png')
ciz(310, 150).save(y + '/Wide310x150Logo.png')
