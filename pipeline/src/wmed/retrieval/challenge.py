"""What did the server actually send back? Deterministic response classification.

INVARIANT
    ``automated fetch failed`` is never the same fact as ``only an abstract
    exists``. A publisher that answers a plain HTTP client with a
    human-verification page has said something about THIS CLIENT and nothing
    about the work. The correct reading is

        public full text exists, but automated retrieval is challenge-blocked

    and every consumer downstream (source completeness, corpus planning, the
    researcher's inventory) must be able to see that distinction.

The drowning run is the case this exists for. The 2024 AHA/AAP drowning update
and the 2025 AHA Part 10 guideline are freely readable in a browser, sometimes
after a "verify you are human" click. The pipeline fetched the PubMed abstract,
never reached the publisher, and the two most important non-wilderness
authorities were frozen as ``completeness: abstract`` with
``retrieval_status: success`` — which is true of the abstract and silent about
the full text. Where the publisher WAS reached (cpr.heart.org, a 403 with a
Cloudflare block page) the outcome was recorded as ``parse_failure``.

Classification here is a pure function of the response: status, headers, the
requested and final URLs, the declared content type and the first bytes of the
body. It combines several weak signals into one label rather than trusting a
single literal string, and it stores nothing but the label and its evidence —
no challenge-page bodies, no cookies.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime
from enum import Enum
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------


class FetchKind(str, Enum):
    """What one HTTP exchange amounted to. Independent of completeness: a
    DOCUMENT may still turn out to be an abstract or a landing page once its
    text is read; the other members say why there is no document to read."""

    DOCUMENT = "document"
    CHALLENGE_BLOCKED = "challenge_blocked"
    AUTHENTICATION_REQUIRED = "authentication_required"
    PAYWALLED = "paywalled"
    RATE_LIMITED = "rate_limited"
    TRANSIENT_FETCH_ERROR = "transient_fetch_error"
    NOT_FOUND = "not_found"
    ACCESS_DENIED = "access_denied"
    ROBOTS_BLOCKED = "robots_blocked"
    PARSE_FAILED = "parse_failed"
    #: Something came back with 200 that is not a document and not any of the
    #: above — an empty page, an error page served as success.
    NON_DOCUMENT = "non_document"
    #: A document arrived and was MEASURED over this client's size ceiling.
    #: Deliberately not PARSE_FAILED (nothing failed to parse — nothing was
    #: parsed) and not NON_DOCUMENT (it is a document, and its existence at
    #: that URL is now known): the work's full text provably exists, and the
    #: next action is a manual download and ingest rather than a retry.
    TOO_LARGE = "too_large"
    #: Nothing was exchanged: the campaign's network allowance refused the
    #: request before it was sent (wmed.netbudget). A statement about the
    #: campaign's budget, never about the work or the route.
    NETWORK_BUDGET_REFUSED = "network_budget_refused"


#: Kinds that describe the retrieval PATH. None of them may be cached as
#: document content or read as a fact about the work.
NON_DOCUMENT_KINDS = frozenset(k for k in FetchKind if k is not FetchKind.DOCUMENT)

#: Kinds a persisted human-verified browser session can be expected to resolve.
BROWSER_RESOLVABLE_KINDS = frozenset({FetchKind.CHALLENGE_BLOCKED})


class ChallengeProvider(str, Enum):
    CLOUDFLARE = "cloudflare"
    AKAMAI = "akamai"
    IMPERVA = "imperva"
    DATADOME = "datadome"
    PERIMETERX = "perimeterx"
    PUBLISHER = "publisher"
    UNKNOWN = "unknown"


# ---------------------------------------------------------------------------
# Signals. Each tuple is (signal name, regex over the lowercased body head).
# A classification needs more than one of them, or one plus the transport
# saying the same thing; no single phrase decides anything on its own.
# ---------------------------------------------------------------------------

_HUMAN_CHALLENGE_PHRASES: tuple[tuple[str, str], ...] = (
    ("verify-human", r"verify (?:that )?you(?: are|[’']re) (?:a )?human"),
    ("not-a-robot", r"verify (?:that )?you(?:'re| are) not a (?:robot|bot)"),
    ("malicious-bot", r"malicious bots?"),
    ("checking-browser", r"checking (?:your|the) browser"),
    ("security-verification", r"(?:performing )?security verification"),
    ("security-check", r"security check"),
    ("enable-javascript", r"enable javascript and cookies"),
    ("just-a-moment", r"just a moment\.\.\."),
    ("captcha", r"\b(?:h?captcha|recaptcha|turnstile)\b"),
    ("unusual-traffic", r"unusual traffic"),
    ("been-blocked", r"you have been blocked"),
    ("access-denied", r"access denied"),
    ("attention-required", r"attention required"),
    ("automated-access", r"automated (?:access|requests?|traffic)"),
    ("bot-detection", r"bot (?:detection|protection|management)"),
)

_PROVIDER_FINGERPRINTS: tuple[tuple[ChallengeProvider, str, str], ...] = (
    (ChallengeProvider.CLOUDFLARE, "cf-challenge-platform", r"cdn-cgi/challenge-platform"),
    (ChallengeProvider.CLOUDFLARE, "cf-chl-token", r"__cf_chl|_cf_chl_opt|cf_chl_"),
    (ChallengeProvider.CLOUDFLARE, "cf-block-page", r"cf-error-details|cf-wrapper|cloudflare ray id"),
    (ChallengeProvider.CLOUDFLARE, "cf-turnstile", r"challenges\.cloudflare\.com"),
    (ChallengeProvider.AKAMAI, "akamai-reference", r"errors\.edgesuite\.net|akamaihd|reference&#32;#|reference #\d"),
    (ChallengeProvider.AKAMAI, "akamai-bot-manager", r"_abck|ak_bmsc|bm_sz|akam/1"),
    (ChallengeProvider.IMPERVA, "imperva-incapsula", r"incapsula|_incapsula_resource|visid_incap|imperva"),
    (ChallengeProvider.DATADOME, "datadome", r"datadome|captcha-delivery\.com|geo\.captcha-delivery"),
    (ChallengeProvider.PERIMETERX, "perimeterx", r"perimeterx|px-captcha|_pxhd|px-cdn\.net|human security"),
)

#: EXTENDED signals (issue #51, ``classify_response(extended=True)``). Kept out
#: of the default tables on purpose: the default classification is what the
#: running pipeline stores, and changing it is a separate, reviewed decision.
#: Each entry was observed on a real interstitial the default path stored as a
#: document (Thieme "Please wait", 2026-09-25; MDPI Akamai ``bm-verify``).
_EXTENDED_CHALLENGE_PHRASES: tuple[tuple[str, str], ...] = (
    ("malicious-requests", r"malicious requests"),
    ("js-cookies-enabled", r"javascript and cookies are enabled"),
    ("ai-crawlers", r"\bai crawlers\b"),
    ("hostile-agents", r"hostile web agents"),
    # NCBI/PMC proof-of-work interstitial (server "ESF"), 2026-09-25: its
    # fallback text when the page's own script has not yet set its cookie.
    ("cookies-required", r"cookies must be enabled"),
)
_EXTENDED_FINGERPRINTS: tuple[tuple[ChallengeProvider, str, str], ...] = (
    (ChallengeProvider.AKAMAI, "akamai-bm-verify", r"bm-verify|/_sec/verify\?provider=interstitial|/akamai/interstitial"),
    (ChallengeProvider.PUBLISHER, "challenge-script", r"/challenge-[a-z0-9_]+\.js|id=[\"']challenge-title"),
    (ChallengeProvider.PUBLISHER, "pow-challenge-script", r"\bchallengeid\s*=\s*[\"']|\bchallengedomain\s*=\s*[\"']"),
)
_META_REFRESH = re.compile(r"<meta[^>]+http-equiv=[\"']?refresh", re.IGNORECASE)
_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
_TAGS_RE = re.compile(r"<script.*?</script>|<style.*?</style>|<[^>]+>", re.IGNORECASE | re.DOTALL)
#: Visible text below this is interstitial-sized (an article has thousands).
_EXTENDED_STUB_VISIBLE_CHARS = 1500


def page_title(body_head: str) -> str:
    m = _TITLE_RE.search(body_head or "")
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def visible_text_chars(body_head: str) -> int:
    """Approximate visible characters: tags, scripts and styles removed."""
    return len(re.sub(r"\s+", " ", _TAGS_RE.sub(" ", body_head or "")).strip())


_LOGIN_SIGNALS: tuple[tuple[str, str], ...] = (
    ("password-field", r"<input[^>]+type=[\"']?password"),
    ("sign-in", r"\b(?:sign in|log in|login|sign-in) (?:to|with|via)\b"),
    ("institutional-login", r"institutional (?:login|access|sign[- ]?in)|shibboleth|openathens|via your institution"),
)
_LOGIN_URL_HINTS = re.compile(r"/(?:login|signin|sign-in|auth|sso|shibboleth|openathens|idp)(?:[/?#.]|$)", re.IGNORECASE)

_PAYWALL_SIGNALS: tuple[tuple[str, str], ...] = (
    ("purchase", r"purchase (?:access|this article|pdf|full text)|buy (?:this )?article|add to cart"),
    ("rent", r"rent this article|rental"),
    ("subscribe", r"subscribe to (?:access|read|journal|the journal)|subscription required"),
    ("get-access", r"\bget access\b|access options|access through your institution"),
    ("pay-per-view", r"pay[- ]per[- ]view|one-time access"),
)

_PDF_PATH = re.compile(r"\.pdf(?:$|[?#])|/pdf/|/epdf/|/pdfdirect/|/download/", re.IGNORECASE)
_MAX_BODY_SCAN = 65_536


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------


class FetchClassification(BaseModel):
    """One exchange, labelled. Small enough to persist on every attempt; carries
    no page body and no cookies, ever."""

    kind: FetchKind
    http_status: int | None = None
    requested_url: str
    final_url: str
    content_type: str = ""
    challenge_provider: ChallengeProvider | None = None
    signals: list[str] = Field(default_factory=list)
    expected_pdf: bool = False
    #: A PDF endpoint answered with HTML. The HTML is never parsed as the
    #: document; ``kind`` says what it was instead.
    pdf_mismatch: bool = False
    retry_after_s: int | None = None
    at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    note: str = ""

    @property
    def is_document(self) -> bool:
        return self.kind is FetchKind.DOCUMENT

    @property
    def browser_resolvable(self) -> bool:
        return self.kind in BROWSER_RESOLVABLE_KINDS

    def summary(self) -> str:
        prov = f" [{self.challenge_provider.value}]" if self.challenge_provider else ""
        status = f"HTTP {self.http_status}" if self.http_status is not None else "no response"
        return f"{self.kind.value}{prov} ({status}, {self.content_type or 'no content-type'})"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def looks_like_pdf_endpoint(url: str) -> bool:
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return bool(_PDF_PATH.search(parts.path or "")) or bool(_PDF_PATH.search("?" + (parts.query or "")))


def is_pdf_bytes(body: bytes) -> bool:
    return body[:1024].lstrip().startswith(b"%PDF")


def _body_head(body: bytes) -> str:
    return body[:_MAX_BODY_SCAN].decode("utf-8", errors="replace").lower()


def _matches(table, text: str) -> list[str]:
    return [name for name, pattern in table if re.search(pattern, text)]


def _retry_after(headers) -> int | None:
    raw = None
    for k, v in (headers or {}).items():
        if str(k).lower() == "retry-after":
            raw = v
            break
    if raw is None:
        return None
    try:
        return max(0, int(str(raw).strip()))
    except ValueError:
        return None


def _header(headers, name: str) -> str:
    for k, v in (headers or {}).items():
        if str(k).lower() == name:
            return str(v)
    return ""


#: Whole-title interstitials: "Please wait" is a challenge only as the ENTIRE
#: title (a page titled "Please wait for results" is not). Extended-only;
#: ``challenge_title`` (used by the browser layer) is deliberately unchanged.
_EXTENDED_EXACT_TITLES = frozenset({"please wait", "please wait...", "please wait…", "one moment, please..."})


def extended_challenge_title(title: str) -> bool:
    t = (title or "").strip().lower()
    return t in _EXTENDED_EXACT_TITLES or challenge_title(t)


def challenge_title(title: str) -> bool:
    """Is a page title one a human-verification interstitial would show?
    Used by the browser layer, which sees titles before bodies."""
    t = (title or "").strip().lower()
    return any(
        marker in t
        for marker in ("just a moment", "attention required", "security verification",
                       "verify you are human", "access denied", "checking your browser",
                       "please verify", "bot verification", "security check")
    )


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------


def classify_response(
    *,
    requested_url: str,
    final_url: str | None,
    status_code: int | None,
    headers=None,
    body: bytes = b"",
    content_type: str = "",
    error: str = "",
    extended: bool = False,
) -> FetchClassification:
    """Label one exchange. Pure; no network; no medical knowledge.

    ``status_code`` None means no HTTP response at all (DNS, connect, timeout)
    and ``error`` carries the transport's words.

    ``extended`` (default False = the classification the running pipeline has
    always stored) adds the issue-#51 signals: the page ``<title>``, the
    Thieme/Akamai interstitial phrases and fingerprints, and a visible-text
    stub measure that ignores inline CSS/JS. It only ever turns a DOCUMENT
    into a CHALLENGE_BLOCKED; it never promotes anything to a document.
    """
    final = final_url or requested_url
    ctype = (content_type or _header(headers, "content-type")).split(";")[0].strip().lower()
    expected_pdf = looks_like_pdf_endpoint(requested_url) or looks_like_pdf_endpoint(final)
    is_html = ctype.startswith("text/html") or (not ctype and body[:512].lstrip().lower().startswith(b"<"))
    pdf_bytes = is_pdf_bytes(body)
    mismatch = expected_pdf and is_html and not pdf_bytes
    out = FetchClassification(
        kind=FetchKind.DOCUMENT,
        http_status=status_code,
        requested_url=requested_url,
        final_url=final,
        content_type=ctype,
        expected_pdf=expected_pdf,
        pdf_mismatch=mismatch,
        retry_after_s=_retry_after(headers),
    )

    # No response at all.
    if status_code is None:
        out.kind = FetchKind.TRANSIENT_FETCH_ERROR
        out.signals = ["no-http-response"]
        out.note = (error or "")[:200]
        return out

    text = _body_head(body) if is_html or not ctype or ctype.startswith("text/") else ""
    phrases = _matches(_HUMAN_CHALLENGE_PHRASES, text)
    fingerprints = [(prov, name) for prov, name, pat in _PROVIDER_FINGERPRINTS if re.search(pat, text)]
    extended_signals: list[str] = []
    extended_stub = False
    if extended and text:
        phrases += [p for p in _matches(_EXTENDED_CHALLENGE_PHRASES, text) if p not in phrases]
        fingerprints += [(prov, name) for prov, name, pat in _EXTENDED_FINGERPRINTS if re.search(pat, text)]
        title = page_title(text)
        if title and extended_challenge_title(title):
            extended_signals.append("title:" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"))
        if _META_REFRESH.search(text):
            extended_signals.append("meta-refresh")
        extended_stub = is_html and visible_text_chars(text) < _EXTENDED_STUB_VISIBLE_CHARS
    server = _header(headers, "server").lower()
    mitigated = _header(headers, "cf-mitigated").lower()
    if "cloudflare" in server:
        fingerprints.append((ChallengeProvider.CLOUDFLARE, "server-header-cloudflare"))
    if mitigated:
        fingerprints.append((ChallengeProvider.CLOUDFLARE, f"cf-mitigated-{mitigated}"))
    if "akamai" in server or _header(headers, "x-akamai-transformed"):
        fingerprints.append((ChallengeProvider.AKAMAI, "server-header-akamai"))
    if _header(headers, "x-datadome") or _header(headers, "x-dd-b"):
        fingerprints.append((ChallengeProvider.DATADOME, "datadome-header"))
    if _header(headers, "x-iinfo"):
        fingerprints.append((ChallengeProvider.IMPERVA, "imperva-header"))
    provider = fingerprints[0][0] if fingerprints else None
    signals = [f"http-{status_code}"] + [n for _, n in fingerprints] + [f"phrase:{p}" for p in phrases]
    login = _matches(_LOGIN_SIGNALS, text) if is_html else []
    if _LOGIN_URL_HINTS.search(urlsplit(final).path or ""):
        login.append("login-url")
    paywall = _matches(_PAYWALL_SIGNALS, text) if is_html else []

    # 1. Transport-level facts first; they are unambiguous.
    if status_code == 429:
        out.kind, out.signals = FetchKind.RATE_LIMITED, signals + ["rate-limited"]
        return out
    if status_code in (404, 410):
        out.kind, out.signals = FetchKind.NOT_FOUND, signals
        return out

    if status_code in (401, 403) and re.search(r"robots\.txt|robots (?:policy|exclusion)", text):
        out.kind, out.signals = FetchKind.ROBOTS_BLOCKED, signals + ["robots-policy"]
        return out

    # 2. A human-verification layer. Needs corroboration: a provider
    #    fingerprint or a blocking status PLUS a phrase, or two phrases, or the
    #    challenge platform's own header. Never one string alone.
    content_fingerprints = [n for _, n in fingerprints if not n.startswith("server-header")]
    # A stub-sized HTML body is itself a signal: an interstitial has a few
    # hundred characters of text where an article has thousands.
    stub = is_html and len(text) < 4000
    challenge = (
        mitigated == "challenge"
        or bool(content_fingerprints) and (bool(phrases) or status_code in (401, 403, 503))
        or len(phrases) >= 2
        or (status_code in (401, 403, 503) and bool(phrases) and (bool(fingerprints) or mismatch or is_html))
        or (bool(phrases) and stub and status_code == 200)
    )
    if extended and not challenge and extended_stub and status_code is not None and status_code < 400:
        # A stub page whose own title, or a challenge platform's script, or a
        # meta-refresh to a verification endpoint says what it is. Two
        # independent signals, as everywhere above.
        ext_evidence = len(extended_signals) + (1 if content_fingerprints else 0) + (1 if phrases else 0)
        challenge = ext_evidence >= 2
    signals += extended_signals
    if extended and extended_stub and (extended_signals or content_fingerprints):
        signals.append("visible-stub")
    if stub and phrases:
        signals.append("stub-body")
    if challenge and not (login and "password-field" in login and not content_fingerprints):
        out.kind = FetchKind.CHALLENGE_BLOCKED
        out.challenge_provider = provider or (ChallengeProvider.PUBLISHER if phrases else ChallengeProvider.UNKNOWN)
        out.signals = signals
        return out

    if status_code >= 500:
        out.kind, out.signals = FetchKind.TRANSIENT_FETCH_ERROR, signals
        return out

    # 3. Sign-in walls.
    if status_code == 401 or (is_html and "login-url" in login) or (is_html and "password-field" in login and (mismatch or len(login) >= 2 or status_code == 403)):
        out.kind, out.signals = FetchKind.AUTHENTICATION_REQUIRED, signals + [f"login:{s}" for s in login]
        return out

    # 4. Paywalls. A 402, or a document endpoint answering with access offers.
    if status_code == 402 or (is_html and len(paywall) >= 2 and (mismatch or status_code == 403)) or (
        is_html and mismatch and paywall
    ):
        out.kind, out.signals = FetchKind.PAYWALLED, signals + [f"paywall:{s}" for s in paywall]
        return out

    # 5. Plain refusals.
    if status_code in (401, 403):
        out.kind = FetchKind.ACCESS_DENIED
        out.signals = signals + ([f"login:{s}" for s in login] if login else [])
        return out
    if status_code >= 400:
        out.kind, out.signals = FetchKind.ACCESS_DENIED, signals
        return out

    # 6. 2xx. A PDF endpoint that answered with HTML is not the PDF; a body
    #    that claims to be a PDF and is not one has failed to parse.
    if ctype == "application/pdf" or pdf_bytes:
        if not pdf_bytes:
            out.kind, out.signals = FetchKind.PARSE_FAILED, signals + ["declared-pdf-not-pdf"]
            return out
        out.kind, out.signals = FetchKind.DOCUMENT, signals + ["pdf-signature"]
        return out
    if mismatch:
        # Decide what the HTML is. Full-text-looking HTML may be a legitimate
        # article fallback; a stub is not.
        if is_html and len(text) >= 2500 and not phrases:
            out.kind = FetchKind.DOCUMENT
            out.signals = signals + ["pdf-endpoint-html-article-fallback"]
            out.note = "PDF endpoint served HTML; treated as an HTML representation, never as the PDF"
            return out
        out.kind, out.signals = FetchKind.NON_DOCUMENT, signals + ["pdf-endpoint-served-html"]
        return out
    if not body.strip():
        out.kind, out.signals = FetchKind.NON_DOCUMENT, signals + ["empty-body"]
        return out
    out.kind, out.signals = FetchKind.DOCUMENT, signals
    return out
