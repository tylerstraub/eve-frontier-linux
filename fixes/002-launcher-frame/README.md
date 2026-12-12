# 002 · Managed launcher frame

**Experimental developer build.** The Windows launcher draws its own frame. Its embedded page intentionally stops 10 pixels short of two edges. Leave that layout alone.

## Does this fit your setup?

**Applies when** — The Windows launcher itself clips its controls or shows white strips on the Wine X11 path. The patch targets a resizable top-level `EVE Frontier.exe` window of class `Chrome_WidgetWin_1` with specific window styles.

**Compatibility checks** — The generator checks two Wine source files. The launcher version and window styles can change independently. The geometry comparison used Openbox and bspwm on Xvfb. GNOME and NVIDIA are not conditions in the window match.

**Other setups** — For a classic Windows title bar on the game, check [004](../004-gnome-game-frame/). For Wine native Wayland, a different launcher window class or a source mismatch, skip this build.

[Check your environment](../../guides/environment.md) · [Test record](RESULTS.md)

## Sluggish launcher input

If the launcher draws correctly but responds slowly to clicks, skip the Wine build. Note your current launcher settings, turn off **Hardware acceleration** and **High DPI support**, then quit and reopen the launcher. Compare the same controls and check that text remains readable. Restore your previous settings and reopen the launcher if responsiveness or scaling gets worse, or if you see no benefit.

[One player reported an improvement](RESULTS.md#launcher-responsiveness) after changing both settings together. The frame patch below addresses clipping. This observation concerns only the launcher.

## What changes

This experiment makes Wine use the launcher client rectangle as the visible rectangle, asks X11 for no second frame and preserves the resize hint during maximize. The window manager retains control. No window mask, background watcher, launcher archive edit or registry override is needed.

## Build in isolation

Tested on Ubuntu 26.04 x86-64 with launcher `1.13.1-c128-c9b722c`, Proton Experimental Steam build `27263902` and [Valve Wine at 9e1b158](https://github.com/ValveSoftware/wine/tree/9e1b158b072aa45e46e316b60cfac44dedeaed3b). This is a source experiment for a separate runner. Rebuilding two Unix libraries can introduce ABI or dependency differences outside the frame change. Prefer a matching Proton build environment. Never replace the files in a Steam-managed installation.

Use Python 3.10+, a disposable checkout of that exact Wine revision, Wine build dependencies including X11, EGL, Vulkan, FreeType and Fontconfig development headers, and a separate copy of the tested Proton distribution. Set WINE_SRC to the disposable source tree and RUNNER to the copy. Start in this fix directory. The generator validates both source hashes and writes only two replacement C files below a fresh output directory. The subsequent copy modifies the disposable checkout.

```sh
set -eu
: "${WINE_SRC:?}" "${RUNNER:?}"
work=$(mktemp -d)
python3 prepare.py --wine "$WINE_SRC" --out "$work/generated"
for part in win32u winex11.drv; do
    cp "$work/generated/dlls/$part/window.c" "$WINE_SRC/dlls/$part/window.c"
done
(cd "$WINE_SRC" && ./autogen.sh)
mkdir "$work/build"
cd "$work/build"
"$WINE_SRC/configure" --enable-win64 --with-x --without-wayland --disable-tests CFLAGS="-O2 -g0"
make -j8 dlls/win32u/win32u.so dlls/winex11.drv/winex11.so
```

Review configure results and runtime library compatibility. With the copy stopped, install the two outputs into its existing `files/lib/wine/x86_64-unix/` directory as `win32u.so` and `winex11.so`. Use a disposable prefix. Start the launcher with that runner and `EVE_FRONTIER_MANAGED_FRAME=1`. Keep window management enabled. The change checks the exact executable basename, Chromium window class and frame style. Other programs in the prefix still load the rebuilt libraries.

## Verify and rollback

Run `python3 -m unittest discover -s tests -v` from the repository root. Compare the same launch with the flag absent and present. Check all controls, the right and bottom edges, maximize coverage, exact restore geometry, pointer alignment, exit and relaunch. Test acceleration separately. See [measurements and limits](RESULTS.md).

To roll back, quit the launcher, return to the stock runner and remove the flag. Keep the original prefix and launch settings available. Retest after any launcher, Wine, Proton, graphics or window manager update. A [DX11 follow-up](RESULTS.md#game-window-follow-up-on-2026-12-11) reached character selection. Check game-window maximize and restore separately from the launcher. A later manual DX12 launch reached the world with 001 configured. See [scope and limits](RESULTS.md).
