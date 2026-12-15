# Ghost Protocol on native Steam

**Experimental · Stillness 3847335 · December 15, 2026.** [frontier-ghost.py](../frontier-ghost.py) starts the installed Windows companion through Proton. A Linux MCP client can use its standard input and output. No separate Wine installation, network listener or graphics workaround is required by the script.

## Does this fit your setup?

This first version targets native Steam on x86-64 Linux, Python 3.10+, Steam Linux Runtime 4 under the Steam root, an X11 or Xwayland desktop and a runner with the tested Wine 64-bit preloader layout. Use the default Stillness installation in the game's existing prefix. Skip Flatpak, separate containers, redirected game directories and other builds. See the [environment guide](environment.md) for the older Cycle 7 fixes.

Keep one Frontier game open. A launcher alone is insufficient. Use [the existing shortcut prefix](prefix.md), the runner selected for the shortcut and the same desktop user. Never copy game arguments or a process environment to find them. They can include sign-in credentials.

## Check first

From the repository root, replace the two placeholders. Use absolute paths. The first directory contains `pfx`, the second contains `proton`. If needed add `--steam /absolute/steam/root` to the Bash array. The default is `~/.steam/steam`.

```bash
ghost=(python3 "$PWD/frontier-ghost.py" --compat "/path/to/steamapps/compatdata/NUMBER" --proton "/path/to/steamapps/common/Proton - Experimental")
"${ghost[@]}" check
```

The default check reads installation files and verifies one same-user game process, its mapped executable, runner, build and both executable hashes. It launches nothing. A match cannot establish discovery or pairing. Stop on a mismatch, including after an update. Do not edit the hashes to force a match.

## First connection

Review current game terms and [first connection guidance](https://github.com/tylerstraub/eve-frontier-ghost-protocol/blob/main/docs/start.md). The external programs setting can also change the blockchain setting. Check both separately. The script never changes those settings itself.

```bash
"${ghost[@]}" help
"${ghost[@]}" list-help
"${ghost[@]}" list
```

Keep output private. Stop if the expected game is missing or ambiguous. Check the shortcut, runner, game settings and feature availability. Avoid launching another copy. Use the following only when ready for an in-game permission prompt. Choose your own recognizable program name and keep it consistent.

```bash
"${ghost[@]}" pair-help
"${ghost[@]}" pair --program LocalObserver
```

The wrapper requests only `observe` and suppresses pairing output except the exit status. Decline any unexpected name, target or permissions. Verify the grant in game. Do not retry automatically. After approval, inspect `catalog-help` and then `catalog --program LocalObserver` privately. The launcher does not save results. Proton and the companion can write ordinary prefix state, including pairing material.

## Use an MCP client

Configure a local stdio client with the equivalent of these fields. Replace all example paths and use the approved program name. The MCP client must have access to the same desktop, Steam installation and game processes.

```json
{
  "command": "/usr/bin/python3",
  "args": [
    "/absolute/path/to/frontier-ghost.py", "mcp",
    "--compat", "/absolute/path/to/compatdata/NUMBER",
    "--proton", "/absolute/path/to/Proton - Experimental",
    "--program", "LocalObserver"
  ]
}
```

Use `meta` in place of `mcp` to request compact tools explicitly. Inspect the [actual tools](https://github.com/tylerstraub/eve-frontier-ghost-protocol/blob/main/docs/mcp.md) before allowing calls. Five tools can be normal. Keep automatic approval off. Some observe commands perform actions. Check the inner command and effect even when the outer tool name stays the same. The wrapper passes MCP through unchanged.

## Evidence and rollback

On stock Proton Experimental 11.0 (20261209), the actual bundled companion completed help, MCP initialization and unpaired tool listing in a disposable, network-isolated prefix with a synthetic game. The launcher matched that fixture with a test game pin and ran companion help through a substitute runtime entry point. Source tests exercise refusal paths. **The real Steam runtime handoff, live discovery, pairing, game calls and event delivery still need independent verification.** No client files are distributed.

Close the MCP client, stop invoking the script and remove its client configuration. Revoke temporary program permissions in game and restore previous settings. Leave the Steam shortcut and prefix intact. Report build, runner version, failed stage and sanitized error only. Keep raw responses, account details, private paths and credentials out of issues.
