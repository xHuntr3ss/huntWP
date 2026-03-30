# huntWP/utils.py

import requests
import json
import datetime

from typing import Optional, Dict, Any, List
from huntWP.constants import COLORS, WP_ROUTES, RISK_COLORS, RISK_ORDER, SUMMARY_TRUNCATE, DEFAULT_TIMEOUT


def print_banner() -> None:
    print(COLORS["banner"])
    print("························································································································")
    print(":                                                                                                                      :")
    print(":                                      ▄▄ ▄▄ ▄▄ ▄▄ ▄▄  ▄▄ ▄▄▄▄▄▄ ██     ██ █████▄                                      :")
    print(":                                    ▚▘██▄██ ██ ██ ███▄██   ██   ██ ▄█▄ ██ ██▄▄█▀                                      :")
    print(":                                    ▞▖██ ██ ▀███▀ ██ ▀██   ██    ▀██▀██▀  ██                                          :")
    print(":                created by @xHuntr3ss                                                       version:2.0               :")
    print("························································································································")
    print(COLORS["reset"])


def print_target_info(url: str) -> None:
    exec_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("=" * 120)
    print(f"{COLORS['green']}[INFO]{COLORS['reset']} TARGET:    {url}")
    print(f"{COLORS['green']}[INFO]{COLORS['reset']} EXEC DATE: {exec_date}")
    print("-" * 120)


def normalize_url(url: str) -> str:
    url = url.strip()
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
    if url.endswith("/"):
        url = url[:-1]
    return url


