"""Review one saved HTTPS response. Never print input values."""
import argparse
import json
import re
import sys
from collections import defaultdict


def review(raw, sensitive=False):
    lines = raw.replace("\r\n", "\n").strip().split("\n")
    if not re.fullmatch(r"HTTP/\d+(?:\.\d+)? 2\d\d(?: .*)?", lines[0]):
        raise ValueError
    headers = defaultdict(list)
    for line in lines[1:]:
        key, sep, value = line.partition(":")
        if not sep or not re.fullmatch(r"[a-zA-Z0-9_-]+", key):
            raise ValueError
        headers[key.lower()].append(value.strip().lower())
    rows = []

    def check(name, observed, advice):
        rows.append(dict(control=name, status="observed" if observed else "review",
                         action="" if observed else advice))

    def single(key):
        values = headers[key]
        return values[0] if len(values) == 1 else ""

    mime = single("content-type").split(";")[0].strip()
    if not mime or "/" not in mime:
        raise ValueError
    sts = single("strict-transport-security").split(";")
    ages = [s.strip() for s in sts if s.strip().startswith("max-age")]
    check("HSTS positive lifetime", len(ages) == 1 and
          re.fullmatch(r"max-age\s*=\s*0*[1-9][0-9]*", ages[0]),
          "Confirm HTTPS readiness and stage a positive max-age before expanding scope.")
    check("MIME sniffing", single("x-content-type-options") == "nosniff",
          "Verify MIME types and set X-Content-Type-Options to nosniff.")
    if mime in ("text/html", "application/xhtml+xml"):
        policy = single("content-security-policy")
        directives = [d.split() for d in policy.split(";") if d.strip()]
        check("Enforced CSP script or default directive",
              any(d[0] in ("script-src", "default-src") and len(d) > 1 for d in directives),
              "Test a restrictive policy in report-only mode, then enforce it.")
        frame = next((d[1:] for d in directives if d[0] == "frame-ancestors"), None)
        check("Restricted framing", frame in (["'none'"], ["'self'"]) if frame is not None
              else single("x-frame-options") in ("deny", "sameorigin"),
              "Confirm intended embedding partners and set CSP frame-ancestors accordingly.")
        check("Explicit referrer policy", single("referrer-policy") in
              ("strict-origin-when-cross-origin", "no-referrer", "same-origin", "strict-origin"),
              "Review referrer requirements and browser defaults before choosing a policy.")
    if sensitive:
        check("Sensitive response storage",
              "no-store" in [v.strip() for v in ",".join(headers["cache-control"]).split(",")],
              "Use Cache-Control no-store for sensitive data and verify CDN behavior.")
    for i, cookie in enumerate(headers["set-cookie"], 1):
        pair, *parts = cookie.split(";")
        if "=" not in pair or not pair.split("=")[0].strip():
            raise ValueError
        attrs = {part.strip() for part in parts}
        label = f"Cookie {i} "
        check(label + "Secure", "secure" in attrs, "Limit delivery to HTTPS with Secure.")
        check(label + "HttpOnly", "httponly" in attrs,
              "Use HttpOnly for session cookies. Document any required script access.")
        check(label + "SameSite", bool(attrs & {"samesite=lax", "samesite=strict"}) or
              ("samesite=none" in attrs and "secure" in attrs),
              "Choose SameSite for the login flow. None requires Secure.")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensitive", action="store_true", help="expect no-store")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError
        rows = review(raw.decode("latin1"), args.sensitive)
    except ValueError:
        parser.error("Expected one HTTPS 2xx header block with status and Content-Type, up to 64 KiB.")
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            print(row["status"].upper(), row["control"], row["action"])
    return int(any(row["status"] == "review" for row in rows))


if __name__ == "__main__":
    sys.exit(main())
