# 006 · Steam Input for EVE Frontier

**Experimental, one Cycle 7 system.** Connect the controller before launch. Enable Steam Input, choose a gamepad layout and check **Esc → Gamepad → Enable Gamepad** before trying this adapter.

## Does this fit your setup?

**Applies when** — The x64 Frontier client cannot use the controller even with Steam Input and Enable Gamepad on. The adapter only selects the first virtual Xbox pad identified as `28de:11ff` through XInput.

**Compatibility checks** — The builder verifies the SDK header. The install procedure checks Stillness 3797278. The physical flight test used runner 005 with DX12. The adapter itself uses neither DLSS nor GNOME. Stock Proton flight remains unverified.

**Other setups** — If Steam cannot see the controller, resolve that first. A different virtual ID will not match. If flight works and only the rear grips or touchpads need assignments, use the [layout guide](../../guides/controller.md).

[Check your environment](../../guides/environment.md) · [Test record](RESULTS.md)

## Runtime limits

The unofficial adapter uses the filename the GameInput v3 loader checks in the Windows system directory. It can affect any program in that prefix. Use a dedicated Frontier prefix. No SDK, compiled DLL, game data or controller profile is distributed here.

- Proton must expose XInput 1.4 extended capabilities at ordinal 108. The physical receiver alone is insufficient. Other controllers and newer builds need testing.
- The implementation covers the observed game path with startup enumeration and one reading subscriber. It assumes serialized registration and teardown. It does not implement general GameInput behavior, vibration or hotplug. Connect before Play and restart the game after a disconnect.
- Check the [test record](RESULTS.md) before using this experimental build. Stop on a crash, unexpected input or an unfamiliar prefix. Retest after client, Proton, Steam Input or SDK changes.

## Build locally

Use Python 3, the x64 MinGW-w64 C++ compiler and unzip. Obtain [Microsoft.GameInput 3.3.195](https://www.nuget.org/packages/Microsoft.GameInput/3.3.195) from NuGet under its terms. Only the v3 header is needed. Save the package as `Microsoft.GameInput.3.3.195.nupkg` in your downloads directory. From the repository root in Bash, keep this shell open through rollback or record the printed work directory.

```bash
set -eu
work=$(mktemp -d "$HOME/frontier-input.XXXXXXXX")
printf 'Build directory %s\n' "$work"
unzip -p "$HOME/Downloads/Microsoft.GameInput.3.3.195.nupkg" native/include/GameInput.h > "$work/GameInput.h"
python3 fixes/006-steam-input/build.py --header "$work/GameInput.h" --out "$work/out"
```

The builder checks the exact header SHA-256, generates default methods in temporary storage and cross-compiles the adapter. It creates a fresh output directory with only `GameInputRedist.dll`. Keep it for rollback. A hash mismatch requires review. Do not bypass it.

## Install for one shortcut

Close Frontier and the launcher. Identify the [existing prefix](../../guides/prefix.md). Replace the example path below with the absolute path to its **pfx** directory. Stop if the build differs or any spelling of GameInputRedist.dll already exists. Leave Proton's original gameinput.dll in place.

```bash
set -eu
pfx='/replace/with/your/Frontier/pfx'
sys="$pfx/drive_c/windows/system32"
ini="$pfx/drive_c/CCP/EVE Frontier/stillness/start.ini"
test -d "$sys"
test "$(realpath "$sys")" = "$sys"
grep -Eq '^build[[:space:]]*=[[:space:]]*3797278[[:space:]]*$' "$ini"
existing=$(find "$sys" -maxdepth 1 -iname gameinputredist.dll -print)
test -z "$existing"
dll="$sys/GameInputRedist.dll"
(umask 077; set -C; cat "$work/out/GameInputRedist.dll" > "$dll")
cmp "$work/out/GameInputRedist.dll" "$dll"
```

No launch options or registry edits are required. Start through Steam, focus the game and look for **Connected: Steam Input Xbox 360** or select that entry. In a safe location, test Manual Flight pitch and yaw with the left stick, release to neutral, then check buttons. A populated dropdown alone is insufficient. [Optional touchpad and grip layout](../../guides/controller.md).

## Rollback

With game and launcher closed, reuse the same verified paths. If the file changed, stop and inspect it. Remove only your matching adapter and relaunch. Leave all other libraries and the Steam layout alone.

```bash
set -eu
test "$dll" = "$pfx/drive_c/windows/system32/GameInputRedist.dll"
test "$(realpath "$dll")" = "$dll"
test -f "$dll"
cmp "$work/out/GameInputRedist.dll" "$dll"
rm -- "$dll"
```
