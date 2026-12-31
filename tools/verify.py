"""Check a directory of release downloads against the static theme index.

Pair this with the ScenePack CLI for format, privacy and media review.
"""
import argparse
import hashlib
import json
from pathlib import Path
from build import WEB, check


def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('folder', type=Path)
    args = cli.parse_args()
    entries = json.loads((WEB / 'catalog.json').read_text(encoding='utf-8'))['themes']
    check(entries)
    count=0
    for theme in entries:
        for pack in [theme['download'], *theme['alternatives']]:
            path=args.folder/pack['file']
            if path.is_symlink() or not path.is_file():
                raise SystemExit(f'Missing local package: {path.name}')
            if path.stat().st_size!=pack['bytes'] or digest(path)!=pack['sha256']:
                raise SystemExit(f'File mismatch: {path.name}')
            print(f'{pack["sha256"]}  {path.name}')
            count+=1
    print(f'OK · {count} files')


if __name__=='__main__':
    main()
