# 007 · Spatial audio on headphones

**Experimental.** Frontier can show a checked but unavailable **Enable Spatial Audio** box and ask for a spatial audio endpoint. This runner lets Wine render moving sound sources and surround channels into stereo headphones using Steam Audio.

## Does this fit your setup?

- Start here only if ordinary game audio works and the endpoint warning persists. For a black screen with looping audio at world entry, see [003](../003-dx11-fallback/).
- This recipe targets a working [005](../005-dlss/) runner on x86-64 Linux, native Steam with Steam Runtime 4, Stillness Cycle 7 build `3797278` and a PulseAudio endpoint (including PipeWire's PulseAudio server). The graphics pins keep the existing DX12 workaround intact. HRTF itself has no DLSS requirement. Skip this build if you lack that baseline.
- **Wine changes for the whole shortcut.** This replaces the [002](../002-launcher-frame/) and [004](../004-gnome-game-frame/) Wine window patches. Check launcher controls, borders, input and resizing. Skip if those patches or other custom Wine changes are essential.
- [Test results](RESULTS.md) cover a private game session with a virtual display and a separate test of this builder's output. Direct Steam play with 007 still needs independent testing. Review the [environment](../../guides/environment.md) and keep a known-good runner.

### If you already use Proton-CachyOS

The [December 3 SLR release](https://github.com/CachyOS/proton-cachyos/releases/tag/cachyos-11.0-20261203-slr) documents `PROTON_SPATIAL_SOUND=1`. If that runner already works for you, try adding this assignment before the existing `%command%` in the game's launch options. Preserve other required options. Remove the assignment to undo. This upstream option has no Frontier play result here. It has no effect on the original 005 wrapper. Avoid changing graphics runners under an existing [001](../001-dx12-world-entry/) shader override.

## Build a separate runner

Use Python 3.11+, GNU tar with xz, and room for the archive, a temporary extraction and a full runner copy. Download the **x86_64 SLR** asset `proton-cachyos-11.0-20261203-slr-x86_64.tar.xz` from the release above. Leave it compressed. Review [build.py](build.py) and third-party terms. Keep the output local.

Quit the game, launcher and Steam. Save the current runner choice and launch options. Back up the stopped [prefix](../../guides/prefix.md) before testing because Proton may update it. Use a trusted, idle 005 tree. Choose an unused output in Steam's existing compatibilitytools.d directory. Substitute absolute paths and run from the repository root.

```bash
python3 fixes/007-spatial-audio/build.py \
  --base "/path/to/Steam/compatibilitytools.d/frontier-005-27263902" \
  --game "/path/to/EVE Frontier/stillness" \
  --archive "/path/to/proton-cachyos-11.0-20261203-slr-x86_64.tar.xz" \
  --out "/path/to/Steam/compatibilitytools.d/frontier-007-spatial"
```

The builder checks start.ini, SHA-256 pins for the 005 wrapper, version, runtime manifest, x64 graphics libraries, NGX modules and the complete SLR archive. It trusts the remaining base files. It creates a temporary sibling directory for verification and extraction and writes a separate runner. It replaces Wine's bin, 32/64-bit Windows and Unix modules, share/wine and default prefix, adds x64 libphonon and LICENSE.cachyos, and writes a new compatibilitytool.vdf and user_settings.py. The latter sets `WINE_SPATIAL_SOUND=1` and `WINE_AUDIO_DRIVER=pulse` unless already set externally. Previous user settings, dist.lock and Python caches are skipped. Check for conflicting launch settings. No automatic downloads or edits to the base or game.

## Verification and rollback

1. Restart Steam. For the existing shortcut only, select **Frontier 007 Spatial Audio** in Properties → Compatibility. Keep the same renderer and any required 001 settings. Stop for a fresh installer, unexpected patch or graphics fault.
2. At character selection open Esc → Audio. Check that the endpoint warning has gone and the box responds. Try off and on with headphones in a familiar scene. Disable extra headphone virtualization during comparison. Check direction, clarity and dropouts. A checked box alone cannot prove HRTF.
3. To roll back, restore your audio preference, quit the game and launcher, reselect your saved runner and restore the saved launch options. If startup fails, switch back first. With Steam stopped, remove only the new runner. Retain your prefix backup and preserve any newer data before restoring it.

Recheck after changes to the game, launcher, runner, runtime, audio backend or graphics stack. Skip incompatible versions. Run `python3 -m unittest discover -s tests -v` for offline checks.
