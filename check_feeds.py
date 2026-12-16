"""Check whether the market data endpoints used by the dashboard are reachable."""
import urllib.error

from market_http import get

CHECKS = [
    ("NSE indices API (live)", "https://www.nseindia.com/api/allIndices"),
    ("NSE F&O API (feed)", "https://www.nseindia.com/api/NextApi/apiClient/marketWatchApi?functionName=getIndicesData&symbol=SECURITIES%20IN%20F%26O"),
    ("NSE Nifty 500 CSV", "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv"),
    ("Yahoo Finance spark", "https://query2.finance.yahoo.com/v7/finance/spark?symbols=%5ENSEI&range=1d&interval=1m"),
]


def check(name, url):
    try:
        get(url, timeout=15)
        print(f"PASS {name}")
        return True
    except urllib.error.HTTPError as error:
        print(f"FAIL {name}: HTTP {error.code} {error.reason} ({error.url})")
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"FAIL {name}: {error}")
    return False


def main():
    print("Checking the same cookie-backed requests used by the dashboard...\n")
    results = [check(name, url) for name, url in CHECKS]
    if all(results):
        print("\nAll endpoints responded successfully.")
        return 0

    print("\nOne or more endpoints failed. An HTTP 403 means the remote server refused the request.")
    print("If NSE APIs fail but Yahoo succeeds, the issue is specific to NSE access from this network.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
