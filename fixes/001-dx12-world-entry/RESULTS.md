# 001 · Test record

2026-12-11 · One RTX 5090 host · [Exact versions](README.md#check-compatibility-first)

| Configuration | Observed outcome |
| --- | --- |
| Unmodified DX12 | Black screen after selection. Xid 13 in ordinary runs and Xid 31 in a diagnostic run. |
| DX11 | Interactive and private-display world entry passed. |
| Descriptor buffers alone, reduced quality alone, DXR disabled alone | Xid 13 persisted in separate runs. |
| Temporary array writes removed | Xid 13 persisted. |
| Shared table with default descriptor heap | Brief rendered world followed by Xid 109. Disabling DXR or changing indirect draw batching also timed out. |
| Shared table generated for descriptor buffers, internal cache off | One diagnostic and two stock Proton runs entered the world. No new Xid. |

The two stock runs used a private Xvfb display, a 1024×753 game window and synthetic input. Both showed changing frames, responded to the menu after a minute, displayed Raytraced shadow quality and quit. One logged the exact override load. The other used the saved launch options without diagnostic logging and confirmed the DX12 module in the process. We have no flight, travel, long-session, performance or Windows image comparison. Independent confirmations are welcome.

## Why these changes

Synchronized VKD3D breadcrumbs narrowed the initial fault to a 342 × 6 × 1 dispatch of compute shader `5d529c6772b51d66`. Its cube filter has a private table of 2,525 four-float vectors. The rewrite distributes initialization across 64 lanes, places one copy in workgroup memory and synchronizes all lanes before any early return. It preserves the seven image writes. The later timeout occurred near indirect draws. The observations do not prove a driver or engine root cause.

The standalone builder recreated the original descriptor-buffer translation and the tested output byte for byte from installed resources. The generated shader stays on the player's machine. The upstream [VKD3D-Proton report](https://github.com/HansKristian-Work/vkd3d-proton/issues/3048) describes related symptoms on another driver. It is not an independent test of this fix.
