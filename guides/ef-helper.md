# EF Helper on Linux with Proton

**Experimental · December 13, 2026.** One player verified the in-game overlay, [EF-Map](https://ef-map.com/) connection, live location, routes and telemetry in a private Proton session. The native Steam procedure below needs independent gameplay testing. It uses the same principle. Start EF Helper **inside the running game's Proton prefix** so both applications see the same Windows environment and game logs.

## Does this fit your setup?

Start with a working **Windowed DX12** game on native Steam, a desktop that can show Wine's tray menu, Python 3.10 or newer, and a browser on the gaming PC. The [launcher](ef_helper.py) targets the default Stillness layout, Cycle 7 build `3797278`, Steam Linux Runtime 4 and the x64 Wine preloader layout of Proton Experimental `27263902`. Skip this method on DX11, Flatpak Steam, a different client build or an isolated streaming host with its own launcher. Keep existing game launch options intact.

The [tested setup](environment.md) used the [005 runner](../fixes/005-dlss/) and [001 shader workaround](../fixes/001-dx12-world-entry/). Their necessity for Helper has not been established. Don't install unrelated fixes for this guide.

## Get the Windows package

Use the original **EF Helper 1.2.4.0** MSIX from [Ef-Map on Microsoft Store](https://apps.microsoft.com/detail/9np71mbtf6gf). Product ID `9NP71MBTF6GF`. The Store's web installer and the MSIX are different files. This repository distributes neither.

If the Store page offers no Linux download, one option is the third-party [ms-store-download utility](https://github.com/Dj0ulo/ms-store-download). Review its source and transport limitations before use. Its update requests can skip certificate verification and downloads can use HTTP. Use a fresh directory and check the package independently **before extraction**. No Microsoft cookies, game tokens or administrator privileges are needed for this workflow. From the utility's own checkout, the optional commands are

```sh
python3 ms_store_download.py 9NP71MBTF6GF --catalog
python3 ms_store_download.py 9NP71MBTF6GF --download "$HOME/Downloads/ef-helper-msix"
```

The tested neutral package contains x64 executables. Its [Microsoft catalog](https://displaycatalog.mp.microsoft.com/v7.0/products/9NP71MBTF6GF?market=US&languages=en-us) SHA-256 was `1289839b5984a16615a5b4fb3193f0efebbef3441e149111aea583ef48f817d4`. A later release requires review. Do not edit the digest to accept a different package.

## Check first, then start

1. From this repository's root, set the actual path to the downloaded file. This first command only verifies its size and digest.

   ```sh
   msix="$HOME/Downloads/ef-helper-msix/REPLACE_WITH_FILENAME.msix"
   python3 guides/ef_helper.py --msix "$msix"
   ```

2. Start Frontier as usual and enter the game. Open a terminal on the same desktop. Find the [existing shortcut prefix](prefix.md) and its selected compatibility tool. Set `compat` to the directory **containing** `pfx`. Set `runner` to the directory **containing** the `proton` script. Replace both placeholders.

   ```sh
   steam="$HOME/.steam/steam"
   compat="$steam/steamapps/compatdata/YOUR_SHORTCUT_ID"
   runner="$steam/compatibilitytools.d/YOUR_SELECTED_RUNNER"
   python3 guides/ef_helper.py --msix "$msix" --steam "$steam" --compat "$compat" --proton "$runner"
   ```

   Expect one matching client and free ports. For a stock runner, look under `steamapps/common` instead. Stop on a mismatch. A second Steam shortcut can create an unrelated prefix.

3. If the check passes, add the explicit start flag. Keep this terminal open.

   ```sh
   python3 guides/ef_helper.py --msix "$msix" --steam "$steam" --compat "$compat" --proton "$runner" --start
   ```

4. Right-click the **EF Helper** Wine tray icon and choose **Start Overlay** once. Return to Frontier and check that Mining and Route open. Connect Helper from [ef-map.com](https://ef-map.com/) in a browser on the same computer. Test a known route and compare your current system with the map after a jump.

## Troubleshooting and rollback

| Symptom | Next check |
| --- | --- |
| No tray or no map connection | In another terminal run `curl --max-time 3 http://127.0.0.1:38765/health`. Expect `ok` true and version `1.2.4`. Health alone proves neither overlay rendering nor map sync. Check desktop tray support and browser local access. |
| Tray works, game turns black | In an isolated fullscreen test, opening the tray caused this even before the overlay loaded. Try Windowed mode before opening the tray. Stop if the problem persists. |
| Ports busy or overlay already mapped | Avoid starting another copy. Use the existing tray or exit Helper and restart the game normally. |
| Map is open on another PC | Its localhost belongs to that PC. Open the map on the gaming host. Keep ports 38765 and 38766 on loopback. |
| Panels visible but no updates | Check the map connection, game log output and correct prefix. Compare location and route data separately. |

**Rollback.** Select Exit in the tray, then close the game normally to unload the DLL. Start the game without the helper next time. The launcher extracts the verified package into a temporary directory under `~/.cache` and removes it on normal exit. The app may retain settings, history and cache in the prefix. Preserve the prefix. No startup task, URL handler or Steam shortcut change is required.

## What passed

- In a disposable prefix on a virtual display, the original package started both before and after the client. A late launch used Proton's `runinprefix`. Synthetic clicks on the tray and login-screen overlay opened the interactive panels. Exiting the tray closed both ports while the DLL remained mapped until game exit.
- The live player report used a separate private launcher with its own overlay control. It confirms the workflow on one machine. The public Python launcher has package verification and synthetic process tests. Its direct Steam end-to-end path, desktop tray availability and other distributions remain open.
- Recheck after Helper, game, Proton, runtime or graphics updates. [Report a result](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) with the guide name, versions, desktop, tray visibility and the last successful step. Keep screenshots, character details, locations, raw logs and full process command lines private. Client arguments can contain sign-in credentials.
