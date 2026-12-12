# 005 test record

## 2026-12-11 · Experimental

One Ubuntu 26.04 host, RTX 5090, NVIDIA 620.73.04, Stillness 3797278, launcher 1.13.1-c128-c9b722c, Steam Runtime 4, Proton Experimental build 27263902 with 002 and 004, VKD3D-Proton 91320c71a02fcd8 and DX12 workaround 001. Six private Xvfb sessions used synthetic XTEST input and a copied prefix. The runner was invoked directly through the Steam runtime.

1. Baseline at character selection offered Off, AMD FSR 1.0, AMD FSR 3 and Intel XeSS. No DLSS. NVAPI recognized the GPU.
2. NGX diagnostics showed signed-library load failures for both bundled 310.3.0 modules and disqualified both. Their Authenticode signatures verified under Fenris Creations. This does not establish corruption, a specific certificate issue or Windows behavior.
3. A separate NGX search directory with NVIDIA-signed 310.9.16 Super Resolution alone restored NVIDIA DLSS. Applied Quality, entered the world, observed changing frames, checked the shader override and reopened settings with Quality still selected. Frame Generation remained disabled. Brief black frames occurred during changes.
4. Adding the NVIDIA-signed 310.9.16 Frame Generation module made Off and On selectable. Applied On and reopened settings at character selection.
5. The builder's separate runner loaded both modules and retained Quality and On across restart. Switched both off and applied.
6. Returned to the original runner. The baseline menu returned. All six game sessions quit from the menu. No kernel NVIDIA Xid appeared during the tests.

The first two positive tests used a temporary Proton script pointing to the test directory. The packaged runner uses a path relative to its own script. The comparison changes file version, signer and lookup path. It establishes a workaround without isolating the exact cause. These virtual tests did not cover desktop play or world entry with both modules.

## 2026-12-11 · Manual follow-up

The player reported that all tested functions passed, including DLSS and Frame Generation. The Steam shortcut selected 005 on Stillness 3797278. The installed runner and module hashes matched, and the kernel recorded no NVIDIA Xid during the test window. Frame Generation was saved Off at closeout.

This is a functional report from the same host. Generated-frame counts, FPS gains, latency, sustained stability and independent replication remain unverified. Retest on the next client build.
