# Install EVE Frontier through Steam

Tested on Ubuntu 26.04.1 x86-64 with native Steam, GNOME Wayland, Xwayland and NVIDIA graphics. These steps use a non-Steam shortcut. You need access to the game and a working Vulkan driver. The observed Cycle 7 client alone used about 18 GiB. Leave room for the installer, Proton, updates and temporary files.

[Compare your environment](environment.md) if you use another Steam package, desktop or GPU. The setup guide starts with stock Proton. Custom runners are optional and address specific symptoms.

## Prepare Steam

1. On a fresh Ubuntu system, finish driver setup and confirm Vulkan works. On the tested system the 64-bit and 32-bit graphics libraries matched. Avoid changing a working driver just to match one test.
2. Use your existing native Steam installation or install Ubuntu's [steam-installer package](https://packages.ubuntu.com/resolute/steam-installer) through App Center or with `sudo apt install steam-installer`. If APT cannot find it, check that Ubuntu’s Multiverse component is enabled. Start Steam as your normal user, finish updates and sign in. Other Steam packaging layouts are untested here.
3. Download the Windows installer from the [publisher](https://evefrontier.com/en/download). Keep it in a stable location until you have verified the installed launcher.

## Install once

1. In Steam choose **Games → Add a Non-Steam Game to My Library** and browse to the installer. Select all files if needed. [Valve's shortcut guide](https://help.steampowered.com/en/faqs/view/4B8B-9697-2338-40EC) covers adding a shortcut.
2. Name it **EVE Frontier**. Under **Properties → Compatibility**, force **Proton Experimental**. Leave **Launch Options** empty for setup. Record the shortcut's original **Target** and **Start In**.
3. Press **Play** and let the installer finish. If the launcher opens, exit it normally. Wait until Steam shows Play again.
4. [Locate the new prefix and retarget this same shortcut](prefix.md). Use the installed, unversioned `EVE Frontier.exe`. Check the path carefully before continuing.

## First flight

1. For the tested first-run baseline, close the launcher and set [003 · DX11 fallback](../fixes/003-dx11-fallback/) on the shortcut. If your current renderer already works, keep it.
2. Launch from Steam. Confirm you get the launcher instead of setup. Sign in through the launcher and let it finish downloading or patching. Record the launcher and client builds.
3. Press **Play** in the launcher. Check character selection, then enter the world. Look for moving frames, responsive menus, keyboard and mouse input and audio. Quit normally and relaunch to check continuity.
4. For desktop play, try [Windowed mode](windowed.md). If the launcher itself clips its controls, see [002](../fixes/002-launcher-frame/). Consider [001](../fixes/001-dx12-world-entry/) only after reading its version checks and rollback.

If setup fails, stop the installer and restore the shortcut fields you saved. Leave existing prefixes intact. No guide here requires removing an installation or sharing authentication data.
