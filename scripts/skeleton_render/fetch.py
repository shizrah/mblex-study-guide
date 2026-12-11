"""Download the pinned BodyParts3D STL meshes into ./stl and check each SHA-256."""
import hashlib, json, os, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs("stl", exist_ok=True)
for i in json.load(open(os.path.join(here, "inputs.json"))):
    path = os.path.join("stl", i["file"])
    if not os.path.exists(path):
        urllib.request.urlretrieve(i["url"], path)
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != i["sha256"]:
        raise SystemExit(f"checksum mismatch: {i['file']}")
print("all meshes present and verified")
