"""Build a separate Frontier runner from a trusted, stopped Proton tree."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil

PROTON = "6cff3996c03ee184b1511f6bf2e1f5d91abddea7a5bfd98be53966ca9e9bee97"
MANIFEST = "bb81d44a687cc6f4ea7ae05fa9f0502f35c48e462051809dce3b2a58492e3498"
GAME = {
    "nvngx_dlss.dll": "11e86fadbc29b1c298f659319b57d4f6566649fbd4e934daae194994dacc21e6",
    "nvngx_dlssg.dll": "33563d49a406bfe0635dab27a303a2e835d218f8f6a6bb4479da5615758f4b69",
}
NVIDIA = {
    "nvngx_dlss.dll": "d00b5b0ab29c3ca101b70c3a5ecb3a01b7ef33766a3383a28a18623083e6123e",
    "nvngx_dlssg.dll": "8d59d49b36410dd6b62fef2503a5871d347415bd85d943fa0848563a95dd50c7",
}
OLD = 'self.env["NVIDIA_WINE_DLL_DIR"] = self.nvidia_wine_dll_dir'
NEW = 'self.env["NVIDIA_WINE_DLL_DIR"] = g_proton.path("frontier-ngx")'
VDF = """"compatibilitytools"
{
    "compat_tools"
    {
        "frontier-005-27263902"
        {
            "install_path" "."
            "display_name" "Frontier 005 DLSS (Proton 27263902)"
            "from_oslist" "windows"
            "to_oslist" "linux"
        }
    }
}
"""


def verified(path, digest):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular file: {path}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256: {path}")
    return data


def build(proton, game, modules, out):
    if out.is_symlink() or out.exists() or any(
        out.resolve().is_relative_to(root.resolve()) for root in (proton, game, modules)
    ):
        raise ValueError("Choose a new output outside all inputs")
    if not re.search(r"^build = 3797278$", (game / "start.ini").read_text(), re.M):
        raise ValueError("Expected Stillness 3797278")
    for name, digest in GAME.items():
        verified(game / "bin64" / name, digest)
    verified(proton / "toolmanifest.vdf", MANIFEST)
    source = verified(proton / "proton", PROTON).decode()
    if source.count(OLD) != 1:
        raise ValueError("Unexpected NGX assignment")
    payload = {name: verified(modules / name, digest) for name, digest in NVIDIA.items()}
    out.mkdir(mode=0o700)
    try:
        def ignore(directory, names):
            skipped = {"__pycache__"}
            if Path(directory) == proton:
                skipped.update({"proton", "compatibilitytool.vdf", "frontier-ngx", "dist.lock"})
            return skipped

        shutil.copytree(proton, out, symlinks=True, dirs_exist_ok=True, ignore=ignore)
        out.chmod(0o700)
        (out / "proton").write_text(source.replace(OLD, NEW))
        (out / "proton").chmod(0o755)
        ngx = out / "frontier-ngx"
        ngx.mkdir()
        for name, data in payload.items():
            (ngx / name).write_bytes(data)
        # Steam Runtime 4 exposes Ubuntu's original built-ins under /run/host.
        (ngx / "ngx-builtins").symlink_to("/run/host/usr/lib/x86_64-linux-gnu/nvidia/wine/ngx-builtins")
        (out / "compatibilitytool.vdf").write_text(VDF)
    except BaseException:
        shutil.rmtree(out)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("proton", "game", "modules", "out"):
        parser.add_argument("--" + option, type=Path, required=True)
    try:
        build(**vars(parser.parse_args()))
    except (ValueError, OSError) as error:
        parser.error(str(error))
