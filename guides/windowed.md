# Test the game in Windowed mode

**Experimental.** Start with [a working game](install.md). The Windows launcher draws its own controls. The game window is a separate client named **EVE Frontier**. [Fix 002](../fixes/002-launcher-frame/) targets the launcher. For classic Windows decorations on GNOME, [004](../fixes/004-gnome-game-frame/) is an opt-in developer experiment. Check your preferred window size separately in the game settings.

## Check the desktop behavior

1. Record your desktop, display scale, resolution, renderer, runner and previous display mode. Select **Windowed** in the game's graphics settings. Choose a size smaller than the desktop so the frame fits.
2. Look for one title bar with working controls. Drag the window and resize it from a corner. Check that the image fills the client, the interface recenters and pointer clicks still line up.
3. Snap left and right using your desktop's tiling controls. Maximize, then restore. Compare the position and size to the original. On the tested Ubuntu desktop these actions were bound to Super+Left, Super+Right and Alt+F10.
4. Switch away and back with Alt+Tab. Check focus, keyboard input and audio. Quit normally and check whether the game remembers its size after relaunch.

If the window extends offscreen, try your desktop's window menu and Move or Resize commands. Restore the previous display mode and resolution from the game settings. If a step fails, record which window and action failed before changing another setting.

## What we observed on 2026-12-11

The [002 runner follow-up](../fixes/002-launcher-frame/RESULTS.md) used DX11, Stillness 3797278, a private 5120×2160 Xvfb display and synthetic XTEST input to reach character selection.

| Test | Result |
| --- | --- |
| Standalone GNOME Mutter frame helper | Rendered a dark centered title and three buttons. The full GNOME compositor was absent. |
| Direct resize without a window manager | The outer window grew while the scene stayed in the upper left. |
| Openbox managing the game | The scene stayed centered at 1600×1000 and 1920×1000. |
| Openbox maximize and restore | The window extended offscreen and lost its maximize flags. Explicitly returning it to 1024×753 restored centered content. |

These were separate tests. The standalone frame preview bypassed Wine’s Mutter-specific decoration check. A manual launch with 002 showed a classic Windows frame. The player reported the expected appearance after enabling 004 on the same host. On December 12 the same player [confirmed resizing, minimizing, restoring and sustained play](../fixes/004-gnome-game-frame/RESULTS.md) on GNOME. GNOME snapping and exact geometry after relaunch remain unverified. If you reproduce a problem, [report the steps](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) and whether the stock runner behaves the same. No global compositor changes are needed for these checks.

## Optional on-demand MangoHud

With MangoHud installed, save your working Steam launch options first. Put the following in a new per-game configuration file outside the game and prefix. Keep any existing global configuration unchanged.

```ini
# Exclude the launcher. The game runs as exefile.exe.
blacklist=EVE Frontier.exe
no_display
position=middle-right
font_size=24
gpu_stats=0
cpu_stats=0
throttling_status=0
fps
frametime
frame_timing
toggle_hud=Shift_R+F10
toggle_preset=Shift_R+F8
permit_upload=0
```

Add `MANGOHUD=1 MANGOHUD_CONFIGFILE="/absolute/path/to/frontier.conf"` before the existing `%command%` on the Frontier shortcut, substituting the actual file path. Keep the other assignments and use only one `%command%`. Right Shift + F10 shows or hides the overlay. Right Shift + F11 moves it. Presets use Right Shift + F8 to avoid a conflict. This profile adds no frame limiter.

On 2026-12-12 the hidden start and two visibility toggles passed in an isolated Vulkan sample with synthetic input. Check your game separately. Restore the saved launch options to disable the overlay completely.
