"""Generate two locally modified Wine translation units for the launcher test."""
import argparse
import hashlib
from pathlib import Path

CORE = Path("dlls/win32u/window.c")
X11 = Path("dlls/winex11.drv/window.c")
PINS = {
    CORE: "5781ee4fe98a7470be67f89a76aa5bdf1a0724cea0a3113ec97c68b191fb9e13",
    X11: "8af6af638605637de7e168487666bc9629d01751a37d3d3e39b871b617769060",
}

MATCH = r'''static BOOL frontier_launcher_frame( HWND hwnd, DWORD style )
{
    const DWORD required = WS_CAPTION | WS_THICKFRAME | WS_MAXIMIZEBOX | WS_MINIMIZEBOX;
    const WCHAR *path, *base;
    const char *enabled;
    WCHAR buf[64];
    UNICODE_STRING name = { 0, sizeof(buf), buf };

    if ((style & required) != required || (style & (WS_CHILD | WS_MINIMIZE))) return FALSE;
    enabled = getenv( "EVE_FRONTIER_MANAGED_FRAME" );
    if (!enabled || strcmp( enabled, "1" )) return FALSE;
    path = NtCurrentTeb()->Peb->ProcessParameters->ImagePathName.Buffer;
    if (!path || !(base = wcsrchr( path, '\\' )) || wcscmp( base + 1, u"EVE Frontier.exe" )) return FALSE;
    return NtUserGetClassName( hwnd, FALSE, &name ) && !wcscmp( buf, u"Chrome_WidgetWin_1" );
}

'''

VISIBLE = "static RECT get_visible_rect( HWND hwnd,"
RESIZE = "static inline BOOL is_window_resizable( struct x11drv_win_data *data, DWORD style )"
PRESENT = "    if (get_present_rect( hwnd, &rect, get_thread_dpi() )) return rect;\n"
SIZABLE = "    if (data->is_resizable) return TRUE;\n"
DECOR = "    if (EqualRect( &data->rects.window, &data->rects.visible )) return 0;\n"


def insert(source, anchor, addition, *, before=False):
    if source.count(anchor) != 1:
        raise ValueError(f"Expected one occurrence of {anchor!r}")
    return source.replace(anchor, addition + anchor if before else anchor + addition)


def change(path, source):
    if path == CORE:
        source = insert(source, VISIBLE, MATCH, before=True)
        return insert(source, PRESENT, """    /* Electron draws its own frame inside the client rectangle. */
    if (!shaped && !IsRectEmpty( &rects->client ) && frontier_launcher_frame( hwnd, style ))
        return rects->client;
""")
    if path != X11:
        raise ValueError("Unexpected source file")
    source = insert(source, RESIZE, MATCH, before=True)
    source = insert(source, SIZABLE, """    /* Keep the resize hint while the WM processes a maximize request. */
    if ((style & WS_MAXIMIZE) && EqualRect( &data->rects.visible, &data->rects.client ) &&
        frontier_launcher_frame( data->hwnd, style )) return TRUE;
""")
    return insert(source, DECOR, """    if (EqualRect( &data->rects.visible, &data->rects.client ) &&
        frontier_launcher_frame( data->hwnd, style )) return 0;
""")


def prepare(root, output):
    files = {}
    for path, digest in PINS.items():
        data = (root / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported Wine source in {path}")
        files[path] = change(path, data.decode("utf-8"))
    output.mkdir()
    for path, text in files.items():
        target = output / path
        target.parent.mkdir(parents=True)
        target.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wine", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        prepare(args.wine, args.out)
    except (OSError, ValueError) as error:
        parser.error(str(error))
