import os, subprocess, sys

target = os.environ["TARGETARCH"]
arches = {"amd64": "x86_64", "arm64": "aarch64"}
arch = arches[target]
print(f"Target: {os.environ['TARGETOS']}/{target}", flush=True)
print(f"Build machine: {os.uname().machine}", flush=True)

cmd = [
    sys.executable, "-m", "pip", "install",
    "--no-cache-dir", "--target", "/packages",
    "--platform", "manylinux2014_" + arch,
    "--platform", "manylinux_2_17_" + arch,
    "--python-version", "3.12",
    "--implementation", "cp",
    "--abi", "cp312",
    "--only-binary=:all:",
    "--root-user-action=ignore",
    "-r", "requirements.txt",
]
subprocess.run(cmd, check=True)
