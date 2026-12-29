from pathlib import Path
import secrets
import sys
if '--validation' in sys.argv:
    Path('.tools').mkdir(exist_ok=True)
with Path(".tools/validation.env" if "--validation" in sys.argv else ".env").open("x") as f:
    for line in Path(".env.example").read_text().splitlines():
        print(line.replace("REPLACE", secrets.token_hex(32)), file=f)
