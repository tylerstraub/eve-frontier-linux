// Create the cube-filter pipeline solely to let VKD3D dump its translation.
// No queue, command list, dispatch or game session.
#define INITGUID
#include <d3d12.h>
#include <cfloat>
#include <cstdio>

static int failure(const char *stage, HRESULT hr) {
    std::fprintf(stderr, "%s failed (0x%08lx)\n", stage, static_cast<unsigned long>(hr));
    return 1;
}

int main() {
    static unsigned char code[46768];
    FILE *file = std::fopen("input.dxbc", "rb");
    if (!file || std::fread(code, 1, sizeof code, file) != sizeof code ||
        std::fgetc(file) != EOF)
        return 2;
    std::fclose(file);

    ID3D12Device *device = nullptr;
    HRESULT hr = D3D12CreateDevice(nullptr, D3D_FEATURE_LEVEL_11_0, IID_PPV_ARGS(&device));
    if (FAILED(hr)) return failure("D3D12CreateDevice", hr);

    // b0, a cube at t0, seven independent mip outputs at u0..u6, and s0.
    D3D12_ROOT_PARAMETER params[9] = {};
    params[0].ParameterType = D3D12_ROOT_PARAMETER_TYPE_CBV;
    D3D12_DESCRIPTOR_RANGE ranges[8] = {};
    for (UINT i = 0; i < 8; ++i) {
        ranges[i].RangeType = i ? D3D12_DESCRIPTOR_RANGE_TYPE_UAV : D3D12_DESCRIPTOR_RANGE_TYPE_SRV;
        ranges[i].NumDescriptors = 1;
        ranges[i].BaseShaderRegister = i ? i - 1 : 0;
        params[i + 1].ParameterType = D3D12_ROOT_PARAMETER_TYPE_DESCRIPTOR_TABLE;
        params[i + 1].DescriptorTable = {1, &ranges[i]};
    }
    D3D12_STATIC_SAMPLER_DESC sampler = {};
    sampler.Filter = D3D12_FILTER_MIN_MAG_MIP_LINEAR;
    sampler.AddressU = sampler.AddressV = D3D12_TEXTURE_ADDRESS_MODE_WRAP;
    sampler.AddressW = D3D12_TEXTURE_ADDRESS_MODE_CLAMP;
    sampler.MaxAnisotropy = 16;
    sampler.ComparisonFunc = D3D12_COMPARISON_FUNC_NEVER;
    sampler.MinLOD = -FLT_MAX;
    sampler.MaxLOD = FLT_MAX;
    D3D12_ROOT_SIGNATURE_DESC desc = {9, params, 1, &sampler, D3D12_ROOT_SIGNATURE_FLAG_NONE};
    ID3DBlob *blob = nullptr;
    hr = D3D12SerializeRootSignature(&desc, D3D_ROOT_SIGNATURE_VERSION_1, &blob, nullptr);
    if (FAILED(hr)) return failure("SerializeRootSignature", hr);
    ID3D12RootSignature *root = nullptr;
    hr = device->CreateRootSignature(0, blob->GetBufferPointer(), blob->GetBufferSize(),
                                     IID_PPV_ARGS(&root));
    if (FAILED(hr)) return failure("CreateRootSignature", hr);
    D3D12_COMPUTE_PIPELINE_STATE_DESC pipeline = {};
    pipeline.pRootSignature = root;
    pipeline.CS = {code, sizeof code};
    ID3D12PipelineState *state = nullptr;
    hr = device->CreateComputePipelineState(&pipeline, IID_PPV_ARGS(&state));
    if (FAILED(hr)) return failure("CreateComputePipelineState", hr);
    state->Release();
    root->Release();
    blob->Release();
    device->Release();
    return 0;
}
