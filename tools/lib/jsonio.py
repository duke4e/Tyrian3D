"""JSON read and written one way for the tools: UTF-8, LF, written to a temporary file and moved over the old one (a
tool that fails half way leaves the old file whole), and laid out so a diff shows what changed (the project review,
2026-12-03: episode 7's levels were one 192 KB line each).

    from jsonio import load, save, save_level
"""
import json
import os
import tempfile


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def _write(path, text):
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=d, prefix='.' + os.path.basename(path) + '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def save(path, obj, indent=1):
    """obj as JSON, indented (indent None: one line)."""
    _write(path, json.dumps(obj, indent=indent, ensure_ascii=False) + '\n')


def _line(v):
    return json.dumps(v, ensure_ascii=False)


def level_text(level):
    """A level as text: one key a line; its maps a row a line, its events and placements one a line."""
    parts = []
    for k, v in level.items():
        if k == 'maps' and isinstance(v, list):
            maps = ',\n  '.join('[\n   ' + ',\n   '.join(_line(r) for r in m) + '\n  ]' for m in v)
            parts.append(f' {_line(k)}: [\n  {maps}\n ]' if v else f' {_line(k)}: []')
        elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            parts.append(f' {_line(k)}: [\n  ' + ',\n  '.join(_line(x) for x in v) + '\n ]')
        else:
            parts.append(f' {_line(k)}: {_line(v)}')
    return '{\n' + ',\n'.join(parts) + '\n}\n'


def save_level(path, level):
    """An episode 7 level (data/gbc/episode7/levels/*.json), laid out by level_text."""
    text = level_text(level)
    assert json.loads(text) == level
    _write(path, text)
