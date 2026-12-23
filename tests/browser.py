"""A tiny browser: cookies, forms and CTFd's API, using only the standard library."""

import http.cookiejar
import json
import re
import socket
import ssl
import urllib.error
import urllib.parse
import urllib.request


# The test site listens on IPv4 only. Windows waits two seconds on IPv6 before
# trying it, which would hide how fast the site really is.
_lookup = socket.getaddrinfo
socket.getaddrinfo = lambda host, port, family=0, *args, **options: _lookup(
    host, port, socket.AF_INET, *args, **options
)


class Reply:
    def __init__(self, response):
        self.status = response.status
        self.url = response.url
        self.headers = response.headers
        self.text = response.read().decode(errors="replace")

    def json(self):
        return json.loads(self.text)


class Browser:
    def __init__(self, base):
        self.base = base
        # Tests run on localhost, where the certificate is a local one.
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=context),
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),
        )

    def request(self, path, data=None, headers=None, method=None):
        url = path if path.startswith("http") else self.base + path
        request = urllib.request.Request(url, data, headers or {}, method=method)
        try:
            return Reply(self.opener.open(request, timeout=60))
        except urllib.error.HTTPError as error:
            with error:
                return Reply(error)

    get = request

    def nonce(self, path):
        return re.search(r"'csrfNonce': \"(\w+)\"", self.get(path).text).group(1)

    def form(self, path, **fields):
        fields["nonce"] = self.nonce(path)
        return self.request(path, urllib.parse.urlencode(fields).encode())

    def api(self, path, body=None, method=None):
        headers = {"Content-Type": "application/json", "CSRF-Token": self.nonce("/")}
        data = None if body is None else json.dumps(body).encode()
        return self.request("/api/v1" + path, data, headers, method)

    def login(self, name, password):
        reply = self.form("/login", name=name, password=password)
        return reply.status == 200 and "/login" not in reply.url
