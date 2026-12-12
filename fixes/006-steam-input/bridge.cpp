#include <windows.h>
#include <xinput.h>
#include "GameInput.h"
using namespace GameInput::v3;
#include "base.h"

// Limited to one Steam virtual pad and a single reading subscriber.
#include <new>
#include <cstring>
#include <atomic>
using Token = GameInputCallbackToken;
// Combine gamepad, axes, buttons and switches so Frontier reads state.
constexpr auto pad = GameInputKind(0x4000e);
static uint64_t stamp() {
    LARGE_INTEGER t, f;
    QueryPerformanceCounter(&t);
    QueryPerformanceFrequency(&f);
    return t.QuadPart * 1000000ULL / f.QuadPart;
}
template <class T> struct Object : T {
    std::atomic<ULONG> refs{1};
    ULONG AddRef() override { return ++refs; }
    ULONG Release() override {
        auto n = --refs;
        if (!n)
            delete this;
        return n;
    }
    virtual ~Object() = default;
    HRESULT QueryInterface(REFIID id, void **p) override {
        if (!p)
            return E_POINTER;
        *p = nullptr;
        if (id != IID_IUnknown)
            return E_NOINTERFACE;
        *p = this;
        AddRef();
        return S_OK;
    }
};
struct Device : Object<BaseIGameInputDevice> {
    GameInputDeviceInfo info{};
    GameInputGamepadInfo layout{};

    GameInputLabel axes[6] = {GameInputLabelUnknown,         GameInputLabelUnknown,
                              GameInputLabelUnknown,         GameInputLabelUnknown,
                              GameInputLabelXboxLeftTrigger, GameInputLabelXboxRightTrigger};
    GameInputLabel keys[10] = {GameInputLabelXboxA,
                               GameInputLabelXboxB,
                               GameInputLabelXboxX,
                               GameInputLabelXboxY,
                               GameInputLabelXboxLeftShoulder,
                               GameInputLabelXboxRightShoulder,
                               GameInputLabelXboxView,
                               GameInputLabelXboxMenu,
                               GameInputLabelXboxLeftStickButton,
                               GameInputLabelXboxRightStickButton};
    GameInputControllerSwitchInfo hat{{GameInputLabelXboxDPadUp, GameInputLabelNone,
                                       GameInputLabelXboxDPadRight, GameInputLabelNone,
                                       GameInputLabelXboxDPadDown, GameInputLabelNone,
                                       GameInputLabelXboxDPadLeft, GameInputLabelNone},
                                      GameInput8WaySwitch};
    GameInputControllerInfo controller{6, axes, 10, keys, 1, &hat};
    Device() {
        info.controllerInfo = &controller;
        layout.menuButtonLabel = keys[7];
        layout.viewButtonLabel = keys[6];
        layout.leftShoulderButtonLabel = keys[4];
        layout.rightShoulderButtonLabel = keys[5];
        layout.leftThumbstickButtonLabel = keys[8];
        layout.rightThumbstickButtonLabel = keys[9];
        layout.dpadUpLabel = hat.labels[0];
        layout.dpadRightLabel = hat.labels[2];
        layout.dpadDownLabel = hat.labels[4];
        layout.dpadLeftLabel = hat.labels[6];
        info.vendorId = 0x28de;
        info.productId = 0x11ff;
        info.usage = {1, 5};
        memcpy(&info.deviceId, "SteamInput-0", 12);
        info.deviceRootId = info.deviceId;
        info.deviceFamily = GameInputFamilyXbox360;
        info.displayName = "Steam Input Xbox 360";
        info.pnpPath = "SteamInput-0";
        info.supportedInput = pad;
        layout.supportedLayout = GameInputGamepadButtons(0x3fff);
        layout.aButtonLabel = GameInputLabelXboxA;
        layout.bButtonLabel = GameInputLabelXboxB;
        layout.xButtonLabel = GameInputLabelXboxX;
        layout.yButtonLabel = GameInputLabelXboxY;
        info.gamepadInfo = &layout;
    }
    HRESULT GetDeviceInfo(const GameInputDeviceInfo **p) override {
        if (!p)
            return E_POINTER;
        *p = &info;
        return S_OK;
    }
    bool read(XINPUT_STATE &x) {
        struct Caps {
            XINPUT_CAPABILITIES cap;
            WORD vid, pid, version, extra;
            DWORD unk;
        } c{};
        // Proton XInputGetCapabilitiesEx (ordinal 108) distinguishes the virtual
        // pad from a raw receiver or a keyboard with a joystick interface.
        static auto ex = (DWORD(WINAPI *)(DWORD, DWORD, DWORD, Caps *))GetProcAddress(
            GetModuleHandleA("xinput1_4.dll"), (LPCSTR)108);
        if (!ex)
            return false;
        for (int i = 0; i < 4; i++)
            if (!ex(1, i, 0, &c) && c.vid == info.vendorId && c.pid == info.productId &&
                !XInputGetState(i, &x))
                return true;
        return false;
    }
    GameInputDeviceStatus GetDeviceStatus() override {
        XINPUT_STATE x;
        return read(x) ? GameInputDeviceConnected : GameInputDeviceNoStatus;
    }
};
struct Reading : Object<BaseIGameInputReading> {
    // A borrowed callback argument may be released by the receiver.
    // Keep an internal reference until return, independent of public references.
    static constexpr ULONG pinned = 1u << 31;
    void beginCallback() { refs.store(pinned); }
    ULONG Release() override {
        ULONG n = refs.load();
        for (;;) {
            if (n == pinned)
                return 0;
            if (refs.compare_exchange_weak(n, n - 1))
                break;
        }
        if (n == 1)
            delete this;
        return (n - 1) & ~pinned;
    }
    ULONG AddRef() override { return (++refs) & ~pinned; }
    void endCallback() {
        if (refs.fetch_sub(pinned) == pinned)
            delete this;
    }
    Device *d;
    XINPUT_GAMEPAD p;
    uint64_t ts = stamp();
    Reading(Device *a, XINPUT_GAMEPAD b) : d(a), p(b) { d->AddRef(); }
    ~Reading() { d->Release(); }
    GameInputKind GetInputKind() override { return pad; }
    uint64_t GetTimestamp() override { return ts; }
    void GetDevice(IGameInputDevice **out) override {
        if (out) {
            d->AddRef();
            *out = d;
        }
    }

