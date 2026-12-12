# 004 · Request GNOME decorations for the game window

**Experimental developer build.** Try this if Windowed mode shows a classic Windows title bar under GNOME Xwayland. [Valve Wine at 9e1b158](https://github.com/ValveSoftware/wine/blob/9e1b158b072aa45e46e316b60cfac44dedeaed3b/dlls/winex11.drv/window.c#L533-L550) suppresses desktop decorations when it detects Mutter. A standalone title-bar preview misses that decision.

## Does this fit your setup?

**Applies when** — The game is windowed, the affected process is `exefile.exe` and Wine’s X11 driver detects Mutter. The observed setup was GNOME Wayland with Xwayland.

**Compatibility checks** — The generator accepts the pinned stock or 002-modified X11 source. The runtime change only affects the Mutter branch. The manual appearance check used 002 and 004 together. A standalone 004 build remains unverified in game.

**Other setups** — Skip this for other window managers where the Mutter check is false, native Wayland, borderless windows without a caption or maximize problems. For launcher clipping see [002](../002-launcher-frame/).

[Check your environment](../../guides/environment.md) · [Test record](RESULTS.md)

## What changes

This opt-in change lets Wine use its ordinary decoration policy for captioned, non-child windows of `exefile.exe`. Wine still decides whether a window is eligible, and GNOME draws the frame. Scope the flag to a dedicated Frontier runner because other games can use the same executable name. The change leaves the launcher's own styling alone. It does not force a resolution, alter the compositor or fix maximize behavior.

## Build in isolation

Use the [002 build prerequisites](../002-launcher-frame/README.md#build-in-isolation), including a disposable Valve Wine checkout at `9e1b158b072aa45e46e316b60cfac44dedeaed3b` and a separate copy of Proton Experimental build 27263902. Never replace Steam-managed files. Start at the repository root with WINE_SRC set to the disposable Wine tree.

The tested combination uses both 002 and 004. For 004 alone, skip the first generator and its loop. The generator accepts only the pinned stock X11 file or the exact output from 002.

```sh
set -eu
: "${WINE_SRC:?}"
work=$(mktemp -d)
python3 fixes/002-launcher-frame/prepare.py --wine "$WINE_SRC" --out "$work/launcher"
for part in win32u winex11.drv; do
    cp "$work/launcher/dlls/$part/window.c" "$WINE_SRC/dlls/$part/window.c"
done
python3 fixes/004-gnome-game-frame/prepare.py --wine "$WINE_SRC" --out "$work/game"
cp "$work/game/dlls/winex11.drv/window.c" "$WINE_SRC/dlls/winex11.drv/window.c"
(cd "$WINE_SRC" && ./autogen.sh)
mkdir "$work/build"
cd "$work/build"
"$WINE_SRC/configure" --enable-win64 --with-x --without-wayland --disable-tests CFLAGS="-O2 -g0"
make -j8 dlls/win32u/win32u.so dlls/winex11.drv/winex11.so
```

Check configure output, dependencies and ABI compatibility before installing. With the runner stopped, copy `dlls/winex11.drv/winex11.so` from the build into the runner copy's `files/lib/wine/x86_64-unix/`. For the combined build also install `dlls/win32u/win32u.so` there as in 002. Keep your previous runner intact.

## Verify and rollback

Start with a disposable prefix. Set `EVE_FRONTIER_GNOME_FRAME=1` in the dedicated runner environment. Keep `EVE_FRONTIER_MANAGED_FRAME=1` for 002 if used. Avoid changing renderer settings during comparison. Compare the same game with the new flag absent and enabled. Check for a single desktop title bar, correct pointer alignment, resize, maximize, restore and fullscreen transitions. See [window checks](../../guides/windowed.md) and [test limits](RESULTS.md).

If the window disappears, clips or stops updating, exit the game and launcher, remove the new flag and return to the saved runner. Restore any display settings changed during testing. Recheck after Wine, Proton, game or Mutter changes. Run `python3 -m unittest discover -s tests -v` from the repository root for source checks.
