# Changes

## Unreleased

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
