import io, struct, sys
from PIL import Image
T = sys.argv[1]
d = open(T + '/icon/Lightners Live Plus Logo.png-a', 'rb').read(); i = d.find(b'RIFF')
n = struct.unpack('<I', d[i+4:i+8])[0] + 8
logo = Image.open(io.BytesIO(d[i:i+n])).convert('RGBA')
bb = logo.getbbox(); logo = logo.crop(bb); print('logo', logo.size)
bg = Image.new('RGBA', (256, 256), (0, 0, 0, 255))
s = max(1, min(240 // logo.width, 240 // logo.height))
lg = logo.resize((logo.width * s, logo.height * s), Image.NEAREST)
bg.alpha_composite(lg, ((256 - lg.width) // 2, (256 - lg.height) // 2))
bg.convert('RGB').save(T + '/icon/icon256.jpg', quality=95)
bg.convert('RGB').save(T + '/icon/icon256.png')
