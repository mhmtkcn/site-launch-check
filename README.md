# Website Security Check

**Fix and verify launch issues.** Get step-by-step guidance for security headers, cookies and private pages. See what might break and how to confirm your change.

[Claude skill ZIP](https://github.com/mhmtkcn/site-launch-check/raw/main/website-security-check-claude.zip) · [OpenAI plugin ZIP](https://github.com/mhmtkcn/site-launch-check/raw/main/website-security-check.zip) · [Launch checklist](CHECKLIST.md) · [Try a sample](example.headers)

Choose the ZIP for your platform. To rebuild both packages from source, run `python3 packaging/build.py`. The skill identifier remains `site-launch-check`.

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

## Add the Git marketplace

Use `https://github.com/mhmtkcn/site-launch-check` as the repository and `main` as the Git ref. Leave sparse paths blank. If using a sparse checkout, include both `.agents/plugins` and `plugins/codex`. The first holds the catalog and the second holds the plugin.

```sh
codex plugin marketplace add mhmtkcn/site-launch-check --ref main
```

Select **Website Security Check** under **Mehmet Akcin Plugins** and install it. The skill identifier `site-launch-check` is not a branch.

## Claude and Claude Code

**Claude** — Open [Plugins](https://claude.ai/plugins), choose **Add → Upload plugin** and select the Claude skill ZIP without extracting it. If your interface shows Customize, use **Skills → + → Create skill → Upload a skill**.

**Claude Code** — Extract the Claude ZIP into `~/.claude/skills/` for personal use or `.claude/skills/` in one project. Check that the resulting path ends in `site-launch-check/SKILL.md`. Start a new session and try:

> /site-launch-check Use the bundled example as a simulated private page. Explain the storage warning and show me how to verify the fix.

For a real review, supply only sanitized evidence. The example is synthetic. [Claude skill instructions](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Other skill environments

Copy this folder as `site-launch-check` into a compatible skill directory such as `~/.agents/skills/`. Keep the supporting files together. Start a new session and try:

> $site-launch-check Review the attached sanitized release evidence. Prioritize any immediate containment decisions and give each open item an owner and retest.

For a chat without skill support, attach [SKILL.md](SKILL.md), the checklist and sanitized local output and ask for the same review. The CLI works independently.

## References

- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP HTTP Headers Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html)
- [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

Use synthetic examples in issues and pull requests. Never post production captures.

## Fix a finding

Every review item includes **where** to make the change, a suggested **fix**, a **caution** about side effects and a way to **verify** it. JSON includes the same fields on review rows. Nothing is changed automatically.

For example, the sensitive demo flags storage. If this were a private account page, set `Cache-Control: no-store` on that route, exclude it from shared CDN caching and address any previously stored copies. Keep public assets cacheable. Check the CDN logs and save a new sanitized capture from the same page.

Try the header portion of the retest locally with simulated evidence:

```sh
{ cat example.headers; echo 'Cache-Control: no-store'; } | python3 scripts/check.py --sensitive
```

The storage row should change from REVIEW to OBSERVED. Editing a sample only demonstrates the checker. Use a fresh capture and behavior tests to verify a real deployment.

For guided help, include your stack and ask:

> Walk me through the highest-priority fix. Show the smallest change for my setup, how to test it in staging and how to recover if it breaks login.

Reference material for [HSTS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security), [caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control) and [trial CSP policies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy-Report-Only).
