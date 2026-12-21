// Lightners Live Plus — Switch port glue (compiled into the Godot Switch runtime).
//
// After Main::setup2() and before Main::start(), this:
//  1. If "<nro name>.switch.pck" is missing or was made for another game pack (game update), builds it
//     on the console from the user's own pack, whatever the game version:
//     - Nintendo Switch button prompts, redrawn from the game's own Xbox prompt pixel art;
//     - small patches to GlobalVariables.gd / menu.gd, found by regular expressions so they survive
//       renamed (obfuscated) identifiers; skipped as a whole if any pattern is not found;
//     - res://switch_port/hash_cache.json: the chart hashes precomputed on PC, kept only for charts whose
//       file MD5 still matches; other charts are hashed once on the console and cached in user://.
//     - res://switch_port/update_check.gd, an autoload that tells the player when a newer game version
//       is out (reads the itch.io devlog feed; silent on failure).
//  2. Mounts it over the main pack and registers the update-check autoload.
// Nothing from the game is shipped with the runtime: every patched file is produced from the user's pack.

#include "core/config/project_settings.h"
#include "core/io/dir_access.h"
#include "core/io/file_access.h"
#include "core/io/file_access_pack.h"
#include "core/io/image.h"
#include "core/io/json.h"
#include "core/io/marshalls.h"
#include "core/io/pck_packer.h"
#include "core/string/print_string.h"
#include "modules/regex/regex.h"

#include "llp_port_data.gen.h"

