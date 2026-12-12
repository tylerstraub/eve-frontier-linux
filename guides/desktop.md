# Give EVE Frontier a GNOME application entry

**Experimental.** Use this when a working Steam shortcut appears under a generic Proton icon. The goal is one application group with separate launcher and game titles. This example assumes native Steam, GNOME with Xwayland and the default user data directory. It does not rename processes or modify Wine.

## Identify your shortcut

1. Verify [launch through Steam](install.md) first. In the Steam library, right-click the game and choose **Manage → Add desktop shortcut** if available. Obtain the exact `steam://rungameid/…` URI from a Steam-created desktop shortcut for this game. Inspect its `Exec=` line in a text editor. Keep the numeric part as `GAME_ID`. If you already have a working desktop entry, save a copy before editing it and avoid duplicate entries.
2. Run `xprop WM_CLASS _NET_WM_NAME` in a terminal and click the launcher. Repeat for the game. On the tested runner both class strings matched `steam_app_NUMBER` for both windows. Their titles were **EVE Frontier Launcher** and **EVE Frontier**.
3. Use the observed class as `WINDOW_CLASS`. The number in that class can differ from the launch URI. Stop if the windows have different classes, share a generic class with other games, or you cannot verify the URI. This example assumes a single game-specific class.

## Prepare the icon

Find `app.ico` beside the [installed launcher](prefix.md). With Python 3 and Pillow (Ubuntu package `python3-pil`), run this from that directory. It creates a local PNG and refuses to overwrite an existing file. Keep the publisher artwork on your own computer.

```sh
python3 - <<'PY'
from pathlib import Path
from PIL import Image

path = Path.home() / ".local/share/icons/hicolor/256x256/apps/eve-frontier-local.png"
with Image.open("app.ico") as source:
    image = source.ico.getimage((256, 256))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        image.save(output, format="PNG")
PY
```

## Create the entry

In `~/.local/share/applications/`, create a new file named `WINDOW_CLASS.desktop`. Replace `WINDOW_CLASS` in the filename and the template with your exact class. Replace both `GAME_ID` values with the digits from Steam. Check for an existing file before saving.

```ini
[Desktop Entry]
Type=Application
Name=EVE Frontier
Exec=steam steam://rungameid/GAME_ID
Icon=eve-frontier-local
Terminal=false
Categories=Game;
StartupWMClass=WINDOW_CLASS
Actions=Launch;

[Desktop Action Launch]
Name=Launch EVE Frontier via Steam
Exec=steam steam://rungameid/GAME_ID
```

[StartupWMClass](https://specifications.freedesktop.org/desktop-entry-spec/latest/recognized-keys.html) tells the desktop which window class to associate with this entry. Run `desktop-file-validate` on the saved file (Ubuntu package `desktop-file-utils`). Search for **EVE Frontier**, launch it and check that Steam opens the same installation. Verify both Alt+Tab titles, one dock group and the right-click launch action before pinning.

## Evidence and rollback

On 2026-12-11 the window class and titles matched on a private Xvfb display with runner 002 and DX11. The local equivalent passed GNOME application search, GTK icon lookup and both launch routes with a stand-in for Steam. Actual Steam dispatch from the entry and GNOME grouping remain unverified.

Unpin the entry and remove only the desktop file and PNG you created, or restore your saved entry if you edited one. Recheck both identifiers after recreating the shortcut or changing runners.
