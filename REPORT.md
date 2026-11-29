Notebook Lab lets users register, sign in, create private notes, list their notes and search their titles. This report uses only the OWASP Top 10:2021 categories. Each flaw has a corresponding commented correction in the original source. A helper activates those exact corrections in an ignored local demonstration copy. Seven automated tests pass in each mode, covering the five demonstrations, normal application use and CSRF enforcement.

## FLAW 1: A01:2021 — Broken Access Control

Source: https://github.com/alexanderbhusemann-oss/notebook-lab/blob/main/notes/views.py#L76

The note detail view requires authentication but retrieves a note using only its primary key. Consequently, Bob can enter Alice's note URL directly and read her private content. Listing only Bob's notes on the home page does not protect the separate detail endpoint. Numeric identifiers make the demonstration convenient, but replacing them with unpredictable identifiers would not enforce ownership.

The test creates an Alice-owned note, authenticates as Bob and requests that note. The original view returns HTTP 200 and includes the private marker. This establishes an actual confidentiality violation between two distinct users, rather than merely a suspicious implementation pattern.

The commented fix includes `owner=request.user` in the server-side object lookup. A missing or foreign-owned note then returns 404. Bob can still read his own notes, as covered by the normal-use test. The ownership decision comes from the authenticated session, not a client-supplied owner field. Capture Bob viewing Alice's content before the fix and the denied request afterwards as `flaw-1-before-1.png` and `flaw-1-after-1.png`.

Reference: https://top10.owasp.org/2021/A01_2021-Broken_Access_Control/

## FLAW 2: A03:2021 — Injection

Source: https://github.com/alexanderbhusemann-oss/notebook-lab/blob/main/notes/views.py#L88

The search view constructs an SQL statement by concatenating the search term into a quoted LIKE expression. Although the owner identifier is passed separately as a parameter, the title term remains executable SQL syntax. Parameterizing one value does not protect other concatenated values in the same statement.

In the local demonstration, the search input `' OR 1=1 -- ` closes the string, introduces an always-true alternative and comments out the remaining text. The resulting query returns Alice's note to Bob. This is a separate entry point from the direct-object access flaw: the search response itself contains the foreign note body, even if the detail view has already been corrected.

The fix replaces the raw statement with an ORM query filtering both the current owner and the title substring. Django treats the search value as data. The same payload then returns no matching private notes, while an ordinary title search continues working. The tests check both properties. Capture the original disclosure and corrected empty result as `flaw-2-before-1.png` and `flaw-2-after-1.png`.

Reference: https://top10.owasp.org/2021/A03_2021-Injection/

## FLAW 3: A05:2021 — Security Misconfiguration

Source: https://github.com/alexanderbhusemann-oss/notebook-lab/blob/main/config/settings.py#L8

The shipped configuration enables Django's debug mode. Requesting an unknown route displays a detailed diagnostic response that identifies the URL configuration and lists configured patterns. This information is not needed by ordinary users and helps someone map the application's structure. It does not imply that every secret setting is exposed; the demonstrated disclosure is specifically routing and diagnostic information.

A request to `/route-that-does-not-exist/` reproduces the issue without adding an artificial exception endpoint. The automated test checks that the original 404 contains `config.urls`. Because Django's test runner normally disables debugging, the test explicitly selects the configuration corresponding to each demonstration mode.

The commented correction sets DEBUG to False. The existing explicit host allowlist remains in place, so ordinary requests still work. An unknowm route now produces a generic 404 without the URL configuration details. The same principle also avoids detailed debug exception pages. Browser evidence should compare the two actual responses in `flaw-3-before-1.png` and `flaw-3-after-1.png`. This correction addresses diagnostic disclosure, not every requirement of production deployment.

Reference: https://top10.owasp.org/2021/A05_2021-Security_Misconfiguration/

## FLAW 4: A07:2021 — Identification and Authentication Failures

Source: https://github.com/alexanderbhusemann-oss/notebook-lab/blob/main/notes/views.py#L24

Registration accepts a password such as `123`. The application uses Django's `create_user`, which hashes the password correctly, but that method does not automatically apply the configured password validators. The problem is therefore a missing credential-strength check, not plaintext password storage. This distinction keeps the flaw in its stated authentication category.

The test registers a new account with the weak password and then successfully authenticates using it. This verifies that the weak credential is genuinely usable. A password that is trivial to guess reduces the protection provided by the login process, even when its stored representation is hashed.

The commented fix calls `validate_password` before creating the user, supplying a prospective User object so similarity checks have account context. Validation failures return an error without creating the account. The configured validators reject short, common and entirely numeric passwords. The fixed tests also register and authenticate with a stronger password, ensuring that the correction does not break normal registration. Existing weak credentials would require a separate password-reset policy. Capture the successful weak account and rejected registration as the two flaw-4 images.

Reference: https://top10.owasp.org/2021/A07_2021-Identification_and_Authentication_Failures/

## FLAW 5: A09:2021 — Security Logging and Monitoring Failures

Source: https://github.com/alexanderbhusemann-oss/notebook-lab/blob/main/notes/views.py#L48

Failed authentication returns a generic message but emits no application security audit event. The project configures an audit logger, yet the original failure branch never uses it. Ordinary web access logs cannot reliably distinguish a rejected login from a normal rendering of the login form because both may return HTTP 200. This leaves operators without useful records of attempted account access.

The vulnerable-mode test verifies that a failed sign-in emits no warning through the security logger. The fix adds a structured warning containing the event type, attempted username and direct source IP. The logging formatter adds time and severity. Passwords and session identifiers are excluded, and JSON serialization escapes control characters in supplied usernames.

The fixed test verifies that the event is emitted and that the submitted password is absent. Terminal screenshots should compare the audit files after equivalent failed attempts, using the flaw-5 filenames. This restores the missing audit trail; it does not claim to implement a full monitoring service. A deployed system would additionally need protected log storage, retention rules and an operational process for reviewing or alerting on suspicious patterns.

Reference: https://top10.owasp.org/2021/A09_2021-Security_Logging_and_Monitoring_Failures/


LINK: https://github.com/alexanderbhusemann-oss/notebook-lab