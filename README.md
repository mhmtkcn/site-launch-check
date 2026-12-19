# Site Launch Check

Review what changed after a website deployment. A small offline Python tool checks selected HTTP response headers. A reusable skill guides the wider review of access, deployment and recovery evidence.

**No network calls, API keys or third-party Python packages.** Free under the [MIT license](LICENSE).

## Try it

From the repository root with Python 3.9+:

```sh
python3 scripts/check.py < example.headers
python3 scripts/check.py --sensitive --json < example.headers
python3 -B -m unittest
```

The first example observes eight settings. The second intentionally returns exit code 1 because the example lacks a no-store directive. Use sensitive mode for pages containing private data.

## Review your deployment

1. In browser developer tools, open Network during a normal page load on your site. Select the final successful HTTPS response. Use one file per response, following [example.headers](example.headers).
2. Keep the HTTP status line, Content-Type and relevant response headers only. Replace cookie names and values with dummy pairs, retaining attributes. Remove tokens, personal details, internal addresses and identifiers. Never share a full network export. Keep captures outside the checkout.
3. Run `python3 scripts/check.py < /path/to/sanitized.headers`. Repeat for representative HTML, API and signed-in responses. Review the [launch checklist](CHECKLIST.md) for the remaining controls.

Exit codes are 0 for all selected patterns observed, 1 for review items and 2 for input errors. Supply one header block up to 64 KiB. The tool checks common patterns only. Complex policies, duplicate headers, custom framing rules and script-readable cookies need human interpretation. It cannot validate TLS, prove access control, find every vulnerability or establish that a site is secure.

## Use as a skill

Copy this folder as `site-launch-check` into a compatible skill directory such as `~/.agents/skills/`. Keep the supporting files together. Start a new session and try:

> $site-launch-check Review the attached sanitized release evidence. Prioritize any immediate containment decisions and give each open item an owner and retest.

For a chat without skill support, attach [SKILL.md](SKILL.md), the checklist and sanitized local output and ask for the same review. The CLI works independently.

## References

- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP HTTP Headers Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html)
- [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

Use synthetic examples in issues and pull requests. Never post production captures.
