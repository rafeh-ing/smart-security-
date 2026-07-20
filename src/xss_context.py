"""
xss_context.py

Implements F2.7 / section 3.2.3 of the cahier des charges: structural
detection of whether a reflected payload lands in an executable HTML
context (raw text, <script>) or an inert one (<textarea>, comments,
properly-escaped attributes).

Two-step process, exactly as specified:
1. Special-character survival: check if <, >, ", ' survived WITHOUT being
   HTML-entity-encoded in the response. A payload whose delimiters were
   converted to &lt;/&quot;/etc is inert regardless of whether the payload
   TEXT still appears somewhere in the response.
2. DOM context analysis: if special characters survived, parse the HTML
   to determine which container the reflection landed in.

A unique marker is injected into the payload (rather than relying on the
real attack string) so that partial alteration by the target application
can be detected unambiguously -- this mirrors the cahier des charges'
own stated approach.

Known limitations (explicitly documented, matching the cahier des charges'
own caveats): no real browser rendering engine, so malformed HTML produces
edge cases; DOM-based XSS (no server reflection) is out of scope and would
require a headless browser.
"""

from bs4 import BeautifulSoup
import re
import uuid


EXECUTABLE_CONTEXTS = {"html_text", "script"}
INERT_CONTEXTS = {"textarea", "noscript", "comment", "attribute_escaped"}

SPECIAL_CHARS = ["<", ">", '"', "'"]
ENTITY_MAP = {
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",  # also seen as &#x27; or &apos; depending on encoder
}


def make_marker_payload(base_payload="<script>ALERT</script>"):
    """Generate a payload with a unique marker substituted in, so the
    reflection can be found unambiguously even if the application
    rewrites parts of the surrounding text.
    Returns (marker, payload_with_marker).
    """
    marker = "zapmk" + uuid.uuid4().hex[:8]
    payload = base_payload.replace("ALERT", marker)
    return marker, payload


def special_chars_survived(response_text, marker):
    """Step 1: did <, >, ", ' immediately adjacent to the marker survive
    un-encoded?

    The window approach must be tight around the marker itself, not the
    surrounding page structure -- a marker placed deep inside normal page
    HTML will always have unrelated '<'/'>' nearby (the enclosing tags),
    which would otherwise cause a false "survived" reading even when the
    payload's OWN delimiters were escaped. To avoid that, this checks
    specifically for the encoded entity forms of <, >, ", ' immediately
    before/after the marker -- if found, the payload was escaped, full
    stop, regardless of what other raw HTML exists further away.
    """
    if marker not in response_text:
        return False, None  # marker not reflected at all

    idx = response_text.find(marker)
    # Tight window: just enough to see what was immediately wrapped
    # around the marker by the payload itself (e.g. "<script>MARKER</script>"
    # vs "&lt;script&gt;MARKER&lt;/script&gt;"), not the whole page.
    before = response_text[max(0, idx - 12):idx]
    after = response_text[idx + len(marker):idx + len(marker) + 12]
    window = before + marker + after

    has_encoded_entity = any(entity in window for entity in ENTITY_MAP.values())
    has_raw_special_adjacent = any(ch in before[-3:] or ch in after[:3] for ch in SPECIAL_CHARS)

    if has_encoded_entity and not has_raw_special_adjacent:
        return False, window  # delimiters were escaped right around the marker

    return has_raw_special_adjacent, window


def classify_dom_context(response_text, marker):
    """Step 2: parse the HTML and determine which container the marker
    landed in. Returns one of EXECUTABLE_CONTEXTS, INERT_CONTEXTS, or
    "unknown" if the marker could not be located in the parsed tree
    (e.g. malformed HTML the parser couldn't recover -- a known,
    documented limitation since there is no real browser engine here).
    """
    from bs4 import Comment

    try:
        soup = BeautifulSoup(response_text, "html.parser")
    except Exception:
        return "unknown"

    # Check comments FIRST and explicitly -- bs4's Comment is a distinct
    # NavigableString subtype that a generic string=... search can miss
    # depending on bs4 version, so this is checked before the general
    # text-node walk below rather than relying on it to catch comments.
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        if marker in comment:
            return "comment"

    # Walk all text nodes (including inside tags) looking for the marker.
    for element in soup.find_all(string=re.compile(re.escape(marker))):
        parent = element.parent
        if parent is None:
            continue
        parent_name = parent.name

        if parent_name == "script":
            return "script"
        if parent_name == "textarea":
            return "textarea"
        if parent_name == "noscript":
            return "noscript"
        # Plain text directly inside a normal element (div, p, body, etc.)
        return "html_text"

    # Marker might be inside an attribute value rather than text content
    for tag in soup.find_all(True):
        for attr_value in tag.attrs.values():
            value_str = attr_value if isinstance(attr_value, str) else " ".join(attr_value)
            if marker in value_str:
                # If the attribute value contains a raw, unescaped quote
                # matching the tag's own quote style, the attribute
                # boundary could have been broken out of -- conservatively
                # still flagged inert here since confirming breakout
                # would require re-parsing the raw (pre-BeautifulSoup-
                # normalized) response, which this function does not see.
                return "attribute_escaped"

    return "unknown"


def analyze_xss_context(response_text, marker, inner_text_marker=None):
    """Full two-step analysis. Returns a dict with:
      - reflected: bool, was the marker found at all
      - special_chars_survived: bool, step 1 result
      - dom_context: str, step 2 result (only meaningful if step 1 True)
      - executable: bool, the final R1-relevant verdict

    `marker` is used for step 1 (raw substring search in response text)
    and should be the literal payload/evidence string, since step 1
    needs to see the actual delimiter characters to check if they were
    encoded.

    `inner_text_marker` is used for step 2 (DOM context lookup) and
    should be a tag-free, alphanumeric-only fragment of the marker (e.g.
    "alert1" extracted from "<script>alert(1)</script>"). This is
    necessary because BeautifulSoup parses the response HTML structurally
    -- searching for a string that itself contains "<script>" as a TEXT
    NODE will never match, since those characters were consumed as real
    tag syntax during parsing, not preserved as literal text. If not
    given, falls back to `marker` itself (works fine for markers that
    were already plain alphanumeric, e.g. a generated UUID-based token).
    """
    if inner_text_marker is None:
        inner_text_marker = marker

    reflected = marker in response_text
    if not reflected:
        return {
            "reflected": False,
            "special_chars_survived": False,
            "dom_context": None,
            "executable": False,
        }

    survived, _window = special_chars_survived(response_text, marker)

    if not survived:
        return {
            "reflected": True,
            "special_chars_survived": False,
            "dom_context": None,
            "executable": False,  # encoded delimiters -> inert regardless of context
        }

    context = classify_dom_context(response_text, inner_text_marker)
    executable = context in EXECUTABLE_CONTEXTS

    return {
        "reflected": True,
        "special_chars_survived": True,
        "dom_context": context,
        "executable": executable,
    }