    uint32_t GetControllerAxisCount() override { return 6; }
    uint32_t GetControllerButtonCount() override { return 10; }
    uint32_t GetControllerSwitchCount() override { return 1; }
    uint32_t GetControllerAxisState(uint32_t n, float *out) override {
        if (!out)
            return 0;
        auto norm = [](SHORT a) { return .5f + .5f * a / (a < 0 ? 32768.f : 32767.f); };
        float v[6] = {norm(p.sThumbLX), norm(p.sThumbLY),       norm(p.sThumbRX),
                      norm(p.sThumbRY), p.bLeftTrigger / 255.f, p.bRightTrigger / 255.f};
        if (n > 6)
            n = 6;
        memcpy(out, v, n * sizeof(float));
        return n;
    }
    uint32_t GetControllerButtonState(uint32_t n, bool *out) override {
        if (!out)
            return 0;
        constexpr WORD bits[10] = {0x1000, 0x2000, 0x4000, 0x8000, 0x100,
                                   0x200,  0x20,   0x10,   0x40,   0x80};
        if (n > 10)
            n = 10;
        for (uint32_t i = 0; i < n; i++)
            out[i] = (p.wButtons & bits[i]) != 0;
        return n;
    }
    uint32_t GetControllerSwitchState(uint32_t n, GameInputSwitchPosition *out) override {
        if (!n || !out)
            return 0;
        constexpr int directions[16] = {0, 1, 5, 0, 7, 8, 6, 0, 3, 2, 4, 0, 0, 0, 0, 0};
        *out = GameInputSwitchPosition(directions[p.wButtons & 15]);
        return 1;
    }
    bool GetGamepadState(GameInputGamepadState *out) override {
        if (!out)
            return false;
        auto axis = [](SHORT x) { return x / (x < 0 ? 32768.f : 32767.f); };
        unsigned w = p.wButtons;
        *out = {GameInputGamepadButtons(((w & 0x30) >> 4) | ((w & 0xf000) >> 10) | ((w & 15) << 6) |
                                        ((w & 0x300) << 2) | ((w & 0xc0) << 6)),
                p.bLeftTrigger / 255.f,
                p.bRightTrigger / 255.f,
                axis(p.sThumbLX),
                axis(p.sThumbLY),
                axis(p.sThumbRX),
                axis(p.sThumbRY)};
        return true;
    }
};
struct Api : Object<BaseIGameInput> {
    Device *d = new Device;
    HANDLE stop = CreateEvent(nullptr, TRUE, FALSE, nullptr), thread = nullptr;
    DWORD tid = 0;
    GameInputReadingCallback cb = nullptr;
    void *ctx = nullptr;
    ~Api() {
        UnregisterCallback(2);
        if (stop)
            CloseHandle(stop);
        d->Release();
    }
    uint64_t GetCurrentTimestamp() override { return stamp(); }
    HRESULT GetCurrentReading(GameInputKind k, IGameInputDevice *dev,
                              IGameInputReading **r) override {
        if (!r)
            return E_POINTER;
        *r = nullptr;
        if (!(k & pad) || (dev && dev != d))
            return E_INVALIDARG;
        XINPUT_STATE x;
        if (!d->read(x))
            return GAMEINPUT_E_DEVICE_DISCONNECTED;
        *r = new (std::nothrow) Reading(d, x.Gamepad);
        return *r ? S_OK : E_OUTOFMEMORY;
    }
    HRESULT RegisterDeviceCallback(IGameInputDevice *dev, GameInputKind k, GameInputDeviceStatus f,
                                   GameInputEnumerationKind e, void *c, GameInputDeviceCallback fn,
                                   Token *t) override {
        if (!fn || (dev && dev != d) || !(k & pad))
            return E_INVALIDARG;
        if (t)
            *t = 1;
        if (e != GameInputNoEnumeration && (f & GameInputDeviceConnected) && d->GetDeviceStatus())
            fn(1, c, d, stamp(), GameInputDeviceConnected, GameInputDeviceNoStatus);
        return S_OK;
    }
    static DWORD WINAPI worker(void *arg) {
        auto *a = (Api *)arg;
        bool first = true;
        XINPUT_GAMEPAD last{};
        while (WaitForSingleObject(a->stop, 8) == WAIT_TIMEOUT) {
            XINPUT_STATE x;
            if (!a->d->read(x))
                continue;
            if (first || memcmp(&last, &x.Gamepad, sizeof last)) {
                auto *r = new (std::nothrow) Reading(a->d, x.Gamepad);
                if (!r)
                    break;
                first = false;
                last = x.Gamepad;
                r->beginCallback();
                a->cb(2, a->ctx, r);
                r->endCallback();
            }
        }
        return 0;
    }
    HRESULT RegisterReadingCallback(IGameInputDevice *dev, GameInputKind k, void *c,
                                    GameInputReadingCallback fn, Token *t) override {
        if (!fn || !(k & pad) || (dev && dev != d) || thread || !stop)
            return E_INVALIDARG;
        cb = fn;
        ctx = c;
        ResetEvent(stop);
        if (t)
            *t = 2;
        thread = CreateThread(nullptr, 0, worker, this, 0, &tid);
        return thread ? S_OK : E_FAIL;
    }
    void StopCallback(Token t) override {
        if (t == 2 && stop)
            SetEvent(stop);
    }
    bool UnregisterCallback(Token t) override {
        if (t == 1)
            return true;
        if (t != 2 || !thread)
            return false;
        StopCallback(t);
        if (tid == GetCurrentThreadId())
            return false;
        WaitForSingleObject(thread, INFINITE);
        CloseHandle(thread);
        thread = nullptr;
        return true;
    }
};
extern "C" __declspec(dllexport) HRESULT WINAPI GameInputInitialize(REFIID id, void **p) {
    if (!p)
        return E_POINTER;
    *p = nullptr;
    if (id != IID_IGameInput)
        return E_NOINTERFACE;
    try {
        *p = static_cast<IGameInput *>(new Api);
        return S_OK;
    } catch (...) {
        return E_OUTOFMEMORY;
    }
}
