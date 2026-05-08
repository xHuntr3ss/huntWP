# huntWP/cli.py

import argparse
import sys
from huntWP.utils import (
    print_banner, print_target_info, normalize_url,
    run_checks, check_users, check_author_enumeration,
    print_summary, get_summary_stats,
    parse_headers, parse_cookies, export_json, export_txt
)
from huntWP.constants import COLORS, RISK_COLORS, DEFAULT_TIMEOUT


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="WordPress security scanner.")

    parser.add_argument('-u', '--url', required=True, help='Target URL')
    parser.add_argument('-H', '--header', action='append', default=[],
                        help='Custom HTTP header, e.g., "Authorization: Bearer token"')
    parser.add_argument('--cookie', help='Cookies, e.g., "sessionid=abc"')
    parser.add_argument('--no-verify', action='store_false', dest='verify_ssl',
                        help='Disable SSL certificate verification')
    parser.add_argument('--timeout', type=int, default=DEFAULT_TIMEOUT, metavar='SECONDS',
                        help=f'Request timeout in seconds (default: {DEFAULT_TIMEOUT})')
    parser.add_argument('--proxy', metavar='URL',
                        help='Proxy URL, e.g., http://127.0.0.1:8080')
    parser.add_argument('--output', metavar='FILE',
                        help='Save output to a plain text file')
    parser.add_argument('--json', metavar='FILE',
                        help='Export results to JSON file')

    return parser.parse_args()


def build_session_kwargs(args: argparse.Namespace) -> dict:
    custom_headers = parse_headers(args.header)
    cookies        = parse_cookies(args.cookie) if args.cookie else None
    proxies        = {"http": args.proxy, "https": args.proxy} if args.proxy else None

    return {
        "custom_headers": custom_headers,
        "cookies":        cookies,
        "verify_ssl":     args.verify_ssl,
        "timeout":        args.timeout,
        "proxies":        proxies,
    }


def main() -> None:
    print_banner()

    args     = parse_args()
    base_url = normalize_url(args.url)

    print_target_info(base_url)
    print()

    try:
        session_kwargs = build_session_kwargs(args)

        results            = run_checks(base_url, **session_kwargs)
        users              = check_users(results)
        author_enumeration = check_author_enumeration(base_url, **session_kwargs)

        print_summary(results, users, author_enumeration)

        stats = get_summary_stats(results)
        print()
        print("=" * 120)
        print(f"\n{COLORS['bold']}[RESULTS]{COLORS['reset']} {base_url}")
        print(f"  {RISK_COLORS['critical']}[!]{COLORS['reset']} {stats['critical']} critical routes exposed")
        print(f"  {RISK_COLORS['high']}[!]{COLORS['reset']} {stats['high']} high risk routes exposed")
        print(f"  {RISK_COLORS['medium']}[-]{COLORS['reset']} {stats['medium']} medium risk routes exposed")
        print(f"  {COLORS['green']}[+]{COLORS['reset']} {stats['low']} low risk routes exposed")
        print(f"  {COLORS['bold']}Total exposed: {stats['exposed']}/{stats['total']}{COLORS['reset']}\n")

        if args.output:
            export_txt(args.output, base_url, results, users, author_enumeration, stats)
            print(f"{COLORS['green']}[INFO]{COLORS['reset']} Output saved to {args.output}")

        if args.json:
            export_json(args.json, base_url, results, users, author_enumeration, stats)
            print(f"{COLORS['green']}[INFO]{COLORS['reset']} JSON saved to {args.json}")

    except KeyboardInterrupt:
        print(f"\n\n{COLORS['red']}[!]{COLORS['reset']} Scan interrupted by user.")
        sys.exit(0)


if __name__ == "__main__":
    main()