import io, json, sys, tarfile

with tarfile.open(sys.argv[1]) as outer:
    def read(digest):
        return outer.extractfile("blobs/" + digest.replace(":", "/")).read()
    def load(digest):
        return json.loads(read(digest))

    root = json.load(outer.extractfile("index.json"))
    index = load(root["manifests"][0]["digest"])
    for desc in index["manifests"]:
        p = desc["platform"]
        if p["os"] == "unknown":
            print("attestation manifest (provenance), not a runnable platform")
            continue
        manifest = load(desc["digest"])
        config = load(manifest["config"]["digest"])
        print(f"Platform: {config['os']}/{config['architecture']}  User: {config['config']['User']}")
        files = {}
        for layer in manifest["layers"]:
            with tarfile.open(fileobj=io.BytesIO(read(layer["digest"]))) as lt:
                for m in lt:
                    if m.isfile() and (m.name == "usr/local/bin/python3.12" or (m.name.startswith("opt/packages/markupsafe/") and m.name.endswith(".so"))):
                        header = lt.extractfile(m).read(20)
                        machine = int.from_bytes(header[18:20], "little")
                        arch = {62: "x86-64", 183: "AArch64"}.get(machine, str(machine))
                        print(f"  /{m.name}: {arch}")
