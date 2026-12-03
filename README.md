# ALLSENSE storefront

ALLSENSE is a static fragrance storefront with catalogue browsing, search, bottle personalization, a shopping bag and WhatsApp checkout. The current catalogue uses demo products and prices for interactive client review.

## Project layout

```text
Brand_Assets/       Official logo files and design tokens
Documentation/      Client guide and deployment instructions
Khadis_Content/     Excel catalogue, images and store settings
Website/            Python build, HTML templates, CSS and JavaScript
requirements.txt    Pinned image optimization dependency
```

The build runs from the repository root so it can read `Khadis_Content` and `Brand_Assets`. The generated site lives in `Website/dist`.

## Build and preview

Use Python 3.12. From the repository root, create a virtual environment with `python3 -m venv .venv` and activate it with `source .venv/bin/activate`. In Windows PowerShell, use `py -3.12 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`.

```sh
python -m pip install -r requirements.txt
python -B Website/build.py --check --review
python -B Website/build.py --review
python -m http.server 8000 --bind 127.0.0.1 --directory Website/dist
```

Open [the local storefront](http://127.0.0.1:8000/). The review build includes Active demo listings, discourages search indexing and labels the prepared WhatsApp order as a test. For internal catalogue editing, run the build without `--review` to include Draft listings as well.

The production command is `python -B Website/build.py --production`. It requires approved catalogue content and `catalogueMode: live`. Add `--base-url` with the final HTTPS address to generate canonical URLs and a sitemap.

## Maintain content and plan hosting

- [Client guide for the catalogue and edits](Documentation/Client_Content_Guide.md)
- [Technical maintenance and deployment settings](Documentation/Website_Maintenance.md)
- [Client content folder guide](Khadis_Content/README.md)
