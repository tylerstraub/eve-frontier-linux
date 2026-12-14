# 007 · Test record

## 2026-12-13 · Experimental

One [Ubuntu x86-64 setup](../../guides/environment.md), launcher `1.13.1-c128-c9b722c`, Stillness `3797278`, RTX 5090, driver `620.73.04`. The base was 005 on Proton Experimental `27263902`. Wine and Steam Audio came from [Proton-CachyOS 11.0-20261203 SLR](https://github.com/CachyOS/proton-cachyos/releases/tag/cachyos-11.0-20261203-slr). Credit to the CachyOS contributors and [Valve Steam Audio](https://github.com/ValveSoftware/steam-audio).

### Baseline and controls

The original Wine implementation returned zero from GetMaxDynamicObjectCount. Frontier's Wwise check rejected zero. [Microsoft's documentation](https://learn.microsoft.com/en-us/windows/win32/coreaudio/render-spatial-sound-using-spatial-audio-objects) describes this capability check. Swapping only audio modules caused driver faults or initialization failure in isolation. The matched Wine set exposed zero slots when disabled and 112 when enabled.

### Private game test

A private Proton launcher used a disposable prefix overlay, Xwayland, synthetic input, 001's DX12 settings, 005's graphics and NGX modules and the 006 adapter installed. The endpoint warning cleared. The toggle changed stream routing. A separate traced launch started the Steam Audio HRTF engine with a 12-channel bed, up to 112 dynamic objects and 48 kHz stereo output. The game made object-position calls. Sampled positions were centered. World entry passed. A subsequent normal local session sounded spatial to the listener with no obvious defects. A 15-second private stereo sample had no full-scale samples or silent 10 ms blocks.

### Public build test

The builder produced a separate Steam manifest and minimal audio settings. All 5,631 other regular files in the private runtime manifest matched by SHA-256. Symlink paths and targets under files/ matched. The output's Wine ran a synthetic Windows client on an isolated Xvfb display and private PulseAudio sink. A separate wrapper check started HRTF using an absolute Proton path. A relative wrapper path produced a broken prefix link in a disposable test.

The client placed four identical impulses at each of six positions. The control used a deliberately incomplete audio provider in the test process only. Wine logged a fallback to stereo panning. Both paths reported 112 available slots.

| Measurement | Steam Audio HRTF | Panning control |
| --- | --- | --- |
| Lateral source | Nearer ear peaked 30–31 samples earlier | Opposite ear silent |
| Above versus below | 6.87 dB | 0.00 dB |
| Front versus rear | 5.89 dB | 0.00 dB |

Spectral differences are RMS differences in level-normalized magnitude spectra in dB, averaged across ears before log conversion, using bins 5–349 of a 1024-point FFT at 48 kHz. These measurements distinguish rendering modes. They do not measure player localization accuracy.

Direct Steam game launch and sustained play with the published builder, independent reproduction, controller and window behavior on the new Wine set, exact in-game emitter placement, other hardware and later builds remain unverified.
