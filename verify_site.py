"""Public frontend verification for the self-contained gewu.html release.

The historical script expected a separate bands.js. The current public release
inlines BANDS into gewu.html so the page remains a single deployable file.
"""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

R = Path(__file__).parent
index = (R / "index.html").read_text(encoding="utf-8")
html = (R / "gewu.html").read_text(encoding="utf-8")
samples = (R / "samples.json").read_text(encoding="utf-8")

ok = True


def chk(condition, message):
    global ok
    print(("PASS  " if condition else "FAIL  ") + message)
    ok = ok and bool(condition)


class TagBalanceParser(HTMLParser):
    VOID = {
        "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if tag in self.stack:
            while self.stack:
                current = self.stack.pop()
                if current == tag:
                    break
        else:
            self.errors.append(f"unexpected closing tag: {tag}")


parser = TagBalanceParser()
parser.feed(html)
chk(not parser.errors and not parser.stack, f"HTML tags balanced ({len(parser.stack)} open, {len(parser.errors)} errors)")

chk('url=./gewu.html' in index and 'href="./gewu.html"' in index, "index.html redirects to gewu.html")
chk(not (R / "quote.js").exists(), "public repository does not contain private quote.js")
chk("tooling_cny" not in samples and "setup_cny" not in samples and "material_cny" not in samples,
    "samples contain ranges only, no private cost split")

match = re.search(r"var\s+BANDS\s*=\s*", html)
chk(match is not None, "gewu.html contains inline BANDS table")
bands = {"rows": []}
if match:
    try:
        bands, _ = json.JSONDecoder().raw_decode(html[match.end():])
        chk(True, "inline BANDS is valid JSON")
    except json.JSONDecodeError as exc:
        chk(False, f"inline BANDS is valid JSON: {exc}")

row_count = len(bands.get("rows", []))
chk(row_count >= 4860, f"BANDS grid has {row_count} rows (>= 4860)")

for forbidden in ("mrr_mm3_min", "机时费率", "tooling_cny", "setup_cny"):
    chk(forbidden not in html and forbidden not in samples, f"no private rate/cost field marker: {forbidden}")

# R1 manual RFQ contract. The static page must draft, not claim delivery/payment.
for marker in (
    'id="rfqForm"',
    'name="target_line" value="R1_audit_quote"',
    'name="template_version" value="R1-site-v0.3.1"',
    'name="scope_terms_version" value="R1-SOW-v0.1"',
    'name="queue_status" value="draft_ready"',
    "mailto:gewu.quote@zohomail.com",
    "US$29–69",
    "US$199–399",
    "Pilot scope cap:",
    "24h clock starts after all required files/information",
    "does not contact your end buyer",
):
    chk(marker in html, f"RFQ conversion package contains: {marker[:48]}")

chk('type="file"' not in html, "no file-upload backend/input is introduced in phase 1")
chk("data-check-target" in html and "rfq_check_jump" in html,
    "incomplete RFQ checklist items can jump to their related field")
for field_id in (
    "rfqName", "rfqCompany", "rfqEmail", "rfqConsent", "rfqMessage",
    "rfqMaterial", "rfqQty", "rfqCurrency", "rfqCurrentPrice",
    "rfqIncoterms", "rfqIncludedScope",
):
    chk(f'id="{field_id}"' in html, f"RFQ checklist jump target exists: {field_id}")
chk("rfq_draft_ready" in html and "draftEl.scrollIntoView" in html,
    "generated RFQ draft is brought into view and focused for copy/review")
chk('id="rfqReadablePreview"' in html and "renderReadablePreview(lastDraft)" in html,
    "generated RFQ has a readable preview without replacing the machine draft")
chk("copy(lastDraft)" in html and "mailto:gewu.quote@zohomail.com" in html,
    "copy and email actions continue to use the original key=value draft")
chk("/v1/request" not in html and "api.paypal.com" not in html,
    "no order/payment API or automatic subscription integration is introduced")
chk("sent_message_id" in html and "No sent_message_id" in html,
    "draft-only boundary is explicit; clicks/drafts are not counted as sent messages")

print("gewu.html sha256 =", hashlib.sha256(html.encode("utf-8")).hexdigest()[:16])
print("RESULT", "PASS" if ok else "FAIL")
raise SystemExit(0 if ok else 1)