namespace {

bool px_white(const Ref<Image> &p_im, int x, int y) {
	const Color c = p_im->get_pixel(x, y);
	return c.a > 0.0f && c.r > 0.99f && c.g > 0.99f && c.b > 0.99f;
}

bool px_black(const Ref<Image> &p_im, int x, int y) {
	const Color c = p_im->get_pixel(x, y);
	return c.a > 0.0f && c.r < 0.01f && c.g < 0.01f && c.b < 0.01f;
}

Vector<Point2i> glyph(const Ref<Image> &p_im) {
	Vector<Point2i> pts;
	for (int y = 0; y < p_im->get_height(); y++) {
		for (int x = 0; x < p_im->get_width(); x++) {
			if (p_im->get_pixel(x, y).a > 0.0f && !px_white(p_im, x, y) && !px_black(p_im, x, y)) {
				pts.push_back(Point2i(x, y));
			}
		}
	}
	return pts;
}

Ref<Image> copy_of(const Ref<Image> &p_im) {
	Ref<Image> im;
	im.instantiate();
	im->copy_from(p_im);
	return im;
}

void paint(const Ref<Image> &p_im, const Vector<Point2i> &p_pts, const Point2i &p_ofs = Point2i()) {
	for (const Point2i &p : p_pts) {
		p_im->set_pixel(p.x + p_ofs.x, p.y + p_ofs.y, Color(1, 1, 1, 1));
	}
}

void clear_box(const Ref<Image> &p_im, int x0, int y0, int x1, int y1) {
	for (int y = y0; y <= y1; y++) {
		for (int x = x0; x <= x1; x++) {
			if (px_white(p_im, x, y)) {
				p_im->set_pixel(x, y, Color(0, 0, 0, 1));
			}
		}
	}
}

Ref<Image> swap_letter(const Ref<Image> &p_base, const Vector<Point2i> &p_src) {
	Ref<Image> im = copy_of(p_base);
	for (const Point2i &p : glyph(p_base)) {
		im->set_pixel(p.x, p.y, Color(0, 0, 0, 1));
	}
	paint(im, p_src);
	return im;
}

Vector<Point2i> letter_L(int x, int y) {
	Vector<Point2i> v;
	for (int i = 0; i < 6; i++) {
		v.push_back(Point2i(x, y + i));
	}
	for (int i = 1; i < 4; i++) {
		v.push_back(Point2i(x + i, y + 5));
	}
	return v;
}

Vector<Point2i> letter_Z(int x, int y) {
	Vector<Point2i> v;
	for (int i = 0; i < 4; i++) {
		v.push_back(Point2i(x + i, y));
		v.push_back(Point2i(x + i, y + 5));
	}
	v.push_back(Point2i(x + 3, y + 1));
	v.push_back(Point2i(x + 2, y + 2));
	v.push_back(Point2i(x + 1, y + 3));
	v.push_back(Point2i(x, y + 4));
	return v;
}

// CompressedTexture2D (GST2) with one WebP-encoded level: payload size at 52, payload at 56.
bool ctex_decode(const Vector<uint8_t> &p_ctex, Ref<Image> &r_im) {
	if (p_ctex.size() < 56 || memcmp(p_ctex.ptr(), "GST2", 4) != 0) {
		return false;
	}
	const uint32_t n = decode_uint32(p_ctex.ptr() + 52);
	if (decode_uint32(p_ctex.ptr() + 36) != 2 || 56 + (int64_t)n > p_ctex.size()) {
		return false;
	}
	r_im.instantiate();
	if (r_im->load_webp_from_buffer(p_ctex.slice(56, 56 + n)) != OK) {
		return false;
	}
	r_im->convert(Image::FORMAT_RGBA8);
	return true;
}

Vector<uint8_t> ctex_encode(const Vector<uint8_t> &p_template, const Ref<Image> &p_im) {
	const uint32_t old_n = decode_uint32(p_template.ptr() + 52);
	const Vector<uint8_t> data = p_im->save_webp_to_buffer(false);
	Vector<uint8_t> out = p_template.slice(0, 52);
	out.resize(56);
	encode_uint32(data.size(), out.ptrw() + 52);
	out.append_array(data);
	out.append_array(p_template.slice(56 + old_n));
	return out;
}

String import_target(const String &p_import) {
	const String s = FileAccess::get_file_as_string(p_import);
	const int a = s.find("path=\"res://");
	if (a < 0) {
		return String();
	}
	const int b = s.find("\"", a + 6);
	return b < 0 ? String() : s.substr(a + 6, b - a - 6);
}

bool add_prompts(PCKPacker &p_pk) {
	static const char *names[] = { "Select", "Cancel", "Menu", "Quit", "Wipe", "LB", "RB", "Pause",
		"spr_controllersetup_xinput_8", "spr_controllersetup_xinput_9", "spr_controllersetup_xinput_13" };
	HashMap<String, Ref<Image>> img;
	HashMap<String, Vector<uint8_t>> ctex;
	HashMap<String, String> dest;
	for (const char *n : names) {
		const String path = import_target(String("res://Sprites/ButtonPromps/Xbox/") + n + ".png.import");
		Ref<Image> im;
		const Vector<uint8_t> bytes = path.is_empty() ? Vector<uint8_t>() : FileAccess::get_file_as_bytes(path);
		if (!ctex_decode(bytes, im) || im->get_width() != 18 || im->get_height() != 18) {
			print_line(vformat("[Switch port] Button prompt %s not recognized, keeping Xbox prompts.", n));
			return false;
		}
		img[n] = im;
		ctex[n] = bytes;
		dest[n] = path;
	}

	// The runtime maps Switch buttons by position (Xbox layout), so each prompt keeps its
	// position and gets the Switch label: A->B, B->A, X->Y, Y->X, LB/RB->L/R, LT/RT->ZL/ZR, Start->+, Back->-.
	HashMap<String, Ref<Image>> out;
	const Vector<Point2i> gA = glyph(img["Select"]), gB = glyph(img["Cancel"]), gX = glyph(img["Menu"]), gY = glyph(img["Quit"]);
	out["Select"] = swap_letter(img["Select"], gB);
	out["Cancel"] = swap_letter(img["Cancel"], gA);
	out["Menu"] = swap_letter(img["Menu"], gY);
	out["Quit"] = swap_letter(img["Quit"], gX);
	out["Wipe"] = swap_letter(img["Wipe"], gX);

	Vector<Point2i> r_glyph; // the "R" of "RB", moved to origin
	for (int y = 7; y <= 12; y++) {
		for (int x = 5; x <= 8; x++) {
			if (px_white(img["RB"], x, y)) {
				r_glyph.push_back(Point2i(x - 5, y));
			}
		}
	}
	Ref<Image> im = copy_of(img["LB"]);
	clear_box(im, 2, 7, 15, 12);
	paint(im, letter_L(7, 7));
	out["LB"] = im;
	im = copy_of(img["RB"]);
	clear_box(im, 2, 7, 15, 12);
	paint(im, r_glyph, Point2i(7, 0));
	out["RB"] = im;
	im = copy_of(img["spr_controllersetup_xinput_8"]);
	clear_box(im, 2, 9, 15, 14);
	paint(im, letter_Z(3, 9));
	paint(im, letter_L(9, 9));
	out["spr_controllersetup_xinput_8"] = im;
	im = copy_of(img["spr_controllersetup_xinput_9"]);
	clear_box(im, 2, 9, 15, 14);
	paint(im, letter_Z(3, 9));
	paint(im, r_glyph, Point2i(9, 2));
	out["spr_controllersetup_xinput_9"] = im;

	Vector<Point2i> plus, minus;
	for (int i = 0; i < 5; i++) {
		plus.push_back(Point2i(8, 7 + i));
		plus.push_back(Point2i(6 + i, 9));
		minus.push_back(Point2i(6 + i, 9));
	}
	im = copy_of(img["Pause"]);
	clear_box(im, 3, 6, 13, 12);
	paint(im, plus);
	out["Pause"] = im;
	im = copy_of(img["spr_controllersetup_xinput_13"]);
	clear_box(im, 3, 5, 13, 13);
	paint(im, minus);
	out["spr_controllersetup_xinput_13"] = im;

	for (const KeyValue<String, Ref<Image>> &E : out) {
		if (p_pk.add_file_from_buffer(dest[E.key], ctex_encode(ctex[E.key], E.value)) != OK) {
			return false;
		}
	}
	return true;
}

Vector<uint8_t> utf8_bytes(const String &p_s) {
	const CharString cs = p_s.utf8();
	Vector<uint8_t> v;
	v.resize(cs.length());
	memcpy(v.ptrw(), cs.get_data(), cs.length());
	return v;
}

bool patch_scripts(HashMap<String, String> &r_out) {
	for (int i = 0; i < LLP_PATCH_COUNT; i++) {
		const String file = LLP_PATCHES[i][0];
		const String text = r_out.has(file) ? r_out[file] : FileAccess::get_file_as_string("res://" + file);
		Ref<RegEx> re = RegEx::create_from_string(String::utf8(LLP_PATCHES[i][1]));
		if (re.is_null() || !re->is_valid()) {
			return false;
		}
		const TypedArray<RegExMatch> found = re->search_all(text);
		if (found.size() != 1) {
			print_line(vformat("[Switch port] Patch %d for %s matched %d times; skipping script tweaks.", i, file, found.size()));
			return false;
		}
		const Ref<RegExMatch> m = found[0];
		String rep = String::utf8(LLP_PATCHES[i][2]);
		const Dictionary names = m->get_names();
		for (const Variant &k : names.keys()) {
			rep = rep.replace("@" + String(k) + "@", m->get_string(k));
		}
		r_out[file] = text.substr(0, m->get_start(0)) + rep + text.substr(m->get_end(0));
	}
	return true;
}

void scan_charts(const String &p_dir, int p_depth, Vector<String> &r_out) {
	Ref<DirAccess> da = DirAccess::open(p_dir);
	if (da.is_null()) {
		return;
	}
	for (const String &f : da->get_files()) {
		if (f.ends_with(".mid.import")) {
			r_out.push_back(p_dir.path_join(f.trim_suffix(".import")));
		}
	}
	if (p_depth > 0) {
		for (const String &d : da->get_directories()) {
			scan_charts(p_dir.path_join(d), p_depth - 1, r_out);
		}
	}
}

String chart_table() {
	const Variant parsed = JSON::parse_string(String::utf8(LLP_HASH_TABLE_JSON));
	const Dictionary pc = parsed.get_type() == Variant::DICTIONARY ? Dictionary(parsed) : Dictionary();
	Vector<String> charts;
	scan_charts("res://Charts", 2, charts);
	Dictionary out;
	int reused = 0;
	for (const String &p : charts) {
		const String dest = import_target(p + ".import");
		const String md5 = dest.is_empty() ? String() : FileAccess::get_md5(dest);
		if (md5.is_empty()) {
			continue;
		}
		if (pc.has(p) && Dictionary(pc[p]).get("md5", "") == md5) {
			out[p] = pc[p];
			reused++;
		} else {
			Dictionary e;
			e["md5"] = md5;
			out[p] = e;
		}
	}
	print_line(vformat("[Switch port] Charts: %d found, %d with precomputed hashes (" LLP_TABLE_VERSION "), %d to hash on first use.", charts.size(), reused, charts.size() - reused));
	return JSON::stringify(out);
}

bool build_overlay(const String &p_path) {
	PCKPacker pk;
	if (pk.pck_start(p_path) != OK) {
		return false;
	}
	if (pk.add_file_from_buffer("res://switch_port/update_check.gd", utf8_bytes(String::utf8(LLP_UPDATE_CHECK_GD))) != OK) {
		return false;
	}
	int added = 1;
	HashMap<String, String> patched;
	if (patch_scripts(patched)) {
		for (const KeyValue<String, String> &E : patched) {
			if (pk.add_file_from_buffer("res://" + E.key, utf8_bytes(E.value)) != OK) {
				return false;
			}
		}
		if (pk.add_file_from_buffer("res://switch_port/hash_cache.json", utf8_bytes(chart_table())) != OK) {
			return false;
		}
		added++;
	}
	if (add_prompts(pk)) {
		added++;
	}
	return added > 0 && pk.flush() == OK;
}

} // namespace

