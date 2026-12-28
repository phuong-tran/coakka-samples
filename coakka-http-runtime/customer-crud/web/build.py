"""Build the two public directories with the Python standard library."""

from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build():
    app = ROOT / "dist/app"
    assets = ROOT / "dist/assets"
    for directory in (app, assets):
        directory.mkdir(parents=True, exist_ok=True)

    # Publish the index last. Keep older hashes available for tabs still open.
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for extension in ("css", "js"):
        data = (ROOT / f"customers.{extension}").read_bytes()
        digest = sha256(data).hexdigest()[:16]
        name = f"customers.{digest}.{extension}"
        (assets / name).write_bytes(data)
        html = html.replace(f"/assets/customers.{extension}", f"/assets/{name}")
    (app / "index.html").write_text(html, encoding="utf-8")
    print("Built", app.parent)


if __name__ == "__main__":
    build()
