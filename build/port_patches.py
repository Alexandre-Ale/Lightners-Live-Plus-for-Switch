"""Patches applied to the user's own game scripts by the Switch runtime (llp_port.cpp).

The game's scripts are obfuscated and names may change between game updates, so each patch is a
regular expression (PCRE2 / Python syntax) that captures the names it needs; @NAME@ in the
replacement is filled with the named group. Each pattern must match exactly once, otherwise the
script patches are skipped (the Switch button prompts are still applied).
"""
import re

# Game version the precomputed chart hash table was made from. Other versions work too:
# charts whose file MD5 differs are hashed on the console once and cached.
TABLE_VERSION = 'V1.7.1.2'

GV_PAT = r'func (?P<H>\w+)\((?P<A>\w+)\):\n\tvar (?P<V>\w+)=str\(var_to_bytes\((?P=A)\.tracks\)\)\n'

GV_NEW = '''class __LlpMidi:
	var tracks=[]
	var __llp_hash=""
var __llp_hc=null
var __llp_cc=null
const __llp_cf="user://switch_custom_hash_cache.json"
func __llp_load_cc():
	if __llp_cc==null:
		__llp_cc={}
		if FileAccess.file_exists(__llp_cf):
			var __llp_d=JSON.parse_string(FileAccess.get_file_as_string(__llp_cf))
			if __llp_d is Dictionary:__llp_cc=__llp_d
func __llp_save_cc():
	var fa=FileAccess.open(__llp_cf,FileAccess.WRITE)
	if fa:fa.store_string(JSON.stringify(__llp_cc))
func __llp_midi(p):
	if __llp_hc==null:
		__llp_hc={}
		var __llp_d=JSON.parse_string(FileAccess.get_file_as_string("res://switch_port/hash_cache.json"))
		if __llp_d is Dictionary:__llp_hc=__llp_d
	if not __llp_hc.has(p):return ResourceLoader.load(p)
	var e=__llp_hc[p]
	if not e.has("hash"):
		__llp_load_cc()
		var k="chart:"+str(e["md5"])
		if __llp_cc.has(k):
			e=__llp_cc[k]
		else:
			var r=ResourceLoader.load(p)
			var names=[]
			for t in r.tracks:names.push_back(t.name)
			__llp_cc[k]={"hash":@H@(r),"tracks":names}
			__llp_save_cc()
			return r
	var m=__LlpMidi.new()
	m.__llp_hash=e["hash"]
	for t in e["tracks"]:m.tracks.push_back({"name":t})
	return m
func __llp_custom_hash(p):
	__llp_load_cc()
	var k=FileAccess.get_md5(p)
	if k!="" and __llp_cc.has(k):return __llp_cc[k]
	var m=MidiResource.new()
	m.load_file(p)
	var h=@H@(m)
	if k!="":
		__llp_cc[k]=h
		__llp_save_cc()
	return h
func @H@(@A@):
	if @A@ is __LlpMidi:return @A@.__llp_hash
	var @V@=str(var_to_bytes(@A@.tracks))
'''

MENU_PAT_1 = r'var (?P<X>\w+)=ResourceLoader\.load\((?P<Y>\w+\.\w+)\)(?=(?:\n[^\n]*){0,8}?(?P=X)\.tracks)'
MENU_NEW_1 = 'var @X@=GlobalVariables.__llp_midi(@Y@)'

MENU_PAT_2 = r'(?P<I>\t+)var (?P<M>\w+)=MidiResource\.new\(\)\n(?P=I)(?P=M)\.load_file\((?P<P>[\w.]+)\)\n(?P=I)(?P<T>[\w.]+)=GlobalVariables\.\w+\((?P=M)\)\n'
MENU_NEW_2 = '@I@@T@=GlobalVariables.__llp_custom_hash(@P@)\n'

PATCHES = [
    ('GlobalVariables.gd', GV_PAT, GV_NEW),
    ('menu.gd', MENU_PAT_1, MENU_NEW_1),
    ('menu.gd', MENU_PAT_2, MENU_NEW_2),
]


def apply(files):
    # files: dict name -> str. Returns the patched files; raises ValueError if a pattern does not match once.
    out = {}
    for name, pat, tmpl in PATCHES:
        text = out.get(name, files[name])
        ms = list(re.finditer(pat, text))
        if len(ms) != 1:
            raise ValueError(f'{name}: pattern matched {len(ms)} times')
        m = ms[0]
        rep = re.sub(r'@(\w+)@', lambda g: m.group(g.group(1)), tmpl)
        out[name] = text[:m.start()] + rep + text[m.end():]
    return out
