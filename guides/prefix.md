# Keep the same Proton prefix

A prefix is the Windows environment Proton created for the shortcut. It can contain the launcher, game files, settings and sign-in state. Record its location privately before changing a shortcut. A second shortcut can point at the same executable and still open a different environment.

## Find the installed launcher

Look under `steamapps/compatdata/` in the Steam library used during setup. For example, this read-only search uses a common native Steam location. Change the first line for another library.

```sh
library="$HOME/.steam/steam"
find "$library/steamapps/compatdata" -type f \
  -ipath '*/pfx/drive_c/users/steamuser/AppData/Local/eve-frontier/EVE Frontier.exe' -print
```

If there are several results, match the installation you just made using its location, installation time and launcher files. Stop if the match is ambiguous. Do not select a result solely because its directory number is highest.

## Change the existing shortcut

Wait for the installer and launcher to exit. Save **Target**, **Start In**, compatibility tool and launch options. In the same shortcut's properties, use the following values with your actual absolute paths. Preserve quotes around paths containing spaces.

| Field | Value |
| --- | --- |
| Target | Full path to the unversioned `EVE Frontier.exe` found above |
| Start In | Directory containing that file, ending in `eve-frontier` |
| Compatibility | Keep the selected Proton version during the change |

Keep the shortcut name. Avoid versioned `app-*` subdirectories and the game process `exefile.exe`. The launcher handles authentication and updates. Return to [first flight](install.md#first-flight) and check that the original prefix remains in use. After download, the default game directory on the test system was `pfx/drive_c/CCP/EVE Frontier`.

## Updates and recovery

- Before an update, record the working versions and shortcut fields. Save any custom launch line. Use [003](../fixes/003-dx11-fallback/) while checking a new build. Revalidate [001](../fixes/001-dx12-world-entry/) before reusing its shader and [002](../fixes/002-launcher-frame/) before reusing a custom runner.
- If setup repeats, check whether Target still points at the installer. If the launcher unexpectedly offers a full download, quit and check the prefix and client directory before proceeding. A sign-in prompt alone can also mean a session expired.
- To undo the edit, restore the saved fields exactly. Check which executable they target before pressing Play. Keep both directories if Steam created another prefix. Avoid deleting or merging them during diagnosis.

The initial retarget and relaunch preserved the prefix on one Cycle 7 installation. Future launcher updates and shortcut recreation need independent checks.
