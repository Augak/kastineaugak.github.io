#!/usr/bin/env python3
"""Build and validate the canonical XML sitemap for the GitHub Pages site.

Only HTML pages with one canonical URL on this site are eligible. Pages marked
noindex are excluded, and canonical duplicates (including AMP aliases) collapse
into one URL. Unique page-specific Open Graph images are retained in the image
sitemap; images reused across canonical pages are treated as site-wide artwork.
No network access or third-party packages are required.
"""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

SITE_BASE_URL = "https://augak.github.io/kastineaugak.github.io/"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"
SKIP_DIRS = {".git", ".github", "node_modules", ".venv", "venv"}


class PageMetadataParser(HTMLParser):
    """Extract canonical, robots, and Open Graph image metadata."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.canonicals: list[str] = []
        self.robots_directives: list[str] = []
        self.og_images: list[str] = []
        self.og_titles: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value for key, value in attrs}
        if tag.lower() == "link":
            rel = (values.get("rel") or "").lower().split()
            href = values.get("href")
            if "canonical" in rel and href:
                self.canonicals.append(href.strip())
        elif tag.lower() == "meta":
            name = (values.get("name") or "").lower()
            prop = (values.get("property") or "").lower()
            content = (values.get("content") or "").strip()
            if name in {"robots", "googlebot"} and content:
                self.robots_directives.append(content.lower())
            if prop == "og:image" and content:
                self.og_images.append(content)
            if prop == "og:title" and content:
                self.og_titles.append(content)


def parse_page_metadata(path: Path) -> PageMetadataParser:
    parser = PageMetadataParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser


def is_indexable_site_url(candidate: str, base_url: str) -> bool:
    """Return true only for clean HTTPS URLs inside this project-site prefix."""
    resolved = urljoin(base_url, candidate)
    parsed = urlsplit(resolved)
    base = urlsplit(base_url)
    if parsed.scheme != "https" or parsed.netloc.lower() != base.netloc.lower():
        return False
    if parsed.query or parsed.fragment:
        return False
    base_path = base.path if base.path.endswith("/") else base.path + "/"
    return parsed.path.startswith(base_path)


def is_site_image_url(candidate: str, base_url: str) -> bool:
    """Accept image URLs hosted within this site's HTTPS project path."""
    resolved = urljoin(base_url, candidate)
    parsed = urlsplit(resolved)
    base = urlsplit(base_url)
    if parsed.scheme != "https" or parsed.netloc.lower() != base.netloc.lower():
        return False
    if parsed.fragment:
        return False
    base_path = base.path if base.path.endswith("/") else base.path + "/"
    return parsed.path.startswith(base_path)


def canonical_from_metadata(
    metadata: PageMetadataParser, path: Path, base_url: str
) -> str | None:
    if any(
        "noindex" in {part.strip() for part in directive.split(",")}
        for directive in metadata.robots_directives
    ):
        return None
    if len(metadata.canonicals) != 1:
        if len(metadata.canonicals) > 1:
            raise ValueError(
                f"{path}: expected at most one canonical link, found {len(metadata.canonicals)}"
            )
        return None

    candidate = urljoin(base_url, metadata.canonicals[0])
    if not is_indexable_site_url(candidate, base_url):
        return None
    return candidate


def canonical_for_file(path: Path, base_url: str) -> str | None:
    """Return the eligible canonical URL for one HTML file, if any."""
    return canonical_from_metadata(parse_page_metadata(path), path, base_url)


def discover_sitemap_data(
    root: Path, base_url: str = SITE_BASE_URL
) -> tuple[list[str], dict[str, list[tuple[str, str | None]]]]:
    """Find canonical URLs and unique, page-specific image metadata."""
    base_url = base_url.rstrip("/") + "/"
    page_images: dict[str, dict[str, set[str]]] = {}
    image_pages: dict[str, set[str]] = {}

    for path in sorted(root.rglob("*.html")):
        relative_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in relative_parts):
            continue
        metadata = parse_page_metadata(path)
        canonical = canonical_from_metadata(metadata, path, base_url)
        if not canonical:
            continue

        page_images.setdefault(canonical, {})
        title = metadata.og_titles[0] if len(metadata.og_titles) == 1 else None
        for candidate in metadata.og_images:
            image_url = urljoin(canonical, candidate)
            if not is_site_image_url(image_url, base_url):
                continue
            titles = page_images[canonical].setdefault(image_url, set())
            if title:
                titles.add(title)
            image_pages.setdefault(image_url, set()).add(canonical)

    base_home = base_url.rstrip("/") + "/"
    urls = sorted(page_images, key=lambda url: (url != base_home, url))
    unique_images = {
        image_url for image_url, pages in image_pages.items() if len(pages) == 1
    }
    images_by_url: dict[str, list[tuple[str, str | None]]] = {}
    for url in urls:
        entries = []
        for image_url in sorted(page_images[url]):
            if image_url not in unique_images:
                continue
            titles = page_images[url][image_url]
            title = next(iter(titles)) if len(titles) == 1 else None
            entries.append((image_url, title))
        if entries:
            images_by_url[url] = entries
    return urls, images_by_url


def discover_urls(root: Path, base_url: str = SITE_BASE_URL) -> list[str]:
    """Find unique canonical URLs from all eligible HTML files below root."""
    return discover_sitemap_data(root, base_url)[0]


def render_sitemap(
    urls: list[str],
    images_by_url: dict[str, list[tuple[str, str | None]]] | None = None,
) -> str:
    ET.register_namespace("", SITEMAP_NS)
    ET.register_namespace("image", IMAGE_NS)
    root = ET.Element(f"{{{SITEMAP_NS}}}urlset")
    images_by_url = images_by_url or {}
    for location in urls:
        url_node = ET.SubElement(root, f"{{{SITEMAP_NS}}}url")
        ET.SubElement(url_node, f"{{{SITEMAP_NS}}}loc").text = location
        for image_url, image_title in images_by_url.get(location, []):
            image_node = ET.SubElement(url_node, f"{{{IMAGE_NS}}}image")
            ET.SubElement(image_node, f"{{{IMAGE_NS}}}loc").text = image_url
            if image_title:
                ET.SubElement(image_node, f"{{{IMAGE_NS}}}title").text = image_title
    ET.indent(root, space="  ")
    body = ET.tostring(root, encoding="unicode", xml_declaration=True)
    return body + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--base-url", default=SITE_BASE_URL)
    parser.add_argument(
        "--check", action="store_true", help="fail if the committed sitemap is stale"
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    output = (args.output or root / "sitemap.xml").resolve()
    if not root.is_dir():
        parser.error(f"site root does not exist: {root}")

    try:
        urls, images_by_url = discover_sitemap_data(root, args.base_url)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Sitemap generation failed: {exc}", file=sys.stderr)
        return 2

    if not urls:
        print("Sitemap generation found no eligible canonical pages.", file=sys.stderr)
        return 2

    expected = render_sitemap(urls, images_by_url)
    if args.check:
        try:
            current = output.read_text(encoding="utf-8")
        except OSError:
            current = ""
        if current != expected:
            display_path = output.relative_to(root) if output.is_relative_to(root) else output
            print(
                f"{display_path} is stale. Run: python3 scripts/build_sitemap.py",
                file=sys.stderr,
            )
            return 1
        print(f"Sitemap is current: {len(urls)} canonical URLs.")
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(expected, encoding="utf-8")
    image_count = sum(len(images) for images in images_by_url.values())
    print(
        f"Wrote {output}: {len(urls)} canonical URLs, {image_count} page-specific images."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