void llp_port_setup(const char *p_argv0) {
	String exe = String::utf8(p_argv0 ? p_argv0 : "");
	if (exe.is_empty()) {
		return;
	}
#ifdef __SWITCH__
	if (!exe.begins_with("sdmc:")) {
		exe = exe.begins_with("/") ? "sdmc:" + exe : "sdmc:/switch/" + exe;
	}
#endif
	const String base = exe.get_basename();
	const String overlay = base + ".switch.pck";
	const String stamp_file = base + ".switch.md5";

	// Identifies the user's game pack: a game update changes at least one of these.
	Ref<FileAccess> main_pack = FileAccess::open(base + ".pck", FileAccess::READ);
	const String stamp = FileAccess::get_md5("res://GlobalVariables.gd") + " " + FileAccess::get_md5("res://menu.gd") + " " +
			itos(main_pack.is_valid() ? (int64_t)main_pack->get_length() : 0) + " " + LLP_PORT_REV;
	main_pack.unref();

	bool ready = FileAccess::exists(overlay) && FileAccess::exists(stamp_file) &&
			FileAccess::get_file_as_string(stamp_file).strip_edges() == stamp;

	if (!ready) {
		print_line("[Switch port] Building " + overlay + " from your game pack...");
		const String tmp = overlay + ".tmp";
		Ref<DirAccess> da = DirAccess::create(DirAccess::ACCESS_FILESYSTEM);
		if (!build_overlay(tmp)) {
			print_line("[Switch port] Could not build the Switch tweaks; running without them.");
			da->remove(tmp);
			return;
		}
		if (da->file_exists(overlay)) {
			da->remove(overlay);
		}
		if (da->rename(tmp, overlay) != OK) {
			return;
		}
		Ref<FileAccess> f = FileAccess::open(stamp_file, FileAccess::WRITE);
		if (f.is_valid()) {
			f->store_string(stamp + "\n");
		}
	}

	const Error err = PackedData::get_singleton()->add_pack(overlay, true, 0);
	print_line(vformat("[Switch port] %s: %s", overlay, err == OK ? "mounted" : "failed to mount"));
	if (err == OK && FileAccess::exists("res://switch_port/update_check.gd")) {
		ProjectSettings::get_singleton()->set("autoload/LlpUpdateCheck", "*res://switch_port/update_check.gd");
	}
}
