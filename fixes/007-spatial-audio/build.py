"""Build a standalone Frontier spatial audio runner from 005 and a local SLR archive."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ARCHIVE = "d43555b50bf333244bd3c637287301a86703f8f8591d6e9dc37323be9bb1e34b"
BASE = {
    "proton": "0eea8cfcb22388262237a6d13a2c6d29abe0bb53d472442d533ad40a26497c0f",
    "version": "296e4f09c7c5163152c0d1bbc8ff3ac82ec147f4260dec2d8a36660d8fe76e3e",
    "toolmanifest.vdf": "bb81d44a687cc6f4ea7ae05fa9f0502f35c48e462051809dce3b2a58492e3498",
    "files/lib/wine/vkd3d-proton/x86_64-windows/d3d12.dll":
        "4f2cdb1c2d596c089178b654bda1bb5e2fc175be62f0947733a7575fff100566",
    "files/lib/wine/vkd3d-proton/x86_64-windows/d3d12core.dll":
        "3dd92664a0e3e7e396c2e810fc8570da009ce41ba097fd2d10e2e5292fbdc068",
    "files/lib/wine/dxvk/x86_64-windows/dxgi.dll":
        "e1093c020bde1ef5392ef326fd7d3d44a544d226a3296e25fcee927252071b29",
    "frontier-ngx/nvngx_dlss.dll": "d00b5b0ab29c3ca101b70c3a5ecb3a01b7ef33766a3383a28a18623083e6123e",
    "frontier-ngx/nvngx_dlssg.dll": "8d59d49b36410dd6b62fef2503a5871d347415bd85d943fa0848563a95dd50c7",
}
PARTS = (
    "files/bin", "files/share/wine", "files/share/default_pfx",
    "files/lib/wine/i386-unix", "files/lib/wine/i386-windows",
    "files/lib/wine/x86_64-unix", "files/lib/wine/x86_64-windows",
    "files/lib/x86_64-linux-gnu/libphonon.so",
)
SETTINGS = 'user_settings = {"WINE_SPATIAL_SOUND": "1", "WINE_AUDIO_DRIVER": "pulse"}\n'
VDF = """"compatibilitytools"
{
    "compat_tools"
    {
        "frontier-007-spatial"
        {
            "install_path" "."
            "display_name" "Frontier 007 Spatial Audio"
            "from_oslist" "windows"
            "to_oslist" "linux"
        }
    }
}
"""


def check(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular file: {path}")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected SHA-256: {path}")


def build(base, game, archive, out):
    if out.exists() or out.is_symlink() or any(
        out.resolve().is_relative_to(p.resolve()) for p in (base, game, archive)
    ):
        raise ValueError("Choose a fresh output outside all inputs")
    base = base.resolve(strict=True)
    if not re.search(r"^build = 3797278$", (game / "start.ini").read_text(), re.M):
        raise ValueError("Expected Stillness 3797278")
    for name, digest in BASE.items():
        check(base / name, digest)
    for name in PARTS:
        parent = (base / name).parent
        if parent.resolve(strict=True) != parent or not parent.is_dir():
            raise ValueError(f"Expected ordinary directory: {parent}")
    if archive.is_symlink() or not archive.is_file():
        raise ValueError("Expected a local SLR archive")

    skip = set(PARTS) | {"user_settings.py", "compatibilitytool.vdf", "dist.lock", "LICENSE.cachyos"}

    def ignore(directory, names):
        relative = Path(directory).relative_to(base)
        return {n for n in names if n == "__pycache__" or str(relative / n) in skip}

    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp = Path(tmp)
        bundle = tmp / "slr.tar.xz"
        shutil.copyfile(archive, bundle)
        check(bundle, ARCHIVE)
        src = tmp / "source"
        src.mkdir()
        subprocess.run(
            ["tar", "-xJf", str(bundle), "-C", str(src), "--strip-components=1"],
            check=True, env={"PATH": os.defpath},
        )
        out.mkdir(mode=0o700)
        try:
            shutil.copytree(base, out, ignore=ignore, symlinks=True, dirs_exist_ok=True)
            out.chmod(0o700)
            for name in PARTS:
                path = src / name
                if path.is_dir():
                    shutil.copytree(path, out / name, symlinks=True)
                else:
                    shutil.copy2(path, out / name)
            shutil.copy2(src / "LICENSE", out / "LICENSE.cachyos")
            (out / "user_settings.py").write_text(SETTINGS)
            (out / "compatibilitytool.vdf").write_text(VDF)
        except BaseException:
            shutil.rmtree(out)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("base", "game", "archive", "out"):
        parser.add_argument("--" + option, type=Path, required=True)
    try:
        build(**vars(parser.parse_args()))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
