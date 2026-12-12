# EVE Frontier on Linux

Community workarounds for running the Windows client on Linux. Each fix lists the exact setup tested, what changed, how to tell if it worked, and how to undo it. This is an independent experiment with no publisher affiliation.

## Black screen after character selection?

If you just want to play, try the **DX11 fallback** first. Save your existing Steam launch options, then replace them on the EVE Frontier shortcut with this line.

```text
TRINITYPLATFORM=dx11 %command%
```

This reached the world in an interactive Cycle 7 test. To undo it, restore your previous line. If you're troubleshooting sign-in or patching, neither renderer workaround has been tested for those problems.

## Fix catalog

| ID | Symptom | Tested setup | Evidence |
| --- | --- | --- | --- |
| [001 · DX12 world entry](fixes/001-dx12-world-entry/) | Black screen, audio loop, NVIDIA Xid 13 or 31 after character selection | Stillness 3797278 · RTX 5090 · driver 620.73.04 · Proton Experimental 27263902 | Experimental · two short runs on one host |
| [002 · Managed launcher frame](fixes/002-launcher-frame/) | White edges or clipped title controls under Wine X11 | Launcher 1.13.1-c128-c9b722c · Proton Experimental 27263902 | Experimental · [launcher tests and DX11 character selection](fixes/002-launcher-frame/RESULTS.md) on Xvfb |

**001 is version-specific.** It builds one shader locally from your installed game. No driver downgrade, patch to game files or download of someone else's shader is required. Read the [compatibility checks and rollback](fixes/001-dx12-world-entry/) before trying it. Keep your old launch options available when the client or Proton updates.

## Help test

[Report a result](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) even if the build refused your setup. A clean refusal is useful evidence. Include the build, GPU, driver, runner, last stage reached and elapsed time. Keep game files, shader dumps, account details and raw logs private.

[Propose a new fix](CONTRIBUTING.md) · [Test history](fixes/001-dx12-world-entry/RESULTS.md) · [Changes](CHANGELOG.md)
