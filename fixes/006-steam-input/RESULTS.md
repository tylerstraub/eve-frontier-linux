# 006 test record

**Experimental · one Ubuntu 26.04 setup.** Cycle 7 Stillness 3797278, launcher 1.13.1-c128-c9b722c, Steam Runtime 4, custom runner 005 based on Proton Experimental 27263902, RTX 5090 and NVIDIA 620.73.04. Steam Controller via receiver with Steam Input enabled.

## 2026-12-11

- Proton exposed XInput, but its builtin GameInput returned E_NOTIMPL for legacy creation. The Microsoft.GameInput 3.3.195 v3 loader returned E_NOINTERFACE. Enable Gamepad alone still left only Auto-detect.
- A prototype crashed after a reading callback. Holding an internal reference during dispatch passed tests for a borrowed reading, balanced references and release inside the callback. Another launcher attempt stopped on a build-info fetch error.
- The first playable prototype exposed only the gamepad kind. The pad appeared connected and selectable but the player reported no ship response. In a copied DX11 prefix, callback dispatch occurred without a gamepad state read.
- Advertising both gamepad and generic controller capabilities with six axes, ten buttons and an eight-way switch produced repeated state reads. A diagnostic run sampled 4,501 callbacks and 4,502 reads including the initial read. Synthetic XTEST on a private display was used for menus. No flight claim follows from those tests.
- The player confirmed physical ship response on the revised, non-logging build in live DX12. The client mapped the adapter and D3D12 runtime. This is the implementation shared here.

## 2026-12-12

The public source cross-compiled with MinGW-w64 GCC 13. Its PE code section matched the installed flight-tested build. In a disposable prefix the v3 loader failed before installation, read the Steam virtual pad after installation and returned to E_NOINTERFACE after removal. Two reading subscriptions stopped cleanly. Separate synthetic fixtures for an absent device and a press, axis change and release matched the earlier probe results. The public build was tested outside the game. The live session kept the original working DLL.

The player reported the optional mouse and wheel layout working. Upper-grip Escape was checked in the loaded layout only. Independent reproduction, every control, reconnect, sustained play, other pad IDs, stock Proton and later cycles remain unverified. Report detection, actual motion, release and rollback separately. Keep raw logs and account information private.
