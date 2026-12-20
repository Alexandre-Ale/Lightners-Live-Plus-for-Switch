"""Builds <name>.switch.pck + <name>.switch.md5 from the user's own Lightners Live Plus .pck.

Usage: python3 build_overlay.py <game.pck> <hash_cache.json> <out_dir> [name]

The overlay replaces, only on the Switch runtime:
  * GlobalVariables.gd + menu.gd: built-in charts take their hash and track names from
    res://switch_port/hash_cache.json, precomputed on PC with the game's own __5Kpd, so scores/save
    keys stay identical to PC and the menu no longer loads ~30 MB of MIDI data at startup.
  * Custom maps: their hash is computed once and cached in user://switch_custom_hash_cache.json,
    keyed by the MD5 of the .mid file (a changed map is re-hashed automatically).
  * Xbox button prompt textures -> Nintendo Switch labels (see make_switch_prompts.py).
The runtime mounts it only when res://GlobalVariables.gd in the main pack has the MD5 in the .md5 file.
"""
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_switch_prompts
import pcktool

src, cache_json, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
name = sys.argv[4] if len(sys.argv) > 4 else 'LightnersLivePlus'

f, ents, ver = pcktool.read_index(src)
files = []

# 1. GlobalVariables.gd
gv_orig = pcktool.get(f, ents, 'GlobalVariables.gd')
gv = gv_orig.decode('utf-8')
old = 'func __5Kpd(__ksJe):\n\tvar __JSCA=str(var_to_bytes(__ksJe.tracks))\n'
assert old in gv, 'GlobalVariables.__5Kpd not found: different game version?'
new = '''class __LlpMidi:
	var tracks=[]
	var __llp_hash=""
var __llp_hc=null
func __llp_midi(p):
	if __llp_hc==null:
		__llp_hc={}
		var __llp_d=JSON.parse_string(FileAccess.get_file_as_string("res://switch_port/hash_cache.json"))
		if __llp_d is Dictionary:__llp_hc=__llp_d
	if __llp_hc.has(p):
		var m=__LlpMidi.new()
		m.__llp_hash=__llp_hc[p]["hash"]
		for t in __llp_hc[p]["tracks"]:m.tracks.push_back({"name":t})
		return m
	return ResourceLoader.load(p)
var __llp_cc=null
func __llp_custom_hash(p):
	var __llp_f="user://switch_custom_hash_cache.json"
	if __llp_cc==null:
		__llp_cc={}
		if FileAccess.file_exists(__llp_f):
			var __llp_d=JSON.parse_string(FileAccess.get_file_as_string(__llp_f))
			if __llp_d is Dictionary:__llp_cc=__llp_d
	var k=FileAccess.get_md5(p)
	if k!="" and __llp_cc.has(k):return __llp_cc[k]
	var m=MidiResource.new()
	m.load_file(p)
	var h=__5Kpd(m)
	if k!="":
		__llp_cc[k]=h
		var fa=FileAccess.open(__llp_f,FileAccess.WRITE)
		if fa:fa.store_string(JSON.stringify(__llp_cc))
	return h
func __5Kpd(__ksJe):
	if __ksJe is __LlpMidi:return __ksJe.__llp_hash
	var __JSCA=str(var_to_bytes(__ksJe.tracks))
'''
files.append(('GlobalVariables.gd', gv.replace(old, new, 1).encode('utf-8')))
files.append(('switch_port/hash_cache.json', open(cache_json, 'rb').read()))

# menu.gd: built-in charts use the precomputed table instead of loading every MIDI at startup
menu = pcktool.get(f, ents, 'menu.gd').decode('utf-8')
mold = 'var __Ivbr=ResourceLoader.load(__JrQF.__T0Lra)'
assert menu.count(mold) == 1, 'menu.gd chart loop not found: different game version?'
menu = menu.replace(mold, 'var __Ivbr=GlobalVariables.__llp_midi(__JrQF.__T0Lra)')
# custom maps: hash cached on the SD by the .mid file's MD5, computed once per map version
cold = '''					var __cR2y=MidiResource.new()
					__cR2y.load_file(__lAWq.__T0Lra)
					__lAWq.hash=GlobalVariables.__5Kpd(__cR2y)
'''
assert menu.count(cold) == 1, 'menu.gd custom map loop not found: different game version?'
menu = menu.replace(cold, '''					__lAWq.hash=GlobalVariables.__llp_custom_hash(__lAWq.__T0Lra)
''')
files.append(('menu.gd', menu.encode('utf-8')))

# 2. Switch button prompts
ctex, dest = {}, {}
for p in ents:
    if p.startswith('Sprites/ButtonPromps/Xbox/') and p.endswith('.png.import'):
        imp = pcktool.get(f, ents, p).decode('utf-8')
        d = re.search(r'path="res://([^"]+)"', imp).group(1)
        n = p.split('/')[-1][:-len('.png.import')]
        ctex[n], dest[n] = pcktool.get(f, ents, d), d
new_ctex, images = make_switch_prompts.build(ctex)
for n, b in new_ctex.items():
    files.append((dest[n], b))

os.makedirs(out_dir, exist_ok=True)
pcktool.write_pack(os.path.join(out_dir, name + '.switch.pck'), files, ver)
with open(os.path.join(out_dir, name + '.switch.md5'), 'w') as m:
    m.write(hashlib.md5(gv_orig).hexdigest() + '\n')
print('overlay:', len(files), 'files; GlobalVariables.gd md5', hashlib.md5(gv_orig).hexdigest())

# preview sheet of the new prompts
if len(sys.argv) > 5:
    from PIL import Image
    S = 8
    sheet = Image.new('RGBA', (len(images) * (18 * S + 10) + 10, 18 * S + 20), (40, 40, 60, 255))
    for i, (n, im) in enumerate(sorted(images.items())):
        sheet.alpha_composite(im.resize((18 * S, 18 * S), Image.NEAREST), (10 + i * (18 * S + 10), 10))
    sheet.save(sys.argv[5])
