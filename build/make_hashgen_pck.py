"""Builds a temporary full pack whose GlobalVariables.gd dumps every built-in chart hash and quits.
Run with a desktop Godot 4.7 template + godot-midi to produce hash_cache.json (see gen in README)."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
import pcktool

src, dst, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
f, ents, ver = pcktool.read_index(src)
gv = pcktool.get(f, ents, 'GlobalVariables.gd').decode('utf-8')
anchor = 'func _enter_tree() -> void:\n'
assert anchor in gv
gen = '''
func __llp_gen():
	var out := {}
	var root := "res://Charts/"
	for chapter in ResourceLoader.list_directory(root):
		if not chapter.ends_with("/"): continue
		for song in ResourceLoader.list_directory(root + chapter):
			if not song.ends_with("/"): continue
			for f in ResourceLoader.list_directory(root + chapter + song):
				if f.ends_with(".mid"):
					var p: String = root + chapter + song + f
					var r = ResourceLoader.load(p)
					var names := []
					for t in r.tracks: names.push_back(t.name)
					out[p] = {"hash": __5Kpd(r), "tracks": names}
	var fa := FileAccess.open("%s", FileAccess.WRITE)
	fa.store_string(JSON.stringify(out, "\\t"))
	fa.close()
	print("HASHES ", out.size())
	get_tree().quit()
''' % out_json
gv = gv.replace(anchor, anchor + '\t__llp_gen()\n\treturn\n') + gen
files = []
for p, (off, size, md5, fl) in ents.items():
    files.append((p, gv.encode('utf-8') if p == 'GlobalVariables.gd' else (f, off, size)))
pcktool.write_pack(dst, files, ver)
print('written', dst, len(files))
