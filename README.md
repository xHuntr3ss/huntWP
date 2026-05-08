# huntWP

![Python](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square)
![License](https://img.shields.io/badge/license-GPLv3-green?style=flat-square)
![Version](https://img.shields.io/badge/version-2.1-orange?style=flat-square)

> CLI tool for WordPress security assessment. Detects exposed sensitive routes and user enumeration via REST API (with summary and full output modes).

---

## Installation

Install dependencies:

```bash
pip install requests urllib3
```

Clone the repo into your tools folder:

```bash
git clone https://github.com/xHuntr3ss/huntWP.git
```

Add the alias to your `.bashrc` / `.zshrc`:

```bash
alias huntWP='PYTHONPATH=/path/to/Tools python -m huntWP.cli'
```

Reload your shell:

```bash
source ~/.bashrc  # or ~/.zshrc
```

> Replace `/path/to/Tools` with the folder **containing** the `huntWP/` directory, not inside it.

---

## Usage / Examples

```
huntWP -u <URL> [options]
```

| Flag | Description |
|------|-------------|
| `-u`, `--url` | Target URL *(required)* |
| `-H`, `--header` | Custom HTTP header, e.g. `"Authorization: Bearer token"` |
| `--cookie` | Cookies, e.g. `"sessionid=abc"` |
| `--no-verify` | Disable SSL certificate verification |
| `--timeout` | Request timeout in seconds *(default: 10)* |
| `--proxy` | Proxy URL, e.g. `http://127.0.0.1:8080` |
| `--output FILE` | Save output to a plain text file |
| `--json FILE` | Export results to JSON |

**Basic scan:**
```bash
huntWP -u https://target.com
```

**Through Burp Suite:**
```bash
huntWP -u https://target.com --proxy http://127.0.0.1:8080 --no-verify
```

**With custom headers and cookie:**
```bash
huntWP -u https://target.com -H "Authorization: Bearer token" --cookie "sessionid=abc"
```

**Export results:**
```bash
huntWP -u https://target.com --json results.json --output results.txt
```

---

## Output Modes

### Default Mode
Compact table sorted by risk level. Clean for screenshots.

![default mode](https://raw.githubusercontent.com/xHuntr3ss/xHuntr3ss-assets/refs/heads/main/huntWP/huntWP-default-mode2.png)

---

## Changelog

### v2.1
- Extracted `parse_args()` as standalone function for cleaner separation of concerns
- Added `build_session_kwargs()` to centralize HTTP session parameters (headers, cookies, proxy, SSL, timeout)
- Added `KeyboardInterrupt` handler — clean exit on Ctrl+C instead of traceback
- Fixed `export_json()` to output compact format instead of pretty-print

---

## Contributing

Found a new WP route worth tracking? Found a bug? PRs are welcome.

1. Fork the repo
2. Create your branch: `git checkout -b feature/my-thing`
3. Commit your changes: `git commit -m 'add: my thing'`
4. Push and open a PR

---

*created by [@xHuntr3ss](https://github.com/xHuntr3ss)*
