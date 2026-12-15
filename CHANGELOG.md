# Changes

## Unreleased

- Add an experimental [Ghost Protocol launcher and guide](guides/ghost-protocol.md) for Stillness 3847335. The unpaired companion ran under Proton in isolation. Live native Steam acceptance remains open.

## v0.3.0 · 2026-12-15

Experimental source snapshot for Stillness Cycle 7 build `3797278`. The fixes have different prerequisites. Cycle 8 compatibility is unverified.

- Add experimental [007 spatial audio](fixes/007-spatial-audio/) for 005 users with a disabled headphone spatial audio setting. The new runner replaces Wine including the 002 and 004 window patches. Reselect the saved runner to roll back.

- Add an experimental [EF Helper guide](guides/ef-helper.md) and an opt-in native Steam launcher with local package and process checks. No Windows binaries included. To roll back, exit the tray, close the game and launch without the helper.

- Add a [launcher responsiveness check](fixes/002-launcher-frame/README.md#sluggish-launcher-input) alongside 002 based on one player report.
- Adopt the [MIT License](LICENSE) for original code and documentation.
- Record a Cycle 7 player report on window controls and sustained play. Distinguish GNOME results from the Openbox maximize issue.

## v0.2.0 · 2026-12-12

- Add a [setup checklist](guides/environment.md) and scope notes for 001–006. The catalog now distinguishes requirements from observations on the tested host. No runtime or builder changes.
- Document an optional [hidden-by-default MangoHud profile](guides/windowed.md#optional-on-demand-mangohud) for the Frontier shortcut.
- Add [006](fixes/006-steam-input/), an experimental GameInput v3 adapter for one Steam virtual pad, and an optional [Steam Controller layout](guides/controller.md). One player verified flight. Build locally with the pinned SDK header.
- Add [005](fixes/005-dlss/), an opt-in Proton runner builder for missing DLSS options. A player reported both features working on one system. Supply the NVIDIA release files locally. No libraries are included.
- Add [004](fixes/004-gnome-game-frame/), an experimental opt-in Wine change for GNOME game decorations. The isolated probe passed and a player verified the expected frame on GNOME.
- Organize the guide around [Steam setup](guides/install.md), [prefix continuity](guides/prefix.md), [GNOME integration](guides/desktop.md) and [windowed play](guides/windowed.md).
- Assign [003](fixes/003-dx11-fallback/) to the existing DX11 launch option. Its behavior and rollback are unchanged. IDs 001 and 002 stay the same.
- Accept guide reports and check local links, launch options and the desktop template in source tests.
- Record DX11 character selection and a game-window restore issue under Openbox in [002 results](fixes/002-launcher-frame/RESULTS.md).
- Add [002](fixes/002-launcher-frame/), an opt-in Wine source change for the managed X11 launcher frame. No packaged runner or change to 001.

## v0.1.0 · 2026-12-11

- Introduce [001](fixes/001-dx12-world-entry/), an experimental local builder for DX12 world entry on Stillness 3797278 with Proton Experimental 27263902 and RTX 5090.
- Include a DX11 fallback, evidence from one host, compatibility checks and community test templates.
- This snapshot ships source only. Revert the entire shortcut launch line before changing client or runner.
