# Client Content Guide

Place your website content in the folders below. Use the same fragrance name in your catalogue and photo filenames so they are easy to match.

The catalogue currently uses **demo data**. See the [client content guide](../Documentation/Client_Content_Guide.md) for a practice change, the rebuild steps, and the checks required before launch.

- **Product_Catalogue** — Add each fragrance's name, description, size, price, currency, and collection. Mark new arrivals in the catalogue.
- **Product_Photography** — Put each fragrance's regular product photos in **Designer**, **Niche**, or **Inspired**, according to its collection.
- **Fragrance_Notes** — Add fragrance note descriptions and ingredient images in **Citrus**, **Floral**, **Woody**, **Spicy**, **Fruity**, **Amber**, **Musk**, **Gourmand**, or **Other**. Include the fragrance name with descriptions that apply to a specific product.
- **Campaign_Images** — Use **Hero** for main website banners, **New_Arrivals** for photos or banners created to announce new fragrances, and **Promotions** for sale banners and other offer graphics.
- **Promotions** — Edit the messages displayed above the website header in [announcements.csv](Promotions/announcements.csv).
- **Store_Information** — Add the store address, opening hours, phone or WhatsApp number, email address, and social media links.

## Product collections

The approved collections are **All Fragrances**, **New Arrivals**, **Designer**, **Niche**, and **Inspired**. **All Fragrances** uses the full catalogue. **New Arrivals** uses products marked as new in the catalogue. Both collections use the regular product photos already filed under **Designer**, **Niche**, or **Inspired**.

## Manage website announcements

Open [announcements.csv](Promotions/announcements.csv) in Excel and keep the column headings. Use one row per message.

| Column | What to enter |
| --- | --- |
| `Announcement_ID` | A unique ID for the row, such as `new-arrivals`. |
| `Message` | The wording customers will see. |
| `Is_Active` | `Yes` to enable the message or `No` to disable it. |
| `Start_Date` and `End_Date` | Optional dates in `YYYY-MM-DD` format. These use East Africa Time and include both dates. |
| `Display_Order` | A number such as `10` or `20`. Lower numbers appear first. |
| `Link_URL` | An optional link, such as `/collections/new-arrivals/` or `/products/dior-sauvage-eau-de-parfum/` once that product is published. Leave the cell blank for a text-only message. |

Save as **CSV UTF-8**. Ask the site maintainer to run the validation and rebuild the preview. After review, publish the rebuilt site to update the live announcement bar. Existing dates take effect automatically on the deployed site.
