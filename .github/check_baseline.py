"""Compare committed research artifacts with the PR base, independent of checkout filters."""
import os
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args])


base = os.environ["BASE"]
changed = set(git("diff", "--no-renames", "--name-only", "-z", base, "HEAD").decode().split("\0"))

from hashlib import sha256

root = "robots/openarm/"
manifest = root + "SHA256SUMS.txt"


def checksums(ref):
    result = {}
    for line in git("show", f"{ref}:{manifest}").decode().splitlines():
        digest, name = line.split("  ", 1)
        if name in result:
            raise SystemExit(f"Duplicate checksum: {name}")
        result[name] = digest
    return result


before, after = checksums(base), checksums("HEAD")
for name in ("JimmyBot_D41/CPU_tests.csv", "JimmyBot_D41.zip", "JimmyBot_D41_T35.zip"):
    path = root + name
    data = git("show", "HEAD:" + path)
    # Git stores LFS pointers. Verify the committed object ID without downloading ZIPs.
    digest = before[name]
    matches = (f"oid sha256:{digest}".encode() in data.splitlines()
               if name.endswith(".zip") else sha256(data).hexdigest() == digest)
    if path in changed or after.get(name) != digest or not matches:
        raise SystemExit(f"Preserve {name} and its checksum. Publish new versions separately.")
print("Verified D4.1 CPU evidence and both released LFS object IDs")
