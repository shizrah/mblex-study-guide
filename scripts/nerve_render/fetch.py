"""Download the pinned Z-Anatomy Blender template and check its SHA-256, then unzip it."""
import hashlib, os, urllib.request, zipfile
URL = "https://raw.githubusercontent.com/Z-Anatomy/Models-of-human-anatomy/master/Z-Anatomy.zip"
SHA = "e029688545627bd0214b269e1063143abb580aad72b2c2445d6d8a9a0d9da736"
if not os.path.exists("Z-Anatomy.zip"):
    urllib.request.urlretrieve(URL, "Z-Anatomy.zip")
if hashlib.sha256(open("Z-Anatomy.zip", "rb").read()).hexdigest() != SHA:
    raise SystemExit("checksum mismatch: the upstream template changed; check its licence and names before updating SHA")
zipfile.ZipFile("Z-Anatomy.zip").extractall(".")
print("Z-Anatomy/Startup.blend ready")
