"""Verify R4 against the CAD report, then package the upgrade, print set and project."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/r4'
DEST = ROOT / 'dist'
ASSEMBLY = OUT / 'IPX896HV_2DOF_R4_assembly.step'
PROJECT_FILES = (
    '.gitattributes', '.gitignore', 'README.md', 'CHANGELOG.md', 'BOM.csv',
    'parameters.json', 'parameters_r3.json', 'parameters_r4.json', 'requirements.txt',
    'LICENSE', 'NOTICE.txt', 'source_manifest.json',
)
PROJECT_DIRS = ('docs', 'firmware', 'output', 'reference', 'scripts', 'upstream')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def include(path):
    return (path.is_file() and '__pycache__' not in path.parts
            and not path.name.startswith('DEBUG_')
            and path.name not in {'inspect_source.py', '.DS_Store'}
            and path.suffix not in {'.log', '.pyc', '.pyo'})


def verify():
    build_file = OUT / 'validation/build.json'
    build = json.loads(build_file.read_text())
    checked = json.loads((OUT / 'validation/r4_checks.json').read_text())
    if checked['revision'] != 'R4' or checked['passed'] is not True or checked['failures']:
        raise RuntimeError('R4 validation must pass before packaging')
    hashes = checked['validated_inputs_sha256']
    required = set(build['source_sha256']) | set(build['exports_sha256'])
    required.update({'scripts/validate_r4.py', build_file.relative_to(ROOT).as_posix()})
    if required != set(hashes):
        raise RuntimeError('Validation report does not cover the full build')
    for rel, expected in hashes.items():
        if digest(ROOT / rel) != expected:
            raise RuntimeError(f'Stale R4 validation for {rel}')
    inventory = build['inventory']
    prints = {OUT / 'stl' / (name + '.stl') for name in inventory}
    changed = {p for p in prints if inventory[p.stem]['changed_from_r3']}
    if (prints != set((OUT / 'stl').glob('*.stl')) or len(prints) != 13
            or sum(item['quantity'] for item in inventory.values()) != 15
            or {p.stem.split('_')[0] for p in changed} != {'M01', 'N02', 'M03', 'M09'}
            or len(changed) != 4):
        raise RuntimeError('Unexpected print inventory')
    for p in prints | {ASSEMBLY}:
        if p.relative_to(ROOT).as_posix() not in hashes:
            raise RuntimeError(f'Unchecked export {p}')
    return prints, changed


def manifest(path, files):
    path.write_text(''.join(f'{digest(p)}  {p.relative_to(path.parent).as_posix()}\n'
                            for p in sorted(files) if p != path))


def package(name, members):
    destination = DEST / (name + '.zip')
    entries = {f'{name}/{rel}': source for rel, source in members.items()}
    with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for key in sorted(entries):
            archive.write(entries[key], key)
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() is not None or archive.namelist() != sorted(entries):
            raise RuntimeError(f'Archive integrity error in {destination}')
        for key, p in entries.items():
            if hashlib.sha256(archive.read(key)).hexdigest() != digest(p):
                raise RuntimeError(f'Archived file differs from source {key}')
    print(f'{destination.name}  {len(entries)} files  SHA256 {digest(destination)}')


def main():
    prints, changed = verify()
    common = {p.name: p for p in [OUT / 'R4_assembly_guide.pdf', OUT / 'BOM_R4.csv',
                                  ROOT / 'LICENSE', ROOT / 'NOTICE.txt']}
    for p in common.values():
        if not p.is_file():
            raise FileNotFoundError(p)
    DEST.mkdir(exist_ok=True)
    manifest(OUT / 'SHA256SUMS.txt', (p for p in OUT.rglob('*') if include(p)))
    files = {ROOT / name for name in PROJECT_FILES}
    for folder in PROJECT_DIRS:
        files.update(p for p in (ROOT / folder).rglob('*') if include(p))
    delivery = ROOT / 'DELIVERY_SHA256SUMS.txt'
    manifest(delivery, files)
    files.add(delivery)
    package('R4_upgrade_from_R3', {**common, **{f'stl/{p.name}': p for p in changed}})
    package('R4_print_pack', {**common, ASSEMBLY.name: ASSEMBLY,
                              **{f'stl/{p.name}': p for p in prints}})
    package('IPX896HV_2DOF_R4', {p.relative_to(ROOT).as_posix(): p for p in files})


if __name__ == '__main__':
    main()
