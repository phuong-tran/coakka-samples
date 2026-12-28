"""Exercise one built frontend through the actual HTTP listener of each app."""

import os
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request

from matrix import SERVERS
from smoke import LOCAL, MISSING, ROOT, create, request, server
from web.build import build


def get(base, path, *, accept="text/html", tag=None, status=200):
    headers = {"Accept": accept}
    if tag:
        headers["If-None-Match"] = tag
    try:
        result = LOCAL.open(Request(base + path, headers=headers), timeout=5)
    except HTTPError as error:
        result = error
    with result:
        assert result.status == status, (path, result.status, status)
        return result.headers, result.read()


def exercise(base, dist):
    page = (dist / "app/index.html").read_bytes()
    headers, body = get(base, "/app/")
    assert body == page and headers.get_content_type() == "text/html"
    assert headers["Cache-Control"] == "no-cache" and headers["ETag"]
    assert not get(base, "/app/", tag=headers["ETag"], status=304)[1]

    for ext, mime in (("css", "text/css"), ("js", "text/javascript")):
        source = (ROOT / f"web/customers.{ext}").read_bytes()
        digest = sha256(source).hexdigest()[:16]
        path = f"/assets/customers.{digest}.{ext}"
        assert path.encode() in page
        headers, asset = get(base, path, accept="*/*")
        assert asset == source and headers.get_content_type() == mime
        assert headers["Cache-Control"] == "public, max-age=31536000, immutable"
        assert headers["ETag"]
        assert not get(base, path, tag=headers["ETag"], status=304)[1]

    customer, location = create(base, "Cà phê 🍵")
    assert get(base, "/app" + location)[1] == page
    request(base, "GET", location, 200, expected=customer)
    request(base, "DELETE", location, 204)
    # The browser can still open the bookmarked page after the API record is gone.
    assert get(base, "/app" + location)[1] == page
    request(base, "GET", location, 404, expected={"error": "customer_not_found"})
    for path in ("/assets/missing.js", "/customers/unknown/more", "/api/missing"):
        assert get(base, path, status=404)[1] != page
    assert get(base, "/app" + MISSING, accept="application/json", status=404)[1] != page


if __name__ == "__main__":
    build()
    dist = ROOT / "web/dist"
    os.environ["CUSTOMER_WEB"] = str(dist)
    with TemporaryDirectory(dir=os.getenv("COAKKA_SAMPLE_WORK_ROOT", ROOT)) as work:
        for name in sys.argv[1:] or SERVERS:
            with server(SERVERS[name], Path(work)) as base:
                exercise(base, dist)
            print("PASS", name, "SPA, assets, ETags, CRUD, fallback isolation, stop")
