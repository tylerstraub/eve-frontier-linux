# 001 · DX12 hangs on world entry

**Experimental, one machine.** The launcher and character screen work, then the screen goes black and audio may loop. The kernel reported an NVIDIA graphics memory fault. If you have another symptom, [report it separately](../../CONTRIBUTING.md).

## Does this fit your setup?

**Applies when** — You need DX12 after a world-entry hang and match the hardware, driver and software in the table below. The shader requires 40,400 bytes of workgroup memory. That capacity alone is insufficient.

**Compatibility checks** — The builder verifies the game and shader inputs, graphics DLLs, translation and result. You must verify the active GPU and driver.

**Other setups** — On a different GPU, driver, client build or failed hash check, use [003](../003-dx11-fallback/) for recovery. Leave working DX12 alone.

[Check your environment](../../guides/environment.md) · [Test record](RESULTS.md)

## Check compatibility first

| Component | Tested value |
| --- | --- |
| Client | Stillness Cycle 7, build `3797278` |
| Linux | Ubuntu 26.04.1, x86-64, native Steam non-Steam shortcut |
| Graphics | RTX 5090, NVIDIA `620.73.04`, 49,152 bytes max compute shared memory |
| Proton Experimental | Steam build `27263902`, VKD3D-Proton `91320c71a02fcd8` |
| Tools | Python 3.10+, MinGW-w64 C++ for x86-64, SPIRV-Tools v2026.1 |

A different Vulkan feature set or translation can be incompatible. Do not bypass failed hashes.

A GPU hang may interrupt your desktop. Save work first. This is an unofficial graphics experiment. Check the game's rules before using third-party overrides. No long play session, physical ultrawide display or other hardware has been validated here.

## Build locally

1. Finish downloading the game and exit the client and launcher. Save the shortcut's current launch options. Use your normal user account and a trusted installation of Proton Experimental. Run from a Linux terminal with X11 or Xwayland and working Vulkan.
2. Check that `python3`, `x86_64-w64-mingw32-g++`, `spirv-dis`, `spirv-as` and `spirv-val` are available. On Ubuntu the compiler and SPIR-V packages are `g++-mingw-w64-x86-64` and `spirv-tools`. Check `spirv-as --version` before proceeding.
3. From the repository root, edit the first two paths below. The game directory contains both `stillness/start.ini` and `ResFiles/`. For a Steam shortcut look under your Steam library's `steamapps/compatdata/<shortcut-id>/pfx/drive_c/CCP/`. The Proton directory contains `files/bin/wine`. The output must be a **new** directory outside this checkout with an existing parent and no spaces or shell characters.

```bash
game="/path/to/drive_c/CCP/EVE Frontier"
proton="/path/to/steamapps/common/Proton - Experimental"
python3 fixes/001-dx12-world-entry/build.py \
  --game "$game" --proton "$proton" --out "$HOME/frontier-001-3797278"
```

The builder compiles [a small helper](translate.cpp), copies the checked graphics libraries to a temporary directory, and runs the helper with Proton's Wine in a fresh temporary prefix. It creates a compute pipeline to obtain VKD3D's translation. It never dispatches the shader or starts the game. It needs no login, API key or game prefix changes. It validates the new SPIR-V with `spirv-val`. The output should contain only `5d529c6772b51d66.spv` with SHA-256 `26d5811ee70c05de6f64d467e4f87d563402e69fb615261020fa0736bcd8567a`.

If the build stops, leave your shortcut alone. A missing resource can mean an incomplete install or a different client. A DLL mismatch can mean Steam updated Proton. A Vulkan initialization error can indicate a missing display or driver. Use the [report form](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) with just the stage and sanitized error.

## Apply and test

Copy the complete **last line printed on success** into Steam → EVE Frontier → Properties → Launch Options. Replace all previous options. The builder does not edit Steam. Keep these three settings together.

| Setting | Why |
| --- | --- |
| `VKD3D_CONFIG=no_descriptor_heap` | Select the descriptor buffer layout used to build this module. |
| `VKD3D_SHADER_CACHE_PATH=0` | Avoid reuse of cached translations that could bypass the override. This may increase compile time or stutter. |
| `VKD3D_SHADER_OVERRIDE=Z:/…` | Point Wine at the one local module. The builder prints your full path. |

Do not mix this module with the default descriptor heap, a DX11 override, or another shader pack. Use the options only on this shortcut.

1. Note the time, launch, select your character and wait for a rendered world.
2. After at least 60 seconds, check for changing frames and open the graphics menu. Record the selected shadow quality. A single still frame is insufficient.
3. Quit normally. Check for fresh GPU errors locally, for example with `journalctl -k --since "5 minutes ago" -g 'NVRM: Xid'`. An inaccessible log means unknown. Report any new Xid number and time relative to selection.
4. Report whether you verified DX12. On Linux, `grep -i _trinity_dx12 /proc/GAME_PID/maps` can confirm the loaded renderer for your own game process. Keep the actual output private.

## Rollback and updates

Exit the game and launcher. Replace the **entire** launch line with the saved value or `TRINITYPLATFORM=dx11 %command%`. Relaunch and verify world entry. The generated directory can remain unused or be removed after checking its contents.

Return to DX11 before client or runner updates. Recheck after the launcher patches the game. This is a one-time generator, with no automatic check at game launch. Even if the game shader name stays the same, a new translator can change descriptor layouts. Wait for a new tested profile if the pins no longer match.

[Evidence, controls and limitations](RESULTS.md) · [Builder source](build.py)
