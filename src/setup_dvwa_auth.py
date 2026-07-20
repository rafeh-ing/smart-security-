"""
setup_dvwa_auth.py

Configures ZAP's authentication for DVWA via the API.

HISTORY OF WHY THIS USES scriptBasedAuthentication, NOT formBasedAuthentication:
Three earlier attempts with formBasedAuthentication all failed, confirmed against
a real ZAP instance:
  1. Encoding loginRequestData with safe='%{}' -> ZAP stored it as empty.
  2. Not encoding loginRequestData at all -> ZAP stored it as empty too (the
     raw & inside it gets consumed as a separator by ZAP's own outer
     key=value&key=value parsing before loginRequestData's content is
     extracted).
  3. Fully percent-encoding loginRequestData (matching the official ZAP doc
     example exactly) -> THIS worked, loginRequestData was no longer empty,
     authentication method was stored correctly... but the login still
     failed. Checking the actual POST response showed:
         <div class="message">CSRF token is incorrect</div>
     DVWA's login form requires a dynamic CSRF token (user_token) that's
     unique per page load and embedded as a hidden field. A static POST
     body can never include the right value, since it changes every time
     the login page is fetched.

The fix: DVWA needs scriptBasedAuthentication, which runs a script that
(1) fetches the login page fresh, (2) extracts the current user_token value
from the page, (3) THEN submits the login POST with that token included.
This script (auth-dvwa.js) is the OFFICIAL one from ZAP's own documentation
repo (zaproxy/zap-api-docs/source/scripts/auth-dvwa.js), fetched verbatim,
not written from scratch -- DVWA's CSRF-token-extraction login flow is
exactly the documented use case for it.

Usage:
    python setup_dvwa_auth.py

Requires auth-dvwa.js to be in the same directory as this script (or update
SCRIPT_PATH below). ZAP must be able to read that file from disk -- since
ZAP and this script run on the same machine here, a plain local path works.
"""

from zapv2 import ZAPv2
import urllib.parse
import os

API_KEY = "smart-security-key"
TARGET_URL = "http://localhost:8081"
CONTEXT_NAME = "dvwa"
USERNAME = "admin"
PASSWORD = "password"  # DVWA's well-known default credentials
SCRIPT_NAME = "auth-dvwa.js"
SCRIPT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), SCRIPT_NAME))

zap = ZAPv2(
    apikey=API_KEY,
    proxies={
        "http": "http://127.0.0.1:8080",
        "https": "http://127.0.0.1:8080",
    },
)

# ---- 1. Context: create (or reuse) and scope it to DVWA ----
existing_contexts = zap.context.context_list  # property, no parens
if CONTEXT_NAME in existing_contexts:
    context_info = zap.context.context(CONTEXT_NAME)
    context_id = context_info["id"]
    print(f"[+] Reusing existing context '{CONTEXT_NAME}' (id={context_id})")
else:
    context_id = zap.context.new_context(CONTEXT_NAME)
    print(f"[+] Created context '{CONTEXT_NAME}' (id={context_id})")

zap.context.include_in_context(CONTEXT_NAME, f"{TARGET_URL}.*")
zap.context.set_context_in_scope(CONTEXT_NAME, True)
print(f"[+] Scoped context to {TARGET_URL}.* and marked in-scope")

zap.context.exclude_from_context(CONTEXT_NAME, rf"\Q{TARGET_URL}/logout.php\E")
print("[+] Excluded logout.php from context")

# ---- 2. Upload the official auth-dvwa.js authentication script ----
if not os.path.isfile(SCRIPT_PATH):
    raise SystemExit(
        f"[!] {SCRIPT_PATH} not found. Download auth-dvwa.js and place it "
        f"next to this script before running."
    )

zap.script.load(
    scriptname=SCRIPT_NAME,
    scripttype="authentication",
    scriptengine="Oracle Nashorn",
    filename=SCRIPT_PATH,
    charset="UTF-8",
)
print(f"[+] Loaded authentication script '{SCRIPT_NAME}'")

# ---- 3. Authentication method: script-based, using auth-dvwa.js ----
post_data = "username={%username%}&password={%password%}&Login=Login&user_token={%user_token%}"
post_data_encoded = urllib.parse.quote(post_data, safe="")

login_request_data = (
    f"scriptName={SCRIPT_NAME}"
    f"&Login_URL={urllib.parse.quote(TARGET_URL + '/login.php', safe='')}"
    f"&CSRF_Field=user_token"
    f"&POST_Data={post_data_encoded}"
)

zap.authentication.set_authentication_method(
    contextid=context_id,
    authmethodname="scriptBasedAuthentication",
    authmethodconfigparams=login_request_data,
)
print("[+] Configured script-based authentication method")

stored_method = zap.authentication.get_authentication_method(context_id)
print("[+] Stored auth method:")
print("   ", stored_method)

# ---- 4. Logged-in / logged-out indicators ----
zap.authentication.set_logged_in_indicator(context_id, r"\Q<a href=\"logout.php\">Logout</a>\E")
zap.authentication.set_logged_out_indicator(
    context_id,
    r"(?:Location: [./]*login\.php)|(?:\Q<form action=\"login.php\" method=\"post\">\E)",
)
print("[+] Configured logged-in/out indicators")

# ---- 5. User credentials ----
existing_users = zap.users.users_list(context_id)
user_id = None
for u in existing_users:
    if u.get("name") == USERNAME:
        user_id = u.get("id")
        break

if user_id is None:
    user_id = zap.users.new_user(context_id, USERNAME)
    print(f"[+] Created user '{USERNAME}' (id={user_id})")
else:
    print(f"[+] Reusing existing user '{USERNAME}' (id={user_id})")

# NOTE: the script's getCredentialsParamsNames() returns ["Username",
# "Password"] (capitalized) -- these are the credential field names
# scriptBasedAuthentication expects for THIS script specifically, distinct
# from formBasedAuthentication's lowercase username/password convention
# used earlier. Confirmed directly from auth-dvwa.js's own
# getCredentialsParamsNames() function.
creds = f"Username={USERNAME}&Password={PASSWORD}"
zap.users.set_authentication_credentials(context_id, user_id, creds)
zap.users.set_user_enabled(context_id, user_id, True)
print("[+] Set credentials (Username/Password, matching the script's own field names) and enabled user")

# ---- 6. Forced user mode ----
zap.forcedUser.set_forced_user(context_id, user_id)
zap.forcedUser.set_forced_user_mode_enabled(True)
print("[+] Enabled forced user mode")

# ---- 7. Verify by sending an authenticated request to a protected page ----
result = zap.core.send_request(
    request=f"GET {TARGET_URL}/vulnerabilities/sqli/ HTTP/1.1\r\nHost: localhost\r\n\r\n",
    followredirects=True,
)
if isinstance(result, list):
    result = result[0] if result else {}

response_header = result.get("responseHeader", "")
response_body = result.get("responseBody", "")

print()
print("[+] Verification request to /vulnerabilities/sqli/:")
print("    Status line:", response_header.split("\r\n")[0] if response_header else "(no response)")

if "302" in response_header and "login.php" in response_header:
    print("[!] STILL redirecting to login.php -- authentication did not succeed.")
    print("    Check ZAP's Output tab / script console for errors from auth-dvwa.js.")
elif "200" in response_header and ("sqli" in response_body.lower() or "submit" in response_body.lower()):
    print("[+] SUCCESS: got a 200 response that looks like the real SQLi page, not a login redirect.")
else:
    print("[?] Inconclusive -- inspect response_body manually:")
    print(response_body[:500])
