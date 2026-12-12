# 005 · Missing NVIDIA DLSS options

**Experimental.** On the tested system, Display & Graphics → Upscaling offered only Off, FSR and XeSS. Keep your working DX12 settings, including [001](../001-dx12-world-entry/) if required.

## Does this fit your setup?

**Applies when** — World entry already works in DX12 on a DLSS-capable NVIDIA GPU and the DLSS option is missing. The tested configuration used an RTX 5090, driver 620.73.04 and Steam Runtime 4.

**Compatibility checks** — The builder checks Stillness 3797278, the Proton script and manifest, and both bundled and replacement DLL pairs. It cannot determine hardware support for Frame Generation. The desktop frame changes in the tested runner are optional.

**Other setups** — Skip this for AMD or Intel graphics, DX11, a world-entry hang or a failed file check. If DLSS already appears, keep your runner. Performance gains were never measured.

[Check your environment](../../guides/environment.md) · [Test record](RESULTS.md)

## Build a separate runner

Use a trusted, idle Proton Experimental 27263902 tree with Steam Runtime 4 on x86-64 Ubuntu. The tested tree included [002](../002-launcher-frame/) and [004](../004-gnome-game-frame/). The builder preserves any local runner customizations. It checks the Proton script, runtime manifest, Stillness build and both pairs of DLLs. It cannot validate the rest of your runner. Review the source and NVIDIA license terms before proceeding.

Put these two unmodified release files in a new directory outside the game and runner.

- [NVIDIA DLSS v310.9.16](https://github.com/NVIDIA/DLSS/blob/v310.9.16/lib/Windows_x86_64/rel/nvngx_dlss.dll) → Download raw file as `nvngx_dlss.dll`.
- [NVIDIA Streamline v2.14.16](https://github.com/NVIDIA-RTX/Streamline/releases/tag/v2.14.16) → `streamline-sdk-v2.14.16.zip` → `bin/x64/nvngx_dlssg.dll`. Use the release file outside the development folder.

Close the launcher, game and Steam. Save your current runner choice and graphics settings. From the repository root, substitute real paths and choose a fresh output under your Steam installation's compatibilitytools.d directory.

```bash
python3 fixes/005-dlss/build.py \
  --proton "/path/to/trusted/proton-tree" \
  --game "/path/to/EVE Frontier/stillness" \
  --modules "/path/to/nvidia-release-files" \
  --out "/path/to/Steam/compatibilitytools.d/frontier-005-27263902"
```

The output is a full runner copy with a new Steam manifest, one changed assignment in `proton` and a private `frontier-ngx/` directory containing the two files and an `ngx-builtins` link. The link targets the driver directory inside Steam Runtime 4 and can appear broken outside it. The runner sets NVIDIA_WINE_DLL_DIR after detecting the host driver. It leaves signature checks, game files and system libraries intact. Use this runner only for Frontier.

Start Steam. Under the shortcut's Properties → Compatibility, select **Frontier 005 DLSS (Proton 27263902)**. Keep launch options unchanged. At character selection press Esc, open Display & Graphics and try NVIDIA DLSS with Quality and Frame Generation Off first. Apply and reopen settings. Stop for flicker, hangs or GPU faults. A player reported success with both features on one system. Generated frames and performance remain unmeasured.

## Rollback

Turn Frame Generation and Upscaling Off, apply, quit the game and launcher and select your saved runner. Restore your previous graphics settings. If launch fails, switch runners first. With Steam closed you can remove just the newly created runner directory. Retest on any client, driver, SDK, Proton or runtime change. Keep a working setup if a hash check fails. Run `python3 -m unittest discover -s tests -v` for offline source checks.
