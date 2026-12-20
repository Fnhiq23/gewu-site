#!/usr/bin/env python3
"""格物静态站统一发布门禁。本地与 GitHub Actions 共用同一入口。"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
HTML_ENTRIES = ["gewu.html", "index.html"]
CSP_REQUIRED = [
    "default-src 'none'",
    "connect-src 'none'",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action mailto:",
]
APPROVED_PAYPAL_ME_URLS = {
    "https://paypal.me/fnhiq23",
    "https://www.paypal.com/paypalme/fnhiq23",
}
PAYPAL_AUTHORIZATION_MARKER = 'data-paypal-verification="owner-authorized-20261220"'


def run(cmd: list[str]) -> None:
    print("$", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    if result.returncode != 0:
        raise SystemExit(f"release gate failed: {' '.join(cmd)} ({result.returncode})")


def check(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("BLOCK: " + message)
    print("PASS:", message)


def main() -> int:
    run([sys.executable, "verify_site.py"])
    run([sys.executable, ".github/security/secret_gate.py", "--path", ".", "--patterns-only"])

    for name in HTML_ENTRIES:
        path = ROOT / name
        check(path.exists(), f"{name} exists")
        text = path.read_text(encoding="utf-8")
        lower = text.lower()

        check('http-equiv="content-security-policy"' in lower, f"{name} has CSP meta")
        for directive in CSP_REQUIRED:
            check(directive in text, f"{name} CSP contains {directive}")
        check('name="referrer"' in lower and "no-referrer" in lower, f"{name} sets no-referrer")
        check('type="password"' not in lower, f"{name} does not collect passwords in a static draft")
        if name == "gewu.html":
            check("function gwEscapeHtml" in text, f"{name} includes the HTML escape helper")
            check("function gwSafeHtml" in text, f"{name} includes the restricted rich-text allowlist helper")
            check("e.innerHTML=gwSafeHtml(" in text,
                  f"{name} routes data-html translations through the allowlist helper")
            check("e.innerHTML=T(e.getAttribute('data-html'))" not in text,
                  f"{name} does not insert raw data-html translations")
            check(">'+body+'</textarea>" not in text,
                  f"{name} escapes generated case text before innerHTML insertion")
            check(PAYPAL_AUTHORIZATION_MARKER in text,
                  f"{name} records the owner authorization marker for the manual PayPal route")
            check("quote_id" in lower and "completed" in lower,
                  f"{name} requires quote_id and official Completed transaction matching")
        external_urls = re.findall(r'(?:href|src|action)\s*=\s*["\']([^"\']+)', text, re.I)
        for url in external_urls:
            parsed = urlparse(url)
            is_paypal_me = (
                parsed.netloc.lower() == "paypal.me"
                or (parsed.netloc.lower() in {"paypal.com", "www.paypal.com"}
                    and parsed.path.lower().startswith("/paypalme/"))
            )
            if is_paypal_me:
                normalized = f"{parsed.scheme.lower()}://{parsed.netloc.lower()}{parsed.path.rstrip('/')}"
                check(normalized in APPROVED_PAYPAL_ME_URLS,
                      f"{name} uses only the approved PayPal.Me payee: {url[:100]}")

        for match in re.finditer(r'target=["\']_blank["\']', text, re.I):
            tag_end = text.find(">", match.end())
            tag = text[match.start():tag_end + 1]
            rel = re.search(r'\brel=["\']([^"\']+)["\']', tag, re.I)
            check(bool(rel) and "noopener" in rel.group(1).lower(),
                  f"{name} target=_blank link uses noopener")

    html = (ROOT / "gewu.html").read_text(encoding="utf-8")
    blocks = []
    for script_match in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, re.S | re.I):
        attrs, body = script_match.group(1), script_match.group(2)
        if re.search(r"\bsrc\s*=", attrs, re.I):
            continue
        script_type = re.search(r"\btype\s*=\s*[\"']?([^\"'\s>]+)", attrs, re.I)
        if script_type and "javascript" not in script_type.group(1).lower():
            continue
        blocks.append(body)
    check(bool(blocks), "gewu.html contains executable inline JavaScript blocks")
    with tempfile.TemporaryDirectory(prefix="gewu-js-check-") as temp_dir:
        for index, js in enumerate(blocks, 1):
            js_path = Path(temp_dir) / f"block-{index}.js"
            js_path.write_text(js, encoding="utf-8")
            run(["node", "--check", str(js_path)])
    print(f"OK: {len(blocks)} inline JavaScript blocks parse")

    for name in HTML_ENTRIES:
        digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        print(f"SHA256 {name} {digest}")

    print("RELEASE GATE PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
