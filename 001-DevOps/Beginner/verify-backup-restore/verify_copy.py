"""Compare two exercise directories by paths, types and full file contents."""
import argparse
from pathlib import Path


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Use a real directory, not a symlink or file.')
    records = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError('Symlinks are outside this exercise format.')
        kind = 'directory' if path.is_dir() else 'file' if path.is_file() else None
        if kind is None:
            raise ValueError('Only regular files and directories are supported.')
        records[path.relative_to(root).as_posix()] = kind
    return records


def same_contents(left, right):
    with left.open('rb') as a, right.open('rb') as b:
        while True:
            first, second = a.read(32768), b.read(32768)
            if first != second:
                return False
            if not first:
                return True


def verify(expected, actual):
    left, right = inventory(expected), inventory(actual)
    if left != right:
        return 1, 'MISMATCH: file paths or entry types differ.'
    for name, kind in left.items():
        if kind == 'file' and not same_contents(expected / name, actual / name):
            return 1, f'MISMATCH: file content differs: {name}'
    count = sum(kind == 'file' for kind in left.values())
    if not count:
        return 2, 'INVALID INPUT: the reference contains no regular files.'
    return 0, f'MATCH: {count} files have the same paths and contents.'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('expected', type=Path)
    parser.add_argument('actual', type=Path)
    args = parser.parse_args()
    try:
        code, message = verify(args.expected, args.actual)
    except (OSError, ValueError) as error:
        code, message = 2, f'INVALID INPUT: {error}'
    print(message)
    raise SystemExit(code)
