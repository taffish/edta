"""Build-only packaging: retain notices, create launchers and trim development files."""
import hashlib
import json
from pathlib import Path
import shutil

prefix = Path('/opt/edta')
record_root = Path('/usr/local/share/taffish/edta')
license_root = Path('/usr/share/licenses/edta-dependencies')
license_root.mkdir(parents=True, exist_ok=True)
packages = []
for manifest in sorted((prefix / 'conda-meta').glob('*.json')):
    metadata = json.loads(manifest.read_text())
    packages.append(metadata)
    extracted = Path(metadata['link']['source'])
    destination = license_root / manifest.stem
    destination.mkdir()
    for name in ('licenses', 'about.json', 'recipe'):
        source = extracted / 'info' / name
        if source.is_dir():
            shutil.copytree(source, destination / name, symlinks=True)
        elif source.is_file():
            shutil.copy2(source, destination / name)
    for file in metadata.get('files', []):
        source = prefix / file
        if ('license' in source.name.lower() or 'copyright' in source.name.lower()) and source.is_file():
            destination_file = destination / 'payload-notices' / file
            destination_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination_file)

(record_root / 'packages.json').write_text(json.dumps([
    {key: p.get(key) for key in ('name', 'version', 'build', 'url', 'sha256', 'license')}
    for p in packages
], indent=2) + '\n')

# R metadata pulls these build tools in. EDTA runs precompiled tools/R modules;
# this image is a runtime, not an R/Python extension development environment.
development = {
    'sysroot_linux-64', 'kernel-headers_linux-64', 'gcc_impl_linux-64',
    'gcc_linux-64', 'gxx_impl_linux-64', 'gxx_linux-64',
    'gfortran_impl_linux-64', 'gfortran_linux-64',
    'libgcc-devel_linux-64', 'libstdcxx-devel_linux-64',
    'binutils_impl_linux-64', 'binutils_linux-64',
}
removed = []
for package in packages:
    if package['name'] not in development:
        continue
    for file in package.get('files', []):
        if Path(file).is_absolute() or '..' in Path(file).parts:
            raise RuntimeError(f'Invalid installed path: {file}')
        target = prefix / file
        if target.is_symlink() or target.is_file():
            if 'license' in file.lower() or 'copyright' in file.lower():
                continue
            removed.append(file)
            target.unlink()
for target in prefix.rglob('*.a'):
    if target.is_file() and not target.is_symlink():
        removed.append(str(target.relative_to(prefix)))
        target.unlink()
(record_root / 'removed-development-files.json').write_text(json.dumps(sorted(removed), indent=2) + '\n')

launchers = {
    'EDTA.pl': ('perl', '/opt/EDTA/EDTA.pl'),
    'EDTA_raw.pl': ('perl', '/opt/EDTA/EDTA_raw.pl'),
    'EDTA_processK.pl': ('perl', '/opt/EDTA/EDTA_processK.pl'),
    'panEDTA.sh': ('bash', '/opt/EDTA/panEDTA.sh'),
    'lib-test.py': ('python3', '/opt/EDTA/lib-test.py'),
    'TE_sankey_plotter.py': ('python3', '/opt/EDTA/bin/TE_sankey_plotter.py'),
}
for name, (interpreter, script) in launchers.items():
    launcher = Path('/usr/local/bin') / name
    launcher.write_text(f'#!/bin/sh\nexec {interpreter} {script} "$@"\n')
    launcher.chmod(0o755)

# Fixed bundled resources are shared through the image, not installed per user.
# Preserve all upstream resource bytes, including non-default model formats.
resources = [Path('/opt/EDTA/database'), prefix / 'lib/tir-learner4/cnn0912',
             prefix / 'lib/tir-learner4/JointRefLib',
             prefix / 'lib/python3.12/site-packages/TEsorter/database',
             prefix / 'lib/python3.12/site-packages/AnnoSINE/Dfam_hmm',
             prefix / 'lib/python3.12/site-packages/AnnoSINE/Family_Seq']
inventory = []
for root in resources:
    if not root.is_dir():
        raise RuntimeError(f'Missing bundled resource directory: {root}')
    for file in sorted(root.rglob('*')):
        if file.is_file():
            inventory.append({'path': str(file), 'bytes': file.stat().st_size,
                              'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
(record_root / 'bundled-resources.json').write_text(json.dumps(inventory, indent=2) + '\n')
print(f'EDTA packaging: {len(packages)} packages; {len(inventory)} resource files; {len(removed)} development files removed')
