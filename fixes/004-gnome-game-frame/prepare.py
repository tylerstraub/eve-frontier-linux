"""Generate a separate Wine X11 source file for the opt-in game frame."""
import argparse
import hashlib
from pathlib import Path

X11 = Path("dlls/winex11.drv/window.c")
PINS = {
    "8af6af638605637de7e168487666bc9629d01751a37d3d3e39b871b617769060",  # stock
    "e97542ae69242bb4bc7028df56630002e3b7a3169190edc8a770aeeed20624dd",  # 002
}
STYLE = "static unsigned long get_mwm_decorations_for_style( DWORD style, DWORD ex_style )"
GUARD = 'if (X11DRV_HasWindowManager( "Mutter" )) return 0;'
MATCH = r'''static BOOL frontier_game_frame( DWORD style )
{
    const WCHAR *path, *base;
    const char *enabled;

    if ((style & WS_CAPTION) != WS_CAPTION || (style & WS_CHILD)) return FALSE;
    enabled = getenv( "EVE_FRONTIER_GNOME_FRAME" );
    if (!enabled || strcmp( enabled, "1" )) return FALSE;
    path = NtCurrentTeb()->Peb->ProcessParameters->ImagePathName.Buffer;
    return path && (base = wcsrchr( path, '\\' )) && !wcscmp( base + 1, u"exefile.exe" );
}

'''


def change(source):
    if source.count(STYLE) != 1 or source.count(GUARD) != 1:
        raise ValueError("Unexpected Wine decoration logic")
    return source.replace(STYLE, MATCH + STYLE).replace(
        GUARD, 'if (X11DRV_HasWindowManager( "Mutter" ) && !frontier_game_frame( style )) return 0;'
    )


def prepare(root, output):
    data = (root / X11).read_bytes()
    if hashlib.sha256(data).hexdigest() not in PINS:
        raise ValueError("Expected the pinned stock or 002 X11 source")
    result = change(data.decode("utf-8"))
    output.mkdir()
    target = output / X11
    target.parent.mkdir(parents=True)
    target.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wine", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    prepare(args.wine, args.out)
