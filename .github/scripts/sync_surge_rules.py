#!/usr/bin/env python3
"""Sync and convert MetaCubeX/meta-rules-dat rulesets into Surge RULE-SET files."""

from __future__ import annotations

import ipaddress
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

BASE_URL = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta"
REPO_WEB_URL = "https://github.com/PANGPANGDigital/ProxyToolkit/tree/main/Surge/Rule/Auto"
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "Surge" / "Rule" / "Auto"

DOMAIN_RE = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9._-]*[a-zA-Z0-9])?$")


@dataclass(frozen=True)
class RuleSpec:
    """Declarative mapping from MetaCubeX sources to a Surge RULE-SET file."""

    name: str
    geosites: tuple[str, ...] = ()
    geoips: tuple[str, ...] = ()
    extra_rules: tuple[str, ...] = ()
    note: str = ""
    categories: tuple[str, ...] = field(default_factory=tuple)


RULE_SPECS: tuple[RuleSpec, ...] = (
    RuleSpec(name="Microsoft", geosites=("microsoft",)),
    RuleSpec(name="AdobeActivation", geosites=("adobe-activation",)),
    RuleSpec(name="Speedtest", geosites=("ookla-speedtest",)),
    RuleSpec(name="Steam", geosites=("steam",)),
    RuleSpec(name="OpenAI", geosites=("openai",)),
    RuleSpec(name="YouTube", geosites=("youtube",)),
    RuleSpec(name="Spotify", geosites=("spotify",)),
    RuleSpec(name="PayPal", geosites=("paypal",)),
    RuleSpec(name="Telegram", geosites=("telegram",), geoips=("telegram",)),
    RuleSpec(name="BiliBili", geosites=("bilibili",)),
    RuleSpec(name="Instagram", geosites=("instagram",)),
    RuleSpec(
        name="Apple",
        geosites=("apple",),
        extra_rules=("IP-CIDR,17.0.0.0/8,no-resolve",),
    ),
    RuleSpec(name="China", geosites=("cn",)),
    RuleSpec(name="Global", geosites=("geolocation-!cn",)),
)


def fetch_text(url: str, retries: int = 3, timeout: int = 30) -> str:
    """Fetch UTF-8 text from url with retry and HTML-error protection."""
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "ProxyToolkit-Surge-Rule-Sync/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"Unexpected HTTP {resp.status} for {url}")
                raw = resp.read()
            text = raw.decode("utf-8")
            stripped = text.lstrip().lower()
            if not stripped:
                raise RuntimeError(f"Empty response body for {url}")
            if stripped.startswith("<!doctype") or stripped.startswith("<html"):
                raise RuntimeError(f"Received HTML instead of rule list from {url}")
            return text
        except (urllib.error.URLError, TimeoutError, RuntimeError) as err:
            last_err = err
            if attempt < retries:
                time.sleep(2**attempt)
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def parse_geosite(text: str, source_name: str) -> tuple[set[str], set[str]]:
    """Convert MetaCubeX geosite .list lines into Surge DOMAIN and DOMAIN-SUFFIX sets."""
    domains: set[str] = set()
    suffixes: set[str] = set()
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        if line.startswith("+."):
            host = line[2:]
            target = suffixes
        else:
            host = line
            target = domains
        if not DOMAIN_RE.match(host):
            raise ValueError(
                f"Unsupported geosite syntax in {source_name}:{lineno}: {line!r}"
            )
        target.add(host)

    if not domains and not suffixes:
        raise ValueError(f"No domain rules parsed from geosite {source_name}")
    return domains, suffixes


def parse_geoip(text: str, source_name: str) -> tuple[set[str], set[str]]:
    """Convert MetaCubeX geoip .list lines into Surge IP-CIDR and IP-CIDR6 sets."""
    v4: set[str] = set()
    v6: set[str] = set()
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        try:
            net = ipaddress.ip_network(line, strict=False)
        except ValueError as err:
            raise ValueError(
                f"Invalid CIDR in geoip {source_name}:{lineno}: {line!r}"
            ) from err
        if net.version == 4:
            v4.add(str(net))
        else:
            v6.add(str(net))

    if not v4 and not v6:
        raise ValueError(f"No IP rules parsed from geoip {source_name}")
    return v4, v6


def render_rule_file(spec: RuleSpec) -> str:
    """Download, convert, validate, and render a Surge RULE-SET file."""
    domains: set[str] = set()
    suffixes: set[str] = set()
    ipv4_cidrs: set[str] = set()
    ipv6_cidrs: set[str] = set()
    sources: list[str] = []

    for gs in spec.geosites:
        url = f"{BASE_URL}/geo/geosite/{gs}.list"
        d, s = parse_geosite(fetch_text(url), f"geosite/{gs}.list")
        domains.update(d)
        suffixes.update(s)
        sources.append(f"geo/geosite/{gs}.list")

    for gi in spec.geoips:
        url = f"{BASE_URL}/geo/geoip/{gi}.list"
        v4, v6 = parse_geoip(fetch_text(url), f"geoip/{gi}.list")
        ipv4_cidrs.update(v4)
        ipv6_cidrs.update(v6)
        sources.append(f"geo/geoip/{gi}.list")

    body_lines: list[str] = []
    body_lines.extend(f"DOMAIN,{d}" for d in sorted(domains))
    body_lines.extend(f"DOMAIN-SUFFIX,{s}" for s in sorted(suffixes))
    body_lines.extend(f"IP-CIDR,{c},no-resolve" for c in sorted(ipv4_cidrs))
    body_lines.extend(f"IP-CIDR6,{c},no-resolve" for c in sorted(ipv6_cidrs))
    body_lines.extend(spec.extra_rules)

    extra_v4 = sum(1 for r in spec.extra_rules if r.startswith("IP-CIDR,"))
    extra_v6 = sum(1 for r in spec.extra_rules if r.startswith("IP-CIDR6,"))
    total_v4 = len(ipv4_cidrs) + extra_v4
    total_v6 = len(ipv6_cidrs) + extra_v6

    header = [
        f"# NAME: {spec.name}",
        f"# SOURCE: MetaCubeX/meta-rules-dat@meta ({', '.join(sources)})",
        f"# REPO: {REPO_WEB_URL}",
    ]
    if domains:
        header.append(f"# DOMAIN: {len(domains)}")
    if suffixes:
        header.append(f"# DOMAIN-SUFFIX: {len(suffixes)}")
    if total_v4:
        header.append(f"# IP-CIDR: {total_v4}")
    if total_v6:
        header.append(f"# IP-CIDR6: {total_v6}")
    header.append(f"# TOTAL: {len(body_lines)}")

    return "\n".join(header + body_lines) + "\n"


def atomic_write(path: Path, content: str) -> bool:
    """Write content atomically via temp file; return True if file changed."""
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    tmp_path = path.with_name(f".{path.name}.tmp")
    tmp_path.write_text(content, encoding="utf-8", newline="\n")
    os.replace(tmp_path, path)
    return True


def main() -> int:
    # Render and validate all rulesets in memory before writing any file.
    rendered: dict[Path, str] = {}
    for spec in RULE_SPECS:
        content = render_rule_file(spec)
        target = OUTPUT_DIR / f"{spec.name}.list"
        rendered[target] = content
        print(f"Prepared {spec.name}.list ({content.count(chr(10))} lines)")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    changed_count = 0
    for path, content in rendered.items():
        if atomic_write(path, content):
            changed_count += 1
            print(f"Updated {path.relative_to(OUTPUT_DIR.parents[2])}")

    print(f"Done. {changed_count}/{len(rendered)} files updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
