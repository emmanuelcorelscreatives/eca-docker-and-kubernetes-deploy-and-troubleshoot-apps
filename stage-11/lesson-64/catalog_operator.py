import json, ssl, time, urllib.error, urllib.request
from pathlib import Path

TOKEN = Path("/var/run/secrets/kubernetes.io/serviceaccount/token").read_text().strip()
NS = Path("/var/run/secrets/kubernetes.io/serviceaccount/namespace").read_text().strip()
HOST = "https://kubernetes.default.svc"
CTX = ssl.create_default_context(cafile="/var/run/secrets/kubernetes.io/serviceaccount/ca.crt")

def request(method, path, body=None, content_type="application/json"):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(HOST + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOKEN)
    if body is not None:
        req.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=20) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode()
        try:
            parsed = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            parsed = {"message": raw}
        return exc.code, parsed

def deployment_body(name, image, replicas):
    labels = {"app": name, "managed-by": "catalog-operator"}
    return {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": name, "namespace": NS, "labels": labels},
        "spec": {
            "replicas": replicas,
            "selector": {"matchLabels": {"app": name}},
            "template": {
                "metadata": {"labels": {"app": name}},
                "spec": {
                    "containers": [{
                        "name": "catalog-api",
                        "image": image,
                        "imagePullPolicy": "IfNotPresent",
                        "ports": [{"containerPort": 8080}],
                    }]
                },
            },
        },
    }

def reconcile():
    code, listing = request("GET", f"/apis/academy.emmanuelcorels.com/v1/namespaces/{NS}/catalogapps")
    if code != 200:
        print(f"list catalogapps failed: {code} {listing.get('message')}", flush=True)
        return
    for item in listing.get("items", []):
        name = item["metadata"]["name"]
        image = item["spec"]["image"]
        replicas = int(item["spec"]["replicas"])
        dep_name = f"catalogapp-{name}"
        code, current = request("GET", f"/apis/apps/v1/namespaces/{NS}/deployments/{dep_name}")
        if code == 404:
            code, created = request("POST", f"/apis/apps/v1/namespaces/{NS}/deployments", deployment_body(dep_name, image, replicas))
            print(f"created deployment {dep_name} replicas {replicas} image {image} status {code}", flush=True)
        elif code == 200:
            spec = current["spec"]
            container = spec["template"]["spec"]["containers"][0]
            if spec.get("replicas") != replicas or container.get("image") != image:
                patch = {"spec": {"replicas": replicas, "template": {"spec": {"containers": [{"name": "catalog-api", "image": image}]}}}}
                code, _ = request("PATCH", f"/apis/apps/v1/namespaces/{NS}/deployments/{dep_name}", patch, "application/strategic-merge-patch+json")
                print(f"updated deployment {dep_name} replicas {replicas} image {image} status {code}", flush=True)
        code, dep = request("GET", f"/apis/apps/v1/namespaces/{NS}/deployments/{dep_name}")
        observed = 0
        if code == 200:
            observed = int(dep.get("status", {}).get("readyReplicas") or 0)
        previous = item.get("status", {}).get("observedReplicas")
        if previous != observed:
            code, _ = request("PATCH", f"/apis/academy.emmanuelcorels.com/v1/namespaces/{NS}/catalogapps/{name}/status", {"status": {"observedReplicas": observed}}, "application/merge-patch+json")
            print(f"status {name} observedReplicas {observed} status {code}", flush=True)

print("catalog-operator watching catalogapps in", NS, flush=True)
while True:
    reconcile()
    time.sleep(2)
