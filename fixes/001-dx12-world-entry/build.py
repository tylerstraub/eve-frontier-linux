#!/usr/bin/env python3
"""Build fix 001 using the player's own Stillness and Proton installations."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
NAME = "5d529c6772b51d66.spv"
BUILD = "3797278"
RESOURCE = "68/68b05872c8d9515f_6be2bcbdfbfcecda35aa1eae8071cc28"
DXBC = "ccf8ae6888eff32b3f47a9b981236036649de57cf7f167c4b33a4c8cf2204e76"
SOURCE = "c5728a7d60305651ed969f26cce0530d6ba2502cd8e31b88e3f641b37c2813aa"
RESULT = "26d5811ee70c05de6f64d467e4f87d563402e69fb615261020fa0736bcd8567a"
DLLS = {
    "vkd3d-proton/x86_64-windows/d3d12core.dll": "3dd92664a0e3e7e396c2e810fc8570da009ce41ba097fd2d10e2e5292fbdc068",
    "vkd3d-proton/x86_64-windows/d3d12.dll": "4f2cdb1c2d596c089178b654bda1bb5e2fc175be62f0947733a7575fff100566",
    "dxvk/x86_64-windows/dxgi.dll": "e1093c020bde1ef5392ef326fd7d3d44a544d226a3296e25fcee927252071b29",
}


def verify(data, digest, label):
    actual = hashlib.sha256(data).hexdigest()
    if actual != digest:
        raise ValueError(f"Unsupported {label} SHA-256 {actual}. Keep your previous launch options.")
    return data


def game_shader(game):
    meta = (game / "stillness/start.ini").read_text(encoding="utf-8-sig")
    if not re.search(rf"(?m)^build[ \t]*=[ \t]*{BUILD}[ \t]*$", meta):
        raise ValueError(f"Expected Stillness build {BUILD}")
    with (game / "ResFiles" / RESOURCE).open("rb") as resource:
        resource.seek(48)
        return verify(resource.read(46768), DXBC, "client shader")


def translate(game, proton, work):
    (work / "input.dxbc").write_bytes(game_shader(game))
    files = proton.resolve(strict=True) / "files"
    for relative, digest in DLLS.items():
        dll = files / "lib/wine" / relative
        (work / dll.name).write_bytes(verify(dll.read_bytes(), digest, dll.name))
    subprocess.run(["x86_64-w64-mingw32-g++", "-O2", "-Wall", "-Wextra", "-static",
                    HERE / "translate.cpp", "-o", "translate.exe", "-ld3d12", "-ldxguid"],
                   cwd=work, check=True, timeout=90)
    dump = work / "dump"
    dump.mkdir()
    # Do not inherit a game prefix, enabled overrides or Steam account variables.
    env = {k: os.environ[k] for k in ("HOME", "USER", "PATH", "DISPLAY", "XAUTHORITY",
                                     "XDG_RUNTIME_DIR", "VK_DRIVER_FILES") if k in os.environ}
    env.update(WINEPREFIX=str(work / "prefix"), WINEDEBUG="-all",
               WINEDLLOVERRIDES="mscoree,mshtml=;dxgi,d3d12,d3d12core=n",
               VKD3D_CONFIG="no_descriptor_heap,force_raw_va_cbv",
               VKD3D_SHADER_DUMP_PATH=f"Z:{dump}", VKD3D_SHADER_CACHE_PATH="0",
               DXVK_LOG_LEVEL="error", VKD3D_DEBUG="err")
    if not env.get("DISPLAY"):
        raise ValueError("Run from an X11 or Xwayland session with Vulkan access")
    try:
        subprocess.run([files / "bin/wine", "./translate.exe"], cwd=work, env=env,
                       check=True, timeout=90)
    finally:
        # Only the temporary prefix created by this invocation.
        subprocess.run([files / "bin/wineserver", "-w"], cwd=work, env=env,
                       check=True, timeout=30)
    return (dump / NAME).read_bytes()


def transform(text):
    # IDs here belong only to the pinned module and spirv-dis version.
    table = next(line for line in text.splitlines() if "%11847 = OpConstantComposite " in line)
    values = table.split()[4:]
    if len(values) != 2525 or text.count("OpImageWrite") != 7 or "LocalSize 64 1 1" not in text:
        raise ValueError("Unexpected cube filter layout")
    text = text.replace(table, "").replace(" %11849\n", " %11849 %lane\n", 1)
    text = text.replace("OpDecorate %SV_DispatchThreadID",
                        "OpDecorate %lane BuiltIn LocalInvocationIndex\nOpDecorate %SV_DispatchThreadID")
    text = text.replace("OpTypePointer Private %_arr_v4float_uint_2525",
                        "OpTypePointer Workgroup %_arr_v4float_uint_2525")
    text = text.replace("Private %11847", "Workgroup")
    text = text.replace("OpInBoundsAccessChain %_ptr_Private_float %11849",
                        "OpInBoundsAccessChain %sharedFloat %11849")

    declarations = [
        "%sharedFloat = OpTypePointer Workgroup %float",
        "%sharedVector = OpTypePointer Workgroup %v4float",
        "%lane = OpVariable %_ptr_Input_uint Input",
        "%sync = OpConstant %uint 264",  # AcquireRelease | WorkgroupMemory
    ]
    cases = " ".join(f"{i} %case{i}" for i in range(64))
    init = ["%local = OpLoad %uint %lane", "OpSelectionMerge %joined None",
            f"OpSwitch %local %joined {cases}"]
    # One writer per vector. Every lane reaches the barrier before any early return.
    for i in range(64):
        init.append(f"%case{i} = OpLabel")
        for j in range(i, len(values), 64):
            declarations.append(f"%idx{j} = OpConstant %uint {j}")
            init.extend([f"%dst{j} = OpAccessChain %sharedVector %11849 %idx{j}",
                         f"OpStore %dst{j} {values[j]}"])
        init.append("OpBranch %joined")
    init.extend(["%joined = OpLabel", "OpControlBarrier %uint_2 %uint_2 %sync"])
    text = text.replace("%main = OpFunction", "\n".join(declarations + ["%main = OpFunction"]))
    return text.replace("OpBranch %12569", "\n".join(init + ["OpBranch %12569"]))


def generate(source):
    verify(source, SOURCE, "descriptor-buffer translation")
    text = subprocess.check_output(["spirv-dis", "-"], input=source).decode()
    shader = subprocess.check_output(["spirv-as", "--target-env", "spv1.6", "-o", "-", "-"],
                                     input=transform(text).encode())
    subprocess.run(["spirv-val", "--target-env", "vulkan1.4", "--scalar-block-layout", "-"],
                   input=shader, check=True)
    return verify(shader, RESULT, "output")


def launch_options(destination):
    if not destination.is_absolute() or not re.fullmatch(r"/[a-zA-Z0-9._/-]+", str(destination)):
        raise ValueError("Choose an absolute output path without spaces or shell characters")
    return ("VKD3D_CONFIG=no_descriptor_heap VKD3D_SHADER_CACHE_PATH=0 "
            f"VKD3D_SHADER_OVERRIDE=Z:{destination} %command%")


def install(shader, destination):
    options = launch_options(destination)
    verify(shader, RESULT, "output")
    destination.mkdir(mode=0o700)
    with (destination / NAME).open("xb") as output:
        output.write(shader)
    verify((destination / NAME).read_bytes(), RESULT, "installed shader")
    return options


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", required=True, type=Path, help="Directory containing stillness and ResFiles")
    parser.add_argument("--proton", required=True, type=Path, help="Trusted Proton Experimental directory")
    parser.add_argument("--out", required=True, type=Path, help="New absolute directory outside this checkout")
    args = parser.parse_args()
    try:
        destination = args.out
        launch_options(destination)
        if destination.is_symlink() or destination.exists() or destination.resolve().is_relative_to(HERE.parents[1]):
            raise ValueError("Use a fresh directory outside the repository")
        if not destination.parent.is_dir():
            raise ValueError("Create the output parent directory first")
        with tempfile.TemporaryDirectory(prefix="frontier-001-", dir=destination.parent) as tmp:
            shader = generate(translate(args.game, args.proton, Path(tmp)))
        options = install(shader, destination)
    except (OSError, ValueError, subprocess.SubprocessError, StopIteration) as exc:
        parser.exit(1, f"Build stopped. {exc}\n")
    print(f"Verified {NAME} SHA-256 {RESULT}\nSteam launch options for EVE Frontier only\n{options}")


if __name__ == "__main__":
    main()
