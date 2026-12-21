#!/usr/bin/env python3
"""Patches bavvtm/godot-platform-switch for the Lightners Live Plus port.

1. Release template built with -O2 instead of -Os (speed over size).
2. CPU boost watchdog: when a main-loop iteration runs long (scene/resource
   loading), switch to ApmCpuBoostMode_FastLoad (1785 MHz) until loading ends.
3. llp_port.cpp: after Main::setup2(), builds "<name>.switch.pck" on the console from the
   user's own game pack (Switch button prompts, script patches, chart hash table) and mounts it.
   Rebuilt automatically when the game pack changes. Run gen_port_data.py first.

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

# 3. Switch port glue (llp_port.cpp): builds/mounts "<name>.switch.pck" between setup2 and start
import shutil
here = Path(__file__).resolve().parent
shutil.copy(here / "runtime" / "llp_port.cpp", ov / "llp_port.cpp")
shutil.copy(here / "runtime" / "llp_port_data.gen.h", ov / "llp_port_data.gen.h")

edit(ov / "SCsub",
     '''  "joypad_switch.cpp",
]''',
     '''  "joypad_switch.cpp",
  "llp_port.cpp",  # LLP-SWITCH-PATCH
]''')

edit(ov / "godot_switch.cpp",
     '#include "switch_wrap.h"',
     '''#include "switch_wrap.h"

void llp_port_setup(const char *p_argv0); // LLP-SWITCH-PATCH (llp_port.cpp)''')

edit(ov / "godot_switch.cpp",
     '''			int start_ret = Main::start();''',
     '''			llp_port_setup(argv[0]); // LLP-SWITCH-PATCH
			int start_ret = Main::start();''')

print("runtime patched")
