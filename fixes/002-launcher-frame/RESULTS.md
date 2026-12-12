# 002 test results

## 2026-12-11 · Experimental

One Ubuntu 26.04.1 host with RTX 5090, driver 620.73.04, Proton Experimental 27263902 and Windows launcher 1.13.1-c128-c9b722c. The tests used a copied launcher and disposable prefix on authenticated 1600×1000 Xvfb displays at 96 DPI. Openbox managed the main comparison. Window changes came from Win32 calls to the test launcher's window.

| Test | Result |
| --- | --- |
| Rebuilt unmodified Wine geometry code under bspwm | 1400×800 Windows client appeared as 1400×770, clipping the controls. |
| Client rectangle alone | Correct content size under bspwm. Openbox added a second frame. |
| Client rectangle and no additional decorations | Openbox lost the resize hint during maximize and returned to a small window. |
| Final build with flag absent | Openbox added 1/1/20/5 pixel frame extents around a 1400×770 X client. |
| Final build with flag enabled | Three accelerated starts and one software start each passed seven states. |
| Pointer check under bspwm | A synthetic XTEST hover highlighted the close button. No click. |

The four complete runs used initial 1400×800, resize to 942×696, maximize to 1600×1000, restore to 942×696, resize to 1192×796, maximize and restore to 1192×796. Every capture had a full content extent and no pixels above 220 in all three RGB channels in the outer eight right columns or four bottom rows. The X client remained managed with no shape mask or extra frame. Both native maximize flags were present only at the two maximize steps. No new NVIDIA Xid was observed.

These measurements cover launcher geometry on one host. GNOME Xwayland, fractional scaling, physical drag and pointer behavior, Steam UI selection, sign-in, patching and sustained play remain unverified with this runner. The control under Openbox reproduced clipping and redundant decoration. Equivalence to every desktop white-border report remains unconfirmed.

## Game window follow-up on 2026-12-11

On the same host, the 002 runner launched Stillness 3797278 in DX11 through an existing signed-in prefix. A synthetic XTEST Play click on a private 5120×2160 Xvfb display reached character selection. The runner was invoked directly outside the Steam UI.

With Openbox managing the game window, the character screen stayed centered at 1600×1000 and 1920×1000. A maximize request left the client at 5120×2138 with its top left at (50, 80), extending past the display. Neither maximize flag persisted. Unmaximize did not restore the window. Explicitly restoring the original size and position returned a centered 1024×753 client.

This is a game-window observation. The launcher passed its own maximize checks above. No stock-runner comparison established a cause for the game behavior. GNOME maximize behavior remains open.

## 2026-12-11 · Manual DX12 follow-up

A manual Steam launch with 001 configured reached the world on the 002 runner. The game process loaded the rebuilt Wine libraries and the DX12 renderer. Shader override loading was not traced on this run. The game showed a classic Windows title bar on GNOME, prompting [004](../004-gnome-game-frame/).

## Launcher responsiveness

On December 12, 2026, a Cycle 7 player on the same Ubuntu GNOME host using the combined [005 runner](../005-dlss/) reported that sluggish launcher input cleared up after disabling both hardware acceleration and High DPI support. Both settings were verified off in the saved launcher preferences. The scale factor remained 1.

The player changed both settings together. No input latency was measured, and neither setting was tested separately for this symptom. The earlier accelerated and software tests measured window geometry. Whether this helps on stock Proton or other systems is unknown.
