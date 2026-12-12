# 003 · DX11 fallback

**Experimental, one host.** Try this first if the launcher and character selection work but entering the world gives a black screen or looping audio. No compilation, shader files or custom runner are required.

## Does this fit your setup?

**Applies when** — You want a first world-entry baseline or recovery from a DX12 hang and can use DX11. This changes one Steam shortcut and has no GPU model or desktop check.

**Compatibility checks** — The player-confirmed run used stock Proton Experimental 27263902, Stillness 3797278 and an RTX 5090. Other GPUs and Proton builds remain unverified. Confirm the game still honors the renderer request after updates.

**Other setups** — If world entry already works, keep the current renderer. For a repeated installer, check the [prefix](../../guides/prefix.md). If you need DX12 and it hangs at world entry, review [001](../001-dx12-world-entry/).

[Check your environment](../../guides/environment.md) · [Test record](RESULTS.md)

## Apply

1. Finish [installing the launcher](../../guides/install.md). Quit both the game and launcher. Start with stock Proton Experimental for the tested baseline.
2. Open **Steam → Library → EVE Frontier → Properties**. Copy the current **Launch Options** somewhere private, including whether the field was empty.
3. Replace the entire field with this one line. Keep the percent signs. Remove all DX12 override, descriptor and cache settings from this field.

```text
TRINITYPLATFORM=dx11 %command%
```

The setting requests the DX11 renderer for this shortcut. Steam stores the launch option. There is no script to run and no global environment change.

## Verify

Start the shortcut, use the launcher's Play button and enter the world. Confirm that the scene changes, a menu opens and closes, and the game exits normally. Character selection alone is a partial result. Record the renderer if you can verify it, the client build and time in world. Report the renderer as unknown if you only know the requested setting.

If the display hangs or the driver reports a new fault, stop testing. Do not reproduce a crash for a report. A launcher download, sign-in or window-frame problem needs separate diagnosis.

## Rollback

Quit the game and launcher and restore the saved field, clearing it if originally empty. If the prior setting caused a hang, leave DX11 selected until you have a tested alternative. Recheck after a game, Proton or driver update. Rebuild and verify [001](../001-dx12-world-entry/) before switching to a version-specific DX12 override.

[Tests and limits](RESULTS.md) · [All fixes](../../README.md)
