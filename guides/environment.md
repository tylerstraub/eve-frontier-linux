# Check your environment

Use the [symptom table](../README.md#compatibility-fixes) to choose a candidate. Check just the components that candidate touches. A test on one machine tells you where someone saw a result. A version check in a builder tells you which inputs it accepts. Neither guarantees the game will work on your machine.

## What was tested

| Component | Recorded setup | Why it matters |
| --- | --- | --- |
| Host | Ubuntu 26.04.1 x86-64, native Steam, non-Steam shortcut | The installation paths and runner instructions assume this packaging. Other distributions and Steam packages have no independent result here. |
| Game | Launcher `1.13.1-c128-c9b722c`, Stillness Cycle 7 `3797278` | Launcher and game update separately. 002 targets the launcher. 001, 005 and 007 check the game build, and 006 documents an install check for it. |
| Runtime | Proton Experimental Steam build `27263902` and local derivatives | The label “Experimental” can stay the same across updates. 002 and 004 depend on specific Valve Wine sources. 005 also depends on the Steam Runtime 4 layout. |
| Renderer | RTX 5090, NVIDIA `620.73.04`, VKD3D-Proton `91320c71a02fcd8` for DX12 | The graphics stack matters directly for 001 and 005. The same hardware was present for the other tests. No comparison on AMD or Intel graphics was made. |
| Desktop | GNOME Wayland with Xwayland for desktop play. Separate Xvfb tests included Openbox and bspwm. | Xwayland can run Wine's X11 windows in a Wayland session. The launcher and the game have different frame logic. |
| Input | Steam Controller with Steam Input producing virtual Xbox pad `28de:11ff` | 006 selects this virtual identity through Proton. A paired physical controller alone does not establish that the adapter will find it. |
| Audio | 48 kHz stereo headphones through a private PulseAudio sink | [007](../fixes/007-spatial-audio/) uses matching CachyOS Wine components and Steam Audio with the 005 graphics stack. Direct Steam playback needs testing. |

## Check only what you need

**Install or update.** Start with the [prefix guide](prefix.md). Check the launcher version separately from the game. For the tested default installation, read the build from the existing prefix. Replace the path before running this read-only check.

```sh
pfx='/replace/with/your/Frontier/pfx'
grep -E '^(build|codename)[[:space:]]*=' "$pfx/drive_c/CCP/EVE Frontier/stillness/start.ini"
```

If the file is missing, verify the game directory and whether the download finished. Keep the existing prefix. Check the selected compatibility tool in Steam and record its build if available. For a local runner include its base and any applied changes.

**Renderer.** Record DX11 or DX12 as requested in the shortcut and separately record what you verified in the game or diagnostics. Use “unknown” if necessary. Check the GPU the game actually uses, especially on hybrid systems. A hash match cannot identify that GPU.

- On a different GPU or driver, start with [003](../fixes/003-dx11-fallback/) for a world-entry hang. Leave [001](../fixes/001-dx12-world-entry/) aside until the new combination is validated. Never bypass a failed shader check.
- [005](../fixes/005-dlss/) addresses missing NVIDIA options on working DX12. A working DX12 setup needs no 001 change just to try 005. Keep any existing renderer workaround that your setup depends on.

**Window frames.** Check which window is affected. In the graphical session, `echo "$XDG_CURRENT_DESKTOP $XDG_SESSION_TYPE"` gives context. If available, run `xprop WM_CLASS _NET_WM_NAME` and click the affected window. A matching result identifies an X11 window even under Wayland. A failed query alone is inconclusive. Neither frame fix was validated on Wine's native Wayland driver.

- [002](../fixes/002-launcher-frame/) changes launcher geometry. Its Openbox maximize result addresses the launcher only.
- [004](../fixes/004-gnome-game-frame/) changes a Mutter-specific Wine decision. On KDE or another desktop where Wine does not detect Mutter, skip it. For game maximize or pointer problems, see [windowed testing](windowed.md).

**Controller.** Check that Steam recognizes the pad, Steam Input is enabled for the shortcut, a gamepad layout is active and the game has focus. On Linux this optional read-only check lists the names and IDs of input devices without reading input events.

```sh
for dev in /sys/class/input/event*/device; do
    [ -r "$dev/id/vendor" ] && [ -r "$dev/id/product" ] && [ -r "$dev/name" ] || continue
    printf '%s:%s %s\n' "$(cat "$dev/id/vendor")" "$(cat "$dev/id/product")" "$(cat "$dev/name")"
done
```

Seeing `28de:11ff` here establishes host visibility only. [006](../fixes/006-steam-input/) also needs XInput to expose that ID. The adapter was tested with the 005 runner. Its input code does not check the GPU, renderer or desktop. If flight already works and you want mouse controls, skip the adapter and use the [layout guide](controller.md).

## When versions change

Save the previous settings and try one change at a time. If a pinned input differs, keep your working configuration and [report the mismatch](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml). A custom runner can include several fixes. A successful combined run does not prove that every change was necessary. Report which component changed, which fixes were active and the last stage you verified. Omit private paths, serials and raw logs.
