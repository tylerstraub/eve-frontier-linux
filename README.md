# EVE Frontier on Linux

This independent guide covers the Windows client through Steam and Proton. Start with [installation](guides/install.md) or find your symptom below. **Keep a working setup unchanged.**

**[v0.3.0](CHANGELOG.md)** is an experimental Cycle 7 snapshot. Check your build before applying a fix. Cycle 8 needs fresh testing.

## Compatibility fixes

All seven fixes are experimental. The numbers are stable references. Choose only the rows that apply. The [test environment](guides/environment.md) was one Ubuntu 26.04.1 x86-64 machine with native Steam, Stillness Cycle 7 build `3797278`, Proton Experimental `27263902` or a derivative, RTX 5090 and NVIDIA `620.73.04`. Some tests used virtual displays. Each row links to the evidence for that particular fix.

| What happens | Check before making changes | Where to start |
| --- | --- | --- |
| Steam opens the installer again | Check the shortcut target and which Proton prefix contains the installed launcher. | [Recover the existing installation](guides/prefix.md) |
| Black screen or looping audio **after character selection** | Try the DX11 shortcut setting for recovery. No custom runner required. | [003 · DX11](fixes/003-dx11-fallback/) · [Stock Proton world entry](fixes/003-dx11-fallback/RESULTS.md) |
| Same hang, but you need **DX12** | Only consider the shader workaround on the documented GPU and driver with matching client and translation hashes. | [001 · DX12](fixes/001-dx12-world-entry/) · [Two short world entries](fixes/001-dx12-world-entry/RESULTS.md) |
| **Launcher** input feels sluggish | Try the launcher's own settings first. No Wine build required. | [Launcher responsiveness](fixes/002-launcher-frame/README.md#sluggish-launcher-input) |
| White strips or clipped controls in the **launcher** | Wine X11 window geometry. Requires a separate Wine build. | [002 · Launcher frame](fixes/002-launcher-frame/) · [Openbox and bspwm tests](fixes/002-launcher-frame/RESULTS.md) |
| Classic Windows title bar on the **game** | Windowed game on GNOME with Mutter detected by Wine X11. | [004 · Game frame](fixes/004-gnome-game-frame/) · [GNOME appearance check](fixes/004-gnome-game-frame/RESULTS.md) |
| DLSS missing from Upscaling | Working DX12, a DLSS-capable NVIDIA GPU and the pinned Proton and library files. | [005 · DLSS](fixes/005-dlss/) · [One RTX system](fixes/005-dlss/RESULTS.md) |
| Auto-detect only, or a listed pad gives no response | Steam Input must expose virtual pad `28de:11ff` to Proton. Check Enable Gamepad first. | [006 · Steam Input](fixes/006-steam-input/) · [Physical flight test](fixes/006-steam-input/RESULTS.md) |
| **Enable Spatial Audio** is unavailable | Working stereo headphones and 005. Replacing Wine removes the 002 and 004 window patches. | [007 · Spatial audio](fixes/007-spatial-audio/) · [HRTF and playback tests](fixes/007-spatial-audio/RESULTS.md) |

**Different GPU, desktop, runner or game build?** [Check which differences matter](guides/environment.md) before copying commands. A matching symptom alone does not establish the same cause.

## Recover from a world-entry hang

Quit the client and launcher. Save the existing Steam shortcut launch options, then replace the entire field with the [003 DX11 fallback](fixes/003-dx11-fallback/).

```text
TRINITYPLATFORM=dx11 %command%
```

Keep the DX12 override settings out of this line. If the display hangs or the driver faults again, stop testing. You do not need to reproduce a crash to report it.

## Setup guides

1. [Install with native Steam and Proton](guides/install.md). Start with the Windows installer, then point the same shortcut at the installed launcher.
2. [Keep your prefix across updates](guides/prefix.md). Check where Steam stores the installation and recover if you see a fresh setup prompt.
3. [Add a GNOME application entry](guides/desktop.md). Optionally use your installed icon and shortcut for application search and dock grouping.

## Community tools

- [Ghost Protocol on Linux](guides/ghost-protocol.md) adds an experimental native Steam launcher for the Cycle 8 companion and local MCP clients. Start with the no-launch check.

- [EF Helper and EF-Map](guides/ef-helper.md) covers the Store package, a same-prefix Proton launcher and recovery. One player verified the overlay, live location, routes and telemetry. The direct Steam procedure is experimental.

## Optional desktop and controller settings

- [GNOME app identity](guides/desktop.md) covers the icon, Alt+Tab titles and grouping. Search and icon lookup passed locally. Live dock grouping still needs verification.
- [Windowed gameplay](guides/windowed.md) covers native decorations, resizing, tiling, optional on-demand MangoHud and an Openbox maximize issue. Test the game separately from the launcher.
- [Steam Controller layout](guides/controller.md) covers touchpad mouse, circular scrolling and optional grip bindings.

## Help test

[Report a result](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) with the fix ID or guide, commit, client build, GPU, driver, runner and last stage reached. A failed compatibility check is useful evidence. Keep credentials, account details, local paths, raw logs, screenshots and game assets private.

[Contributing](CONTRIBUTING.md) · [Changes and release history](CHANGELOG.md)

## License

The [MIT License](LICENSE) covers this project's original code and documentation. Third-party material retains its own terms, including Wine source used by the patch tools. Check upstream licenses before distributing a modified runner.
