# huntWP/constants.py

COLORS = {
    "green": "\033[32m",
    "red": "\033[31m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "bold": "\033[1m",
    "reset": "\033[0m",
    "banner": "\033[38;2;0;178;169m",
}

# Routes to check with description and risk level
WP_ROUTES = [
    {
        "path": "/wp-login.php",
        "description": "Login page",
        "risk": "medium",
        "good_codes": [200],
    },
    {
        "path": "/wp-admin/",
        "description": "Admin panel",
        "risk": "medium",
        "good_codes": [200, 302],
    },
    {
        "path": "/xmlrpc.php",
        "description": "XML-RPC (brute force / pingback abuse)",
        "risk": "high",
        "good_codes": [200, 405, 406],
    },
    {
        "path": "/wp-cron.php",
        "description": "WP Cron (DoS risk)",
        "risk": "medium",
        "good_codes": [200],
    },
    {
        "path": "/wp-json/wp/v2/users",
        "description": "REST API user enumeration",
        "risk": "high",
        "good_codes": [200],
    },
    {
        "path": "/wp-json/wp/v2/posts",
        "description": "REST API posts",
        "risk": "low",
        "good_codes": [200],
    },
    {
        "path": "/wp-json/",
        "description": "REST API index (info disclosure)",
        "risk": "low",
        "good_codes": [200],
    },
    {
        "path": "/feed",
        "description": "RSS Feed (info disclosure)",
        "risk": "low",
        "good_codes": [200],
    },
    {
        "path": "/wp-sitemap.xml",
        "description": "Sitemap",
        "risk": "low",
        "good_codes": [200],
    },
    {
        "path": "/readme.html",
        "description": "Readme (exposes WP version)",
        "risk": "high",
        "good_codes": [200],
    },
    {
        "path": "/license.txt",
        "description": "License (exposes WP version)",
        "risk": "medium",
        "good_codes": [200],
    },
    {
        "path": "/wp-config.php",
        "description": "Config file (critical if exposed)",
        "risk": "critical",
        "good_codes": [200],
    },
    {
        "path": "/.env",
        "description": "Env file (critical if exposed)",
        "risk": "critical",
        "good_codes": [200],
    },
]

RISK_COLORS = {
    "critical": "\033[31m",    # red
    "high": "\033[38;5;208m",  # orange
    "medium": "\033[33m",      # yellow
    "low": "\033[32m",         # green
}

RISK_ORDER = ["critical", "high", "medium", "low"]

SUMMARY_TRUNCATE = 60

# Default request timeout in seconds
DEFAULT_TIMEOUT = 10
