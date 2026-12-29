"""Scan prospective repository files, excluding ignored local data."""
from pathlib import Path
import shutil
import subprocess
import tempfile

root=Path.cwd()
tools=root/'.tools'
tools.mkdir(exist_ok=True)
paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z']).decode().split('\0')
with tempfile.TemporaryDirectory(dir=tools) as directory:
    for item in filter(None,paths):
        source=root/item
        if source.is_symlink() or not source.resolve().is_relative_to(root):
            raise ValueError('Review symbolic links before scanning')
        if source.name.startswith('.env') and source.name!='.env.example':
            raise ValueError('Local environment selected for publication')
        if source.is_file():
            target=Path(directory)/item
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target)
    proc=subprocess.run(['docker','run','--rm','--network','none','-v',directory+':/review:ro',
        'zricethezav/gitleaks@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f',
        'dir','/review','--verbose','--redact','--no-color','--no-banner'],capture_output=True)
    result=proc.stdout+proc.stderr
    (root/'evidence/scans/gitleaks.txt').write_bytes(result)
    print('Gitleaks exit',proc.returncode)
    raise SystemExit(proc.returncode)
