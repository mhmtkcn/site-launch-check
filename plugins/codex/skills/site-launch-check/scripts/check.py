"""Review one saved HTTPS response. Never print input values."""
import argparse
import json
import re
import sys
from collections import defaultdict


# Each entry describes the configuration owner, change, tradeoff and acceptance test.
GUIDES = {
    "HSTS positive lifetime": (
        "HTTPS edge or web server",
        "Confirm valid TLS and renewal first. For a new rollout, start with Strict-Transport-Security: max-age=300 on HTTPS, then increase gradually.",
        "Keep existing longer policies. Avoid preload and includeSubDomains until all affected hosts are ready. Browsers cache the policy.",
        "Check the final HTTPS response for one positive max-age and verify renewal monitoring before increasing it."
    ),
    "MIME sniffing": (
        "Static file server or CDN",
        "Correct the Content-Type for scripts and stylesheets, then set X-Content-Type-Options: nosniff.",
        "Incorrectly labeled scripts or styles can stop loading.",
        "Check the header on HTML and assets, then confirm scripts and styles load without MIME errors."
    ),
    "Enforced CSP script or default directive": (
        "Application HTML response middleware",
        "Trial Content-Security-Policy-Report-Only: script-src 'self' in staging. Review console reports, authorize required sources narrowly and merge the tested directive into the enforced Content-Security-Policy.",
        "Preserve existing directives and nonce rules. Report-only does not enforce. Inline scripts and third-party widgets may break under enforcement.",
        "Exercise sign-in, checkout and widgets in staging. Confirm the final HTML has the enforced directive and no unexpected blocked resources."
    ),
    "Restricted framing": (
        "HTML response policy",
        "If embedding is unnecessary, merge frame-ancestors 'none' into the existing Content-Security-Policy header. For legitimate embeds, list only approved parent origins.",
        "Blocking frames can disable partner integrations. A custom allowlist may legitimately remain flagged.",
        "Verify the enforced header and run approved and denied embedding tests in staging."
    ),
    "Explicit referrer policy": (
        "Site response headers",
        "If compatible with privacy requirements, set Referrer-Policy: strict-origin-when-cross-origin.",
        "Keep stricter policies. Cross-origin analytics may lose path information. A missing header alone does not prove a leak.",
        "Inspect a normal outbound HTTPS navigation in staging. Confirm only the origin or less is sent and attribution still works."
    ),
    "Sensitive response storage": (
        "Private route handler and CDN cache rules",
        "Set Cache-Control: no-store on sensitive responses. Bypass shared caching for those routes and purge affected cached copies after preserving incident evidence.",
        "New directives do not evict old entries. Avoid applying this globally to public assets. Watch origin load.",
        "Confirm no-store on a fresh response, verify CDN bypass in logs and rerun with --sensitive."
    ),
    "Secure": (
        "Session cookie issuer",
        "Require HTTPS and add Secure to the relevant Set-Cookie attributes on issuance and renewal.",
        "HTTP-only development environments may need local HTTPS. Keep production transport protections enabled.",
        "Check a newly issued and refreshed cookie for Secure and confirm the session persists over HTTPS."
    ),
    "HttpOnly": (
        "Application session configuration",
        "For authentication cookies, move reads to the server and add HttpOnly. Document intentional script access for non-session cookies.",
        "Applying HttpOnly blindly can break script-readable anti-forgery cookies.",
        "Check the new session cookie flags and run sign-in, protected form and logout tests."
    ),
    "SameSite": (
        "Application cookie and identity settings",
        "Start with SameSite=Lax for ordinary sessions. For required cross-site delivery, evaluate SameSite=None with Secure and independent request forgery protection.",
        "Cross-site POST callbacks and embedded flows may fail. Browser privacy settings can still block cookies.",
        "Check the issued attributes and run all supported identity callbacks and request forgery regression tests."
    ),
}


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

    def check(name, observed, advice, prefix=""):
        guide = {}
        if not observed:
            guide = dict(zip(("where", "fix", "caution", "verify"), GUIDES[name]))
        rows.append(dict(control=prefix + name, status="observed" if observed else "review",
                         action="" if observed else advice, **guide))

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
        check("Secure", "secure" in attrs, "Limit delivery to HTTPS with Secure.", label)
        check("HttpOnly", "httponly" in attrs,
              "Use HttpOnly for session cookies. Document any required script access.", label)
        check("SameSite", bool(attrs & {"samesite=lax", "samesite=strict"}) or
              ("samesite=none" in attrs and "secure" in attrs),
              "Choose SameSite for the login flow. None requires Secure.", label)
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
            if row["status"] == "review":
                for field in ("where", "fix", "caution", "verify"):
                    print("  " + field.capitalize() + ":", row[field])
    return int(any(row["status"] == "review" for row in rows))


if __name__ == "__main__":
    sys.exit(main())
