import hashlib
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MANIFEST = Path("org.nekoweb.septabee.Septabee.yaml")
METAINFO = Path("meta/org.nekoweb.septabee.Septabee.metainfo.xml")

BASE_URL = (
    "https://downloads.septabee.com/"
    "SEPTABEE_DOWNLOADS/septabee_linux_B_T{}_offline.7z"
)

manifest = MANIFEST.read_text()

match = re.search(r"septabee_linux_B_T(\d+)_offline\.7z", manifest)

if not match:
    sys.exit("no current version")

current = int(match.group(1))
latest = current
latest_hash = None

print(f"Current version: T{current}")

for version in range(current + 1, current + 11):
    url = BASE_URL.format(version)
    print(f"Checking T{version}: {url}")

    request = Request(
        url,
        headers={"User-Agent": "Tomate0613/septabee-flatpak"}
    )

    try:
        with urlopen(request, timeout=120) as response:
            if response.status != 200:
                raise RuntimeError(
                    f"Unexpected HTTP status: {response.status}"
                )

            sha256 = hashlib.sha256()
            header = response.read(6)

            if header != b"7z\xbc\xaf\x27\x1c":
                raise RuntimeError("file is not a 7z")

            sha256.update(header)

            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                sha256.update(chunk)

            latest = version
            latest_hash = sha256.hexdigest()

            print(f"Found T{version}: {latest_hash}")

    except HTTPError as error:
        if error.code == 404:
            print(f"T{version} does not exist")
            break

        raise RuntimeError(
            f"HTTP error checking T{version}: {error}"
        )

else:
    sys.exit("???")

if latest == current:
    print("Up to date")
    sys.exit(0)

print(f"Updating T{current} -> T{latest}")

manifest = re.sub(
    r"septabee_linux_B_T\d+_offline\.7z",
    f"septabee_linux_B_T{latest}_offline.7z",
    manifest
)

manifest = re.sub(
    r"sha256: [a-fA-F0-9]{64}",
    f"sha256: {latest_hash}",
    manifest
)

MANIFEST.write_text(manifest)

metainfo = METAINFO.read_text()

new_version = f"0.0.{latest}"
release_date = datetime.now(UTC).date().isoformat()

metainfo, replacements = re.subn(
    r'(<release\s+version=")[^"]+("\s+date=")[^"]+(")',
    rf'\g<1>{new_version}\g<2>{release_date}\g<3>',
    metainfo,
    count=1
)

if replacements != 1:
    sys.exit("oops")

METAINFO.write_text(metainfo)

print(f"Updated to {new_version}")
print(f"Hash: {latest_hash}")
