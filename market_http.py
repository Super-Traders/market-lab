"""HTTP helpers with a cookie-backed session for NSE's browser-protected endpoints."""
import http.cookiejar
import threading
import time
import urllib.error
import urllib.parse
import urllib.request


_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
_NSE_HOME = "https://www.nseindia.com/"
_NSE_HEADERS = {
    "User-Agent": _UA,
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Connection": "keep-alive",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Upgrade-Insecure-Requests": "1",
}
_NSE_API_HEADERS = dict(_NSE_HEADERS)
_NSE_API_HEADERS.update({
    "Accept": "application/json, text/plain, */*",
    "Referer": _NSE_HOME,
    "Origin": "https://www.nseindia.com",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "X-Requested-With": "XMLHttpRequest",
})
_COOKIE_JAR = http.cookiejar.CookieJar()
_NSE_OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_COOKIE_JAR))
_NSE_LOCK = threading.RLock()
_NSE_BOOTSTRAPPED_AT = 0


def _nse_request(url, headers, timeout):
    request = urllib.request.Request(url, headers=headers)
    with _NSE_OPENER.open(request, timeout=timeout) as response:
        return response.read()


def _bootstrap_nse(timeout):
    global _NSE_BOOTSTRAPPED_AT
    _nse_request(_NSE_HOME, _NSE_HEADERS, timeout)
    _NSE_BOOTSTRAPPED_AT = time.monotonic()


def get(url, timeout=20):
    """Fetch a URL, priming and reusing NSE cookies for nseindia.com API calls."""
    global _NSE_BOOTSTRAPPED_AT
    host = urllib.parse.urlsplit(url).hostname
    if host != "www.nseindia.com":
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()

    with _NSE_LOCK:
        if time.monotonic() - _NSE_BOOTSTRAPPED_AT >= 600:
            _bootstrap_nse(timeout)
        try:
            return _nse_request(url, _NSE_API_HEADERS, timeout)
        except urllib.error.HTTPError as error:
            if error.code != 403:
                raise
            _COOKIE_JAR.clear()
            _NSE_BOOTSTRAPPED_AT = 0
            _bootstrap_nse(timeout)
            return _nse_request(url, _NSE_API_HEADERS, timeout)
