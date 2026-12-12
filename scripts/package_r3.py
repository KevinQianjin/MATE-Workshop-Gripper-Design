"""Package R3 and the retained baseline needed to reproduce its CAD."""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/r3'
DEST = ROOT / 'dist'
DEST.mkdir(exist_ok=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def include(path):
    return path.is_file() and '__pycache__' not in path.parts and not path.name.startswith('DEBUG_') and path.name != 'inspect_source.py'


report = json.loads((OUT / 'validation/r3_checks.json').read_text())
assert report['passed'] and not report['failures'], 'R3 validation has not passed'
assert report.get('validated_inputs_sha256'), 'Run the current R3 validator before packaging'
for rel, expected in report['validated_inputs_sha256'].items():
    assert digest(ROOT / rel) == expected, f'Validation is stale: {rel}'
assert (OUT / 'R3_assembly_guide.pdf').is_file(), 'Generate the R3 guide before packaging'

r3_files = sorted(p for p in OUT.rglob('*') if include(p) and p.name != 'SHA256SUMS.txt')
(OUT / 'SHA256SUMS.txt').write_text(''.join(f'{digest(p)}  {p.relative_to(OUT).as_posix()}\n' for p in r3_files))

files = [ROOT / name for name in ['README.md', 'CHANGELOG.md', 'BOM.csv', 'parameters.json', 'parameters_r3.json', 'requirements.txt', 'LICENSE', 'NOTICE.txt', 'source_manifest.json', '.gitignore', '.gitattributes']]
for name in ['docs', 'firmware', 'upstream', 'output', 'scripts', 'reference']:
    files.extend(p for p in sorted((ROOT / name).rglob('*')) if include(p))
files = sorted(set(files))
manifest = ROOT / 'DELIVERY_SHA256SUMS.txt'
manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in files))
files.append(manifest)

target = DEST / 'IPX896HV_2DOF_R3.zip'
prefix = Path('IPX896HV_2DOF_R3')
with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for p in files:
        archive.write(p, (prefix / p.relative_to(ROOT)).as_posix())
with zipfile.ZipFile(target) as archive:
    assert archive.testzip() is None, 'ZIP CRC check failed'
    for p in files:
        assert hashlib.sha256(archive.read((prefix / p.relative_to(ROOT)).as_posix())).hexdigest() == digest(p), p

for rel, name in [('IPX896HV_2DOF_R3_assembly.step', 'IPX896HV_2DOF_R3.step'), ('R3_assembly_guide.pdf', 'R3_assembly_guide.pdf')]:
    shutil.copy2(OUT / rel, DEST / name)
print(json.dumps({'archive': str(target), 'files': len(files), 'bytes': target.stat().st_size, 'sha256': digest(target)}, indent=2))
