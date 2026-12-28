"""
All utility functions (previously static methods) for IP Lookup Utility.py
"""

import tkinter.messagebox as messagebox
import ipaddress
import requests

# (connect, read) timeouts in seconds. Without these, requests waits forever
# if a server accepts the connection but never replies (common on VPN IPs).
TIMEOUT = (5, 5)
IP_API_URL = "http://ip-api.com/json/"
IPWHOIS_URL = "https://ipwho.is/"


def is_valid_ip_address(address: str, ip_type: int) -> bool:
    try:
        if ip_type == 1:
            ipaddress.IPv4Address(address)
        elif ip_type == 2:
            ipaddress.IPv6Address(address)
        return True
    except ipaddress.AddressValueError:
        return False


def _lookup_ip_api(ip: str) -> dict:
    response = requests.get(IP_API_URL + ip, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def _lookup_ipwhois(ip: str) -> dict:
    """Query ipwho.is and convert the result to ip-api.com's field names."""
    response = requests.get(IPWHOIS_URL + ip, timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json()

    if not data.get("success"):
        return {"status": "fail", "message": data.get("message", "Unknown error"), "query": ip}

    connection = data.get("connection") or {}
    timezone = data.get("timezone") or {}
    return {
        "status": "success",
        "country": data.get("country"),
        "countryCode": data.get("country_code"),
        "region": data.get("region_code"),
        "regionName": data.get("region"),
        "city": data.get("city"),
        "zip": data.get("postal"),
        "lat": data.get("latitude"),
        "lon": data.get("longitude"),
        "timezone": timezone.get("id"),
        "isp": connection.get("isp"),
        "org": connection.get("org"),
        "as": f"AS{connection.get('asn')} {connection.get('org')}",
        "query": data.get("ip", ip),
    }


def get_ip_info(ip: str) -> dict:
    """Look up an IP with ip-api.com, falling back to ipwho.is if it fails."""
    errors = []
    for name, lookup in (("ip-api.com", _lookup_ip_api), ("ipwho.is", _lookup_ipwhois)):
        try:
            return lookup(ip)
        except (requests.RequestException, ValueError) as e:
            errors.append(f"{name}: {_describe_error(e)}")
    raise RuntimeError("No lookup service responded. If you are using a VPN, "
                       "try another server.\n\n" + "\n".join(errors))


def _describe_error(error: Exception) -> str:
    if isinstance(error, requests.Timeout):
        return "timed out"
    if isinstance(error, requests.HTTPError):
        code = error.response.status_code
        return "rate limit reached" if code == 429 else f"HTTP error {code}"
    if isinstance(error, requests.ConnectionError):
        return "could not connect"
    return "sent an invalid response"


def internet() -> bool:
    try:
        # Any reply means we are online, even a non-200 one (e.g. Google's
        # CAPTCHA page, which VPN users often get).
        requests.get("https://www.google.com", timeout=TIMEOUT)
        return True
    except requests.RequestException:
        messagebox.showerror("Error", "You are not connected to the internet.")
        return False


def format_json(json_data: dict) -> str:
    formatted_info = ""
    for key, value in json_data.items():
        formatted_info += f"{key}: {value}\n"
    return formatted_info