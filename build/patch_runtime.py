#!/usr/bin/env python3
"""Patches bavvtm/godot-platform-switch for the Lightners Live Plus port.

1. Release template built with -O2 instead of -Os (speed over size).
2. CPU boost watchdog: when a main-loop iteration runs long (scene/resource
   loading), switch to ApmCpuBoostMode_FastLoad (1785 MHz) until loading ends.
3. Overlay pack: after the main pack is mounted, mount "<name>.switch.pck"
   (Switch button prompts + precomputed chart hashes) only if the main pack's
   res://GlobalVariables.gd matches the MD5 in "<name>.switch.md5".

Idempotent: running it twice changes nothing the second time.
Usage: python3 patch_runtime.py /work/godot-platform-switch
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])
ov = root / "platform-overlay"
MARK = "LLP-SWITCH-PATCH"


def edit(path, old, new):
    text = path.read_text()
    if MARK in text and new in text:
        return
    if old not in text:
        raise SystemExit(f"pattern not found in {path}:\n{old}")
    path.write_text(text.replace(old, new, 1))


# 1. -O2 for release
edit(ov / "detect.py",
     'env.Prepend(CCFLAGS=["-Os"])',
     'env.Prepend(CCFLAGS=["-O2"])  # LLP-SWITCH-PATCH')

# 2. CPU boost watchdog in the main loop
edit(ov / "os_switch.cpp",
     '#include "os_switch.h"',
     '''#include "os_switch.h"

// LLP-SWITCH-PATCH: CPU boost while the main loop is stuck loading.
#include <atomic>
#include <thread>

static std::atomic<uint64_t> llp_iter_start_ms{ 0 };
static std::atomic<bool> llp_in_iter{ false };
static std::atomic<bool> llp_wd_exit{ false };

static void llp_boost_watchdog() {
	bool boosted = false;
	uint64_t last_loading = 0;
	while (!llp_wd_exit.load()) {
		svcSleepThread(10000000ULL); // 10 ms
		const uint64_t now = nx::millis();
		const bool loading = llp_in_iter.load() && (now - llp_iter_start_ms.load()) >= 50;
		if (loading) {
			last_loading = now;
		}
		const bool want = loading || (last_loading != 0 && now - last_loading < 750);
		if (want != boosted) {
			appletSetCpuBoostMode(want ? ApmCpuBoostMode_FastLoad : ApmCpuBoostMode_Normal);
			boosted = want;
		}
	}
	if (boosted) {
		appletSetCpuBoostMode(ApmCpuBoostMode_Normal);
	}
}''')

edit(ov / "os_switch.cpp",
     '''	bool last_in_focus = true;
	while (appletMainLoop()) {''',
     '''	bool last_in_focus = true;
	std::thread llp_wd(llp_boost_watchdog); // LLP-SWITCH-PATCH
	while (appletMainLoop()) {''')

edit(ov / "os_switch.cpp",
     '''		DisplayServer::get_singleton()->process_events();
		if (Main::iteration()) {
			break;
		}''',
     '''		DisplayServer::get_singleton()->process_events();
		llp_iter_start_ms.store(nx::millis()); // LLP-SWITCH-PATCH
		llp_in_iter.store(true);
		const bool llp_quit = Main::iteration();
		llp_in_iter.store(false);
		if (llp_quit) {
			break;
		}''')

edit(ov / "os_switch.cpp",
     '''	TRACE("Main loop exited, finalizing MainLoop.");''',
     '''	llp_wd_exit.store(true); // LLP-SWITCH-PATCH
	llp_wd.join();
	TRACE("Main loop exited, finalizing MainLoop.");''')

# 3. Overlay pack after the main pack is mounted
edit(ov / "godot_switch.cpp",
     '#include "os_switch.h"',
     '''#include "os_switch.h"

// LLP-SWITCH-PATCH: optional overlay pack next to the .nro
#include "core/io/file_access.h"
#include "core/io/file_access_pack.h"

static void llp_mount_overlay(const char *p_argv0) {
	String exe = String::utf8(p_argv0 ? p_argv0 : "");
	if (exe.is_empty()) {
		return;
	}
	if (!exe.begins_with("sdmc:")) {
		exe = exe.begins_with("/") ? "sdmc:" + exe : "sdmc:/switch/" + exe;
	}
	const String base = exe.get_basename();
	const String overlay = base + ".switch.pck";
	const String md5_file = base + ".switch.md5";
	if (!FileAccess::exists(overlay) || !FileAccess::exists(md5_file)) {
		return;
	}
	const String want = FileAccess::get_file_as_string(md5_file).strip_edges();
	const String have = FileAccess::get_md5("res://GlobalVariables.gd");
	if (want != have) {
		print_line(vformat("[Switch port] %s skipped: made for another game version (%s != %s).", overlay, want, have));
		return;
	}
	const Error err = PackedData::get_singleton()->add_pack(overlay, true, 0);
	print_line(vformat("[Switch port] Overlay %s: %s", overlay, err == OK ? "mounted" : "failed"));
}''')

edit(ov / "godot_switch.cpp",
     '''		if (err == OK) {
			err = Main::setup2();''',
     '''		if (err == OK) {
			llp_mount_overlay(argv[0]); // LLP-SWITCH-PATCH
			err = Main::setup2();''')

print("runtime patched")
