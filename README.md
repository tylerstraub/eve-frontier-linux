# EVE Frontier on Linux

Run the Windows launcher through Steam and Proton on Ubuntu. This independent community guide covers installation, getting into the world and playing in a window. Evidence comes from one Cycle 7 setup. Other builds need retesting.

**Black screen or looping audio after character selection?** Quit the game and launcher. Save the current Steam shortcut launch options, then replace the entire field with the [003 DX11 fallback](fixes/003-dx11-fallback/).

```text
TRINITYPLATFORM=dx11 %command%
```

This reached the world on stock Proton Experimental. Keep the DX12 settings out of this line. If you are already playing successfully, leave your renderer alone.

## Setup guides

1. [Install with native Steam and Proton](guides/install.md). Start with the Windows installer, then point the same shortcut at the installed launcher.
2. [Keep your prefix across updates](guides/prefix.md). Check where Steam stores the installation and recover if you see a fresh setup prompt.
3. [Add a GNOME application entry](guides/desktop.md). Optionally use your installed icon and shortcut for application search and dock grouping.

## Compatibility fixes

Choose by symptom. The numbers are stable references. **Apply one renderer choice at a time.**

| ID | When to use it | Evidence and limits |
| --- | --- | --- |
| [003 · DX11 fallback](fixes/003-dx11-fallback/) | First choice for a new install or a hang after character selection | [Interactive world entry](fixes/003-dx11-fallback/RESULTS.md) on stock Proton Experimental. One shortcut setting. |
| [001 · DX12 world entry](fixes/001-dx12-world-entry/) | You specifically need DX12 and match every compatibility check | [Two short stock Proton runs](fixes/001-dx12-world-entry/RESULTS.md) on Stillness 3797278, RTX 5090, NVIDIA 620.73.04. Requires a locally generated shader and matching launch options. |
| [002 · Managed launcher frame](fixes/002-launcher-frame/) | The launcher has white edges or clipped controls under Wine X11 | [Private display tests](fixes/002-launcher-frame/RESULTS.md) with launcher 1.13.1-c128-c9b722c. Requires a separate developer build. |
| [004 · GNOME game frame](fixes/004-gnome-game-frame/) | Classic Windows title bar on the game under GNOME Xwayland | [Manual GNOME launch](fixes/004-gnome-game-frame/RESULTS.md) showed the expected game frame on one host. |
| [005 · NVIDIA DLSS](fixes/005-dlss/) | Missing DLSS in the DX12 Upscaling menu | [Manual DLSS and Frame Generation pass](fixes/005-dlss/RESULTS.md) with a separate runner. |
| [006 · Steam Input](fixes/006-steam-input/) | Empty controller list or no flight response under Proton | [Physical flight on one setup](fixes/006-steam-input/RESULTS.md) with a locally built GameInput v3 adapter and Steam virtual Xbox pad. |

All six are experimental. The 002 runner reached DX11 character selection and DX12 world entry with 001 configured. The manual run did not trace shader loading. The renderer fixes address a failure **after** character selection. For an installer loop, start with the prefix guide.

## Experimental desktop improvements

- [GNOME app identity](guides/desktop.md) covers the icon, Alt+Tab titles and grouping. Search and icon lookup passed locally. Live dock grouping still needs verification.
- [Windowed gameplay](guides/windowed.md) covers native decorations, resizing, tiling, optional on-demand MangoHud and an open maximize issue. Test the game separately from the launcher.
- [Steam Controller layout](guides/controller.md) covers touchpad mouse, circular scrolling and optional grip bindings.

## Help test

[Report a result](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) with the fix ID or guide, commit, client build, GPU, driver, runner and last stage reached. A failed compatibility check is useful evidence. Keep credentials, account details, local paths, raw logs, screenshots and game assets private.

[Contributing](CONTRIBUTING.md) · [Changes and release history](CHANGELOG.md)
