# ALLSENSE website maintenance

## Project map

| Folder | Purpose |
| --- | --- |
| `Brand_Assets` | Official dark and light logo PNGs and visual design system |
| `Khadis_Content` | Client workbook, product photos, campaign images, note library, and store settings |
| `Website` | Storefront templates, workbook validator, build script, CSS, and JavaScript |
| `Website/dist` | Generated static site, including catalogue data and image assets |
| `Documentation` | Client and technical handover |

Build from the repository root. The application source is under `Website`, with sibling folders for client content and brand assets. The stack is Python, pre-rendered HTML, CSS, browser JavaScript and catalogue JSON. The Excel workbook is read directly by `Website/catalogue.py`.

## Validate and preview locally

Use Python 3.12. Create and activate the virtual environment from the repository root as described in the [README](../README.md), then run these commands.

```sh
python -m pip install -r requirements.txt
python -B Website/build.py --check --review
python -B Website/build.py --review
python -m http.server 8000 --bind 127.0.0.1 --directory Website/dist
```

Open [the local preview](http://127.0.0.1:8000/). The client review build includes Active demo listings and requires their main product photos. Use the command without `--review` to include Draft listings for internal editing. In demo mode every page shows a demo banner, the browser stores demo carts separately, and checkout prepares an explicitly labelled demo order. Checkout requires an active product and an available, priced variant. Cart selections are rechecked against the current catalogue.

The standard library handles catalogue validation and rendering. The pinned Pillow release in `requirements.txt` exports smaller WebP versions for grids and galleries. The original photograph is copied intact for full-size zoom. The browser uses WhatsApp Click to Chat for the order handoff and Google Fonts for Montserrat and Lato, with local fallback fonts. The site has no application environment variables, secrets, payment integration, database or runtime service.

## Build for production and deploy

Replace the demo workbook values, note references, and timed offers with approved content. Set `catalogueMode` to `live` in [store.json](../Khadis_Content/Store_Information/store.json). Production validation blocks demo mode, demonstration records used by active products, and active products missing their main photograph. Use the actual HTTPS address supplied by the hosting account.

```sh
python -B Website/build.py --check --production
python -B Website/build.py --production --base-url https://your-allsense-domain.example/
```

Serve the **contents of `Website/dist`** from a static host that maps directory routes to their `index.html`. Use `404.html` for missing routes. Every page is generated at its own path, so no SPA rewrite or server start command is needed.

Production includes only Active products and copies only media referenced by those pages and the approved campaigns. The optional production base URL adds canonical metadata and a sitemap. Page links support deployment in a subdirectory. Use `--check --workbook <path>` when reviewing a separate copy of the workbook.

## Hosting configuration for the next phase

| Setting | Client review value |
| --- | --- |
| Git branch | `main` |
| Host root | Repository root |
| Framework | Static site or Other |
| Install | `python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt` |
| Build | `.venv/bin/python -B Website/build.py --review` |
| Publish directory | `Website/dist` |
| Start command | None |
| Application environment variables | None |

**Render.** Create a Static Site, keep the root at the repository root, and join the Install and Build commands in the table with `&&` in its Build Command field. Set `SKIP_INSTALL_DEPS=true` for the explicit install step and use a build environment with Python 3.12. Publish `Website/dist`. [Render static-site settings](https://render.com/docs/static-sites)

**Vercel.** Select Other and keep the root at the repository root. Override Install Command, Build Command and Output Directory with the table values. Use Python 3.12 in the build environment and check that direct directory routes load on the first deployment. [Vercel build settings](https://vercel.com/docs/builds/configure-a-build) · [Vercel build image](https://vercel.com/docs/builds/build-image)

For a private review, use the host's access controls. The review build's indexing directives do not restrict access. To move to the live catalogue, approve the content, use the production command and check the deployed homepage, a direct product URL, and the WhatsApp handoff.

Once the chosen host is connected, enable deployment on pushes to `main`. Workbook, CSV, JSON and image changes made in OneDrive appear online after committing and pushing them, then completing the host build. Review the successful deployment before sharing the update. [Render deploys](https://render.com/docs/deploys) · [Vercel Git configuration](https://vercel.com/docs/project-configuration)

## Store operations

- The **Variants** sheet owns sizes, prices, discounts, and availability. The workbook **Promotions** sheet controls timed product badges. The header uses [announcements.csv](../Khadis_Content/Promotions/announcements.csv) in the content folder. Both date schedules use East Africa Time.
- To change available products, edit the [client catalogue](../Khadis_Content/Product_Catalogue/ALLSENSE_Product_Catalogue.xlsx), run the check and rebuild. Errors name the sheet and row to fix. The previous build remains available if validation or generation fails.
- On checkout, the site asks for name and delivery location and prepares a WhatsApp message with those details, sizes, line items, prices, discounts, dedications, and totals. The customer reviews and sends the message. ALLSENSE confirms stock, delivery charges, payment, and fulfilment on WhatsApp.
- The storefront uses a 45-character dedication limit pending confirmation of the physical print area. The workbook controls availability and the per-product fee. The shared product and cart editor renders an illustrative bottle label and passes the saved message and typography to WhatsApp checkout.
- The **Short description**, **Accords**, and **SKU** columns are optional for compatibility with earlier workbooks. The size-based fallback SKU is unique within the catalogue. **Discount %** is a calculated worksheet display. The build derives discount percentages from regular and selling prices directly.
- Before the first public deployment, confirm the product identities and collections, prices, availability, product types, and approved copy. Add fragrance notes, ingredient photos, and campaign assets when supplied. Add verified email, address, hours, social links, or delivery details through the existing content settings.

See the [client content guide](Client_Content_Guide.md) for steps to maintain listings and media.
