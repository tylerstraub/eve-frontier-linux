"""Build the Frontier GameInput adapter locally. Never writes into a prefix."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile

HEADER = "17e83b2de0fd074ed2faca8ca3bbc88a5a074ca2672cabc2afe9c38ee61064f1"
SOURCE = Path(__file__).resolve().parent
INTERFACES = {"IGameInput": 16, "IGameInputDevice": 15, "IGameInputReading": 18}
METHOD = re.compile(r"IFACEMETHOD(?:_\((\w+), |\()(\w+)\)\((.*?)\) PURE;", re.S)


def bases(header):
    """Generate default methods against the exact SDK supplied by the user."""
    lines = []
    for name, count in INTERFACES.items():
        marker = f"DECLARE_INTERFACE_IID_({name},"
        if header.count(marker) != 1:
            raise ValueError(f"Missing or ambiguous {name}")
        body = header.split(marker)[1].split("};")[0]
        methods = METHOD.findall(body)
        if len(methods) != count:
            raise ValueError(f"Unexpected method count for {name}")
        lines.append(f"struct Base{name} : {name} {{")
        for result, method, params in methods:
            result = result or "HRESULT"
            action = {"HRESULT": "return E_NOTIMPL;", "void": ""}.get(result, "return {};")
            args = " ".join(params.split())
            lines.append(f"{result} {method}({args}) override {{ {action} }}")
        lines.append("};")
    return "\n".join(lines) + "\n"


def build(header, out):
    if out.exists() or out.is_symlink():
        raise FileExistsError("Choose a fresh output directory")
    raw = header.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HEADER:
        raise ValueError("Expected Microsoft.GameInput 3.3.195 native/include/GameInput.h")
    stubs = bases(raw.decode("utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "GameInput.h").write_bytes(raw)
        (work / "base.h").write_text(stubs)
        (work / "bridge.cpp").write_bytes((SOURCE / "bridge.cpp").read_bytes())
        subprocess.run([
            "x86_64-w64-mingw32-g++", "-std=c++17", "-O2", "-Wall", "-Wno-unknown-pragmas",
            "-static", "-shared", "bridge.cpp", "-o", "gameinput.dll", "-lxinput1_4", "-luuid",
        ], cwd=work, check=True)
        payload = (work / "gameinput.dll").read_bytes()
    out.mkdir(mode=0o700)
    target = out / "GameInputRedist.dll"
    with target.open("xb") as stream:
        stream.write(payload)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--header", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(build(args.header, args.out))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
