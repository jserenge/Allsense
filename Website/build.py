"""Validate catalogue edits and build a self-contained, static ALLSENSE site."""

import argparse
from csv import Error as CsvError
import json
from pathlib import Path
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import urlsplit
from xml.sax.saxutils import escape
from zipfile import BadZipFile

from catalogue import SITE, WORKBOOK, load_catalogue
from templates import BRAND_LOGOS, COLLECTIONS, Storefront

try:
    from PIL import Image
except ImportError:
    Image = None


def write(root, name, contents):
    file = root / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(contents, encoding="utf-8")


def copy(root, name, source):
    file = root / name
    file.parent.mkdir(parents=True, exist_ok=True)
    copyfile(source, file)


def used_images(data):
    """Publish only images referenced by the current storefront."""
    result = {data["campaigns"][key] for key in ("hero", "personalization")}
    for product in data["products"]:
        result.add(product["image"])
        result.update(product["gallery"])
        for notes in product["notes"].values():
            result.update(note["image"] for note in notes)
    return result - {""}


def media(root, data):
    thumbnails = {}
    for filename, _, _ in BRAND_LOGOS.values():
        copy(root, f"media/brand/{filename}", SITE.parent / "Brand_Assets" / filename)
    used = used_images(data)
    for relative, source in data["assets"].items():
        address = f"media/{relative}"
        if address not in used:
            continue
        copy(root, address, source)
        if Image is None:
            continue
        widths = (480, 960, 1440) if not relative.startswith("Fragrance_Notes/") else (192,)
        try:
            with Image.open(source) as picture:
                picture.load()
                sizes = {}
                for width in widths:
                    if width >= picture.width:
                        continue
                    thumbnail = picture.copy()
                    thumbnail.thumbnail((width, round(width * picture.height / picture.width)), Image.Resampling.LANCZOS)
                    address_small = f"media/resized/{relative}.{width}.webp"
                    target = root / address_small
                    target.parent.mkdir(parents=True, exist_ok=True)
                    thumbnail.save(target, "WEBP", quality=85, method=4)
                    sizes[thumbnail.width] = address_small
                thumbnails[address] = sizes
        except (OSError, ValueError) as error:
            print(f"Image optimization skipped for {relative}: {error}", file=sys.stderr)
    return thumbnails


def generate(root, data, production, base_url):
    root.mkdir()
    thumbnails = media(root, data)
    storefront = Storefront(data, thumbnails, not production, base_url)
    pages = {
        "": storefront.home(),
        "cart/": storefront.cart(),
        "contact/": storefront.contact(),
    }
    for slug, label in COLLECTIONS:
        pages[f"collections/{slug}/"] = storefront.collection(slug, label)
    for product in data["products"]:
        pages[f'products/{product["id"]}/'] = storefront.product(product)
    for route, contents in pages.items():
        write(root, route + "index.html", contents)
    write(root, "404.html", storefront.not_found())
    for name in ("styles.css", "shop.js", "personalization-bottle.svg"):
        copy(root, f"assets/{name}", SITE / "assets" / name)
    public = {
        key: data[key] for key in ("products", "promotions", "announcements", "store")
    }
    public["thumbnails"] = {path: variants.get(480, path) for path, variants in thumbnails.items()}
    write(root, "data/catalogue.json", json.dumps(public, ensure_ascii=False, separators=(",", ":")))
    robots = "User-agent: *\nDisallow: /\n"
    if production:
        robots = "User-agent: *\nDisallow: /cart/\n"
    if production and base_url:
        links = "".join(f"<url><loc>{escape(base_url + route)}</loc></url>" for route in pages if route != "cart/")
        write(root, "sitemap.xml",
              f'<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{links}</urlset>')
        robots += f"Sitemap: {base_url}sitemap.xml\n"
    write(root, "robots.txt", robots)
    write(root, ".allsense-build", "Generated ALLSENSE storefront. Edit client content or Website sources.\n")
    return len(pages)


def rename_build(source, destination):
    for attempt in range(5):
        try:
            source.rename(destination)
            return
        except OSError as error:
            if attempt == 4 or getattr(error, "winerror", None) not in {5, 32}:
                raise
            sleep(0.25 * (attempt + 1))


def build(data, production, base_url, review=False):
    eligible = {"Active"} if production or review else {"Active", "Draft"}
    data["products"] = [p for p in data["products"] if p["status"] in eligible]
    published = {p["id"] for p in data["products"] if p["status"] == "Active"}
    data["promotions"] = [p for p in data["promotions"] if not p["product"] or p["product"] in published]
    output = SITE / "dist"
    if output.exists() and (output.is_symlink() or not (output / ".allsense-build").is_file()):
        raise ValueError(f"Move the existing {output} aside before building. It is not generated by this project.")
    with TemporaryDirectory(prefix=".dist-stage-", dir=SITE) as temp:
        staged = Path(temp) / "site"
        previous = Path(temp) / "previous"
        paths = generate(staged, data, production, base_url)
        if output.exists():
            rename_build(output, previous)
        try:
            rename_build(staged, output)
        except OSError:
            if previous.exists():
                rename_build(previous, output)
            raise
    mode = "production" if production else "client review" if review else "local preview"
    print(f"Built {paths} pages and {len(data['products'])} products for {mode} in {output}")
    if Image is None:
        print("Pillow is unavailable. The site uses lazy-loaded original photos.")
    if production and not published:
        print("No products are Active. The production catalogue is empty.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate the workbook and announcements without changing the site")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--review", action="store_true", help="Build the Active demo catalogue for client review")
    mode.add_argument("--production", action="store_true", help="Build only client-approved Active listings")
    parser.add_argument("--base-url", default="", help="Canonical site URL, for example https://shop.example.com/")
    parser.add_argument("--workbook", type=Path, default=WORKBOOK, help="Path to a catalogue copy to check or build")
    args = parser.parse_args()
    try:
        base_url = ""
        if args.base_url:
            parsed = urlsplit(args.base_url)
            if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.query or parsed.fragment:
                raise ValueError("Use a complete HTTP(S) URL for --base-url.")
            base_url = args.base_url.rstrip("/") + "/"
        data = load_catalogue(args.workbook, production=args.production, review=args.review)
        for warning in data["warnings"]:
            print(f"Review: {warning}")
        if args.check:
            print(f"Validated {len(data['products'])} product records and {len(data['announcements'])} enabled announcements.")
        else:
            build(data, args.production, base_url, review=args.review)
    except (ValueError, OSError, BadZipFile, CsvError) as error:
        parser.exit(1, f"Build stopped.\n{error}\n")


if __name__ == "__main__":
    main()
