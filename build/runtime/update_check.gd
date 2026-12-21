extends Node
# Lightners Live Plus — Switch port: tells the player when EzioEagle has released a newer game version.
# Runs as an autoload added by llp_port.cpp. Reads the version stored in the game's own scripts and the
# version numbers in the title of the latest post of the game's itch.io devlog. Silent on any failure.
# Disable with a line "--llp-no-update-check" in args.txt.

const FEED_URL := "https://ezioeagle.itch.io/lightners-live-plus/devlog.rss"
const PAGE := "ezioeagle.itch.io/lightners-live-plus"
const SHOW_SECONDS := 12.0

var _http: HTTPRequest


func _ready() -> void:
	if "--llp-no-update-check" in OS.get_cmdline_args() or "--llp-no-update-check" in OS.get_cmdline_user_args():
		print("[Switch port] Update check disabled.")
		return
	_http = HTTPRequest.new()
	_http.timeout = 15.0
	add_child(_http)
	_http.request_completed.connect(_on_feed)
	if _http.request(FEED_URL) != OK:
		_http.queue_free()


func installed_version() -> String:
	var re := RegEx.create_from_string('var \\w+="V(\\d+(?:\\.\\d+)+)"')
	var m := re.search(FileAccess.get_file_as_string("res://GlobalVariables.gd"))
	return m.get_string(1) if m else ""


static func latest_from_feed(xml: String) -> String:
	var item := xml.find("<item>")
	if item < 0:
		return ""
	var a := xml.find("<title>", item)
	var b := xml.find("</title>", a)
	if a < 0 or b < 0:
		return ""
	var best := ""
	for m in RegEx.create_from_string("\\d+(?:\\.\\d+)+").search_all(xml.substr(a + 7, b - a - 7)):
		if best == "" or compare(m.get_string(), best) > 0:
			best = m.get_string()
	return best


static func compare(x: String, y: String) -> int:
	var xs := x.split(".")
	var ys := y.split(".")
	for i in maxi(xs.size(), ys.size()):
		var xi := int(xs[i]) if i < xs.size() else 0
		var yi := int(ys[i]) if i < ys.size() else 0
		if xi != yi:
			return 1 if xi > yi else -1
	return 0


func _on_feed(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	_http.queue_free()
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		print("[Switch port] Update check failed (result %d, HTTP %d)." % [result, code])
		return
	var have := installed_version()
	var latest := latest_from_feed(body.get_string_from_utf8())
	print("[Switch port] Update check: installed V%s, latest V%s." % [have, latest])
	if have != "" and latest != "" and compare(latest, have) > 0:
		_show(have, latest)


func _show(have: String, latest: String) -> void:
	var text: String
	if OS.get_locale_language() == "pt":
		text = "Nova versão do jogo disponível: V%s (você tem a V%s).\nNo PC, baixe em %s e substitua o LightnersLivePlus.pck no cartão SD." % [latest, have, PAGE]
	else:
		text = "A new game version is available: V%s (you have V%s).\nOn your PC, download it from %s and replace LightnersLivePlus.pck on the SD card." % [latest, have, PAGE]
	print("LLP_UPDATE_NOTICE ", text.replace("\n", " "))
	var layer := CanvasLayer.new()
	layer.layer = 128
	add_child(layer)
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0, 0, 0, 0.85)
	style.border_color = Color(1, 1, 1)
	style.set_border_width_all(2)
	style.set_content_margin_all(10)
	panel.add_theme_stylebox_override("panel", style)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	panel.position.y = 12
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", Color(1, 1, 0.4))
	panel.add_child(label)
	layer.add_child(panel)
	await get_tree().process_frame
	panel.position.x = (panel.get_viewport_rect().size.x - panel.size.x) / 2.0
	await get_tree().create_timer(SHOW_SECONDS).timeout
	layer.queue_free()
