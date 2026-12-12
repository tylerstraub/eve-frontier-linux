# 004 · Test record

2026-12-11 · Ubuntu 26.04.1 x86-64 · Proton Experimental 27263902 derivative with 002 · Stillness 3797278 baseline

A manual game launch under GNOME showed classic Windows decorations. Earlier private tests used Openbox or manually requested a frame from Mutter's helper. Neither exercised Wine's GNOME detection.

The 002 rebuild reproduced the previous win32u and winex11 libraries byte for byte. The combined build changed only winex11 among those libraries. A disposable Win32 program created an 800×600 overlapped window on private Xvfb. The X11 window manager properties advertised GNOME Shell to exercise the Mutter branch. No GNOME compositor was running on that display. No user input was injected.

| Runner and probe | Motif decoration bits | X11 window size |
| --- | --- | --- |
| 002, exefile.exe | 0x0 | 800×600 |
| 002 + 004 enabled, exefile.exe | 0x7a | 792×573 |
| 002 + 004 enabled, identical program named other.exe | 0x0 | 800×600 |

Only the matching probe requested desktop decorations. These measurements cover the Wine request and exclusion of the Win32 frame area. The offline 001 builder also reproduced the existing shader with this runner. No game assets or runner binaries are distributed.

## 2026-12-11 · Manual GNOME launch

On the same host, the player reported that the game window looked as expected after switching from 002 to the combined 002 + 004 runner. The running game loaded the 004 X11 library and DX12 renderer with `EVE_FRONTIER_GNOME_FRAME=1`. The saved window size also changed before launch. Exact geometry was not measured.

This check covered appearance at launch.

## 2026-12-12 · Cycle 7 follow-up

The same player reported successful resizing, minimizing, restoring and sustained gameplay on the combined GNOME setup with runner 005. The report does not isolate the effect of 004. Exact maximize geometry, pointer alignment and independent reproduction remain unverified.
