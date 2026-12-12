# 003 · Test record

2026-12-11 · Ubuntu 26.04.1 x86-64 · Stillness Cycle 7 build 3797278 · RTX 5090 · NVIDIA 620.73.04 · Proton Experimental 27263902

| Configuration | Last verified stage |
| --- | --- |
| Stock Proton, default DX12 | Black screen after character selection. NVIDIA Xid 13 in ordinary runs and Xid 31 during diagnostics. |
| Stock Proton, DX11 requested from the Steam shortcut | The client inherited the setting. The player confirmed world entry. No new Xid was observed during the check. |
| Stock Proton, DX11 on private Xvfb | Synthetic XTEST input through the signed-in launcher and character selection reached a rendered world. No new Xid during the comparison. |
| [002 runner](../002-launcher-frame/RESULTS.md), DX11 on private Xvfb | Character selection and managed resize checked. World entry remains unverified with this runner. |

The stock DX11 runs also served as controls for [001](../001-dx12-world-entry/RESULTS.md). They are the same observations, counted once. A separate community report suggested the setting. We have no independent reproduction of this exact configuration, long-session measurement, performance comparison or result for later client builds.

The repository tests check the documented launch line and its separation from 001. Live verification requires the [manual test](README.md#verify).