def check_route(
    base_url: str,
    route: Dict[str, Any],
    custom_headers: Optional[Dict[str, str]] = None,
    cookies: Optional[Dict[str, str]] = None,
    verify_ssl: bool = True,
    timeout: int = DEFAULT_TIMEOUT,
    proxies: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    url = base_url + route["path"]
    headers = custom_headers if custom_headers else {}
    headers.setdefault("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    try:
        response = requests.get(
            url,
            headers=headers,
            cookies=cookies,
            verify=verify_ssl,
            allow_redirects=True,
            timeout=timeout,
            proxies=proxies
        )
        exposed = response.status_code in route["good_codes"]
        return {
            "path": route["path"],
            "description": route["description"],
            "risk": route["risk"],
            "status_code": response.status_code,
            "exposed": exposed,
            "url": url,
            "response_text": response.text,
        }
    except requests.exceptions.RequestException as e:
        return {
            "path": route["path"],
            "description": route["description"],
            "risk": route["risk"],
            "status_code": None,
            "exposed": False,
            "url": url,
            "response_text": "",
            "error": str(e),
        }


def run_checks(
    base_url: str,
    custom_headers: Optional[Dict] = None,
    cookies: Optional[Dict] = None,
    verify_ssl: bool = True,
    timeout: int = DEFAULT_TIMEOUT,
    proxies: Optional[Dict[str, str]] = None
) -> List[Dict[str, Any]]:
    results = []
    for route in WP_ROUTES:
        result = check_route(base_url, route, custom_headers, cookies, verify_ssl, timeout, proxies)
        results.append(result)

    results.sort(key=lambda r: RISK_ORDER.index(r["risk"]) if r["risk"] in RISK_ORDER else len(RISK_ORDER))
    return results


def check_users(results: List[Dict[str, Any]]) -> List[str]:
    for r in results:
        if r["path"] == "/wp-json/wp/v2/users" and r["exposed"] and r.get("response_text"):
            try:
                data = json.loads(r["response_text"])
                if isinstance(data, list):
                    return [u.get("slug", u.get("name", "unknown")) for u in data]
            except Exception:
                pass
    return []


def check_author_enumeration(
    base_url: str,
    custom_headers: Optional[Dict] = None,
    cookies: Optional[Dict] = None,
    verify_ssl: bool = True,
    timeout: int = DEFAULT_TIMEOUT,
    proxies: Optional[Dict[str, str]] = None
) -> Optional[str]:
    url = base_url + "/?author=1"
    headers = custom_headers if custom_headers else {}
    headers.setdefault("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    try:
        response = requests.get(
            url,
            headers=headers,
            cookies=cookies,
            verify=verify_ssl,
            allow_redirects=True,
            timeout=timeout,
            proxies=proxies
        )
        if "/author/" in response.url and response.url != url:
            parts = response.url.rstrip("/").split("/author/")
            if len(parts) > 1:
                username = parts[-1].rstrip("/")
                return username
    except Exception:
        pass
    return None


def print_summary(
    results: List[Dict[str, Any]],
    users: List[str],
    author_enumeration: Optional[str]
) -> None:
    col_path = 35
    col_risk = 10
    col_code = 6

    print(f"{'ROUTE':<{col_path}} {'RISK':<{col_risk}} {'CODE':<{col_code}} STATUS")
    print("-" * 120)

    for r in results:
        risk_color = RISK_COLORS.get(r["risk"], COLORS["reset"])
        status = f"{COLORS['green']}UP{COLORS['reset']}" if r["exposed"] else f"{COLORS['red']}KO{COLORS['reset']}"
        code = str(r["status_code"]) if r["status_code"] else "ERR"
        print(f"{r['path']:<{col_path}} {risk_color}{r['risk']:<{col_risk}}{COLORS['reset']} {code:<{col_code}} {status}  {r['description']}")

    _print_extras(users, author_enumeration)


def _print_extras(
    users: List[str],
    author_enumeration: Optional[str]
) -> None:
    print()
    if users:
        print(f"{COLORS['bold']}[USERS]{COLORS['reset']} Found via REST API:")
        for u in users:
            print(f"  {COLORS['red']}●{COLORS['reset']} {u}")
    else:
        print(f"{COLORS['bold']}[USERS]{COLORS['reset']} {COLORS['green']}None exposed via REST API{COLORS['reset']}")

    print()
    if author_enumeration:
        print(f"{COLORS['bold']}[AUTHOR ENUM]{COLORS['reset']} {COLORS['red']}Exposed via /?author=1 → {author_enumeration}{COLORS['reset']}")
    else:
        print(f"{COLORS['bold']}[AUTHOR ENUM]{COLORS['reset']} {COLORS['green']}Not exposed{COLORS['reset']}")


def get_summary_stats(results: List[Dict[str, Any]]) -> Dict[str, int]:
    exposed = [r for r in results if r["exposed"]]
    return {
        "total": len(results),
        "exposed": len(exposed),
        "critical": len([r for r in exposed if r["risk"] == "critical"]),
        "high": len([r for r in exposed if r["risk"] == "high"]),
        "medium": len([r for r in exposed if r["risk"] == "medium"]),
        "low": len([r for r in exposed if r["risk"] == "low"]),
    }


def export_json(
    filepath: str,
    url: str,
    results: List[Dict[str, Any]],
    users: List[str],
    author_enumeration: Optional[str],
    stats: Dict[str, int]
) -> None:
    clean_results = []
    for r in results:
        clean_results.append({
            "path": r["path"],
            "description": r["description"],
            "risk": r["risk"],
            "status_code": r["status_code"],
            "exposed": r["exposed"],
            "url": r["url"],
        })

    output = {
        "target": url,
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": stats,
        "users": users,
        "author_enumeration": author_enumeration,
        "results": clean_results,
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)


def export_txt(
    filepath: str,
    url: str,
    results: List[Dict[str, Any]],
    users: List[str],
    author_enumeration: Optional[str],
    stats: Dict[str, int]
) -> None:
    col_path = 35
    col_risk = 10
    col_code = 6

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("=" * 120 + "\n")
        f.write(f"TARGET:    {url}\n")
        f.write(f"EXEC DATE: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * 120 + "\n\n")
        f.write(f"{'ROUTE':<{col_path}} {'RISK':<{col_risk}} {'CODE':<{col_code}} STATUS\n")
        f.write("-" * 120 + "\n")

        for r in results:
            status = "UP" if r["exposed"] else "KO"
            code = str(r["status_code"]) if r["status_code"] else "ERR"
            f.write(f"{r['path']:<{col_path}} {r['risk']:<{col_risk}} {code:<{col_code}} {status}  {r['description']}\n")

        f.write("\n")
        if users:
            f.write("[USERS] Found via REST API:\n")
            for u in users:
                f.write(f"  ● {u}\n")
        else:
            f.write("[USERS] None exposed via REST API\n")

        f.write("\n")
        if author_enumeration:
            f.write(f"[AUTHOR ENUM] Exposed via /?author=1 → {author_enumeration}\n")
        else:
            f.write("[AUTHOR ENUM] Not exposed\n")

        f.write("\n" + "=" * 120 + "\n")
        f.write(f"[RESULTS] {url}\n")
        f.write(f"  [!] {stats['critical']} critical routes exposed\n")
        f.write(f"  [!] {stats['high']} high risk routes exposed\n")
        f.write(f"  [-] {stats['medium']} medium risk routes exposed\n")
        f.write(f"  [+] {stats['low']} low risk routes exposed\n")
        f.write(f"  Total exposed: {stats['exposed']}/{stats['total']}\n")


def parse_headers(header_list: list) -> dict:
    headers = {}
    for item in header_list:
        if ':' not in item:
            print(f"{COLORS['red']}[WARNING]{COLORS['reset']} Malformed header ignored: {item}")
            continue
        key, value = item.split(':', 1)
        headers[key.strip()] = value.strip()
    return headers


def parse_cookies(cookie_string: str) -> dict:
    cookies = {}
    for item in cookie_string.split(';'):
        if '=' not in item:
            continue
        key, value = item.split('=', 1)
        cookies[key.strip()] = value.strip()
    return cookies
