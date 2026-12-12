# 004 · Test record

2026-12-11 · Ubuntu 26.04.1 x86-64 · Proton Experimental 27263902 derivative with 002 · Stillness 3797278 baseline

A manual game launch under GNOME showed classic Windows decorations. Earlier private tests used Openbox or manually requested a frame from Mutter's helper. Neither exercised Wine's GNOME detection.

The 002 rebuild reproduced the previous win32u and winex11 libraries byte for byte. The combined build changed only winex11 among those libraries. A disposable Win32 program created an 800×600 overlapped window on private Xvfb. The X11 window manager properties advertised GNOME Shell to exercise the Mutter branch. No GNOME compositor was running on that display. No user input was injected.

| Runner and probe | Motif decoration bits | X11 window size |
| --- | --- | --- |
| 002, exefile.exe | 0x0 | 800×600 |
| 002 + 004 enabled, exefile.exe | 0x7a | 792×573 |
| 002 + 004 enabled, identical program named other.exe | 0x0 | 800×600 |

Only the matching probe requested desktop decorations. These measurements cover the Wine request and exclusion of the Win32 frame area. The offline 001 builder also reproduced the existing shader with this runner. Live GNOME appearance, game launch on 004, pointer behavior, maximize, gameplay and independent reproduction remain unverified. No game assets or runner binaries are distributed.
