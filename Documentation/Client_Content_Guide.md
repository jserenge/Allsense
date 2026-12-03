# Updating the ALLSENSE catalogue

Open [ALLSENSE_Product_Catalogue.xlsx](../Khadis_Content/Product_Catalogue/ALLSENSE_Product_Catalogue.xlsx) in Excel. Work in the five named sheets and keep their column headings. Use the dropdowns where available.

The current workbook is **demo data**. It includes sample prices, offers, availability, notes, and bottle personalization so you can practise the full shopping flow. Use sample customer details during demo checkout.

## Try one change and see it on the website

1. Open **Variants** and find the **10 ml** row for `dior-sauvage-eau-de-parfum`. Change its selling price to a test amount at or below the regular price. Keep the currency in Kenyan shillings.
2. Save and close Excel. From the `Khadi2.0` folder, run `py -3 -B Website/build.py --check`, then `py -3 -B Website/build.py`. Your site maintainer can run these for you.
3. Refresh the local product page. Verify the new price, sale badge and cart total. Restore the starting demo value after the exercise.

The local preview updates after rebuilding and refreshing. A hosted site also needs the new `Website/dist` files deployed.

## Add or update a fragrance

1. Add a row in **Products**. Give it a permanent **Product ID** using lowercase words joined by hyphens. Keep that ID when correcting a spelling, updating a photo, or changing a price. Other sheets and the product page use it to identify the fragrance.
2. Enter the confirmed name, fragrance house, collection, product type, description, and concentration where applicable. Select **Authentic decant** or **Inspired fragrance** after the product type is confirmed. If the client supplies a formulation ingredients list, enter it in **Formulation ingredients**.
3. Add one **Variants** row per bottle size. Select the Product ID, enter the size in millilitres and regular price in Kenyan shillings, and set availability to **Available** or **Sold out**. Add a unique **SKU** where you use stock codes. Enter a lower **Selling price (KSh)** for a discount or clear it to restore the regular price. The workbook’s **Discount %** is calculated for review, and the site uses the two prices to calculate the sale and amount saved.
4. Use **New arrival** or **Featured** to place the fragrance in the corresponding storefront section. All Fragrances draws from the active catalogue automatically.
5. Set **Personalization** to **Yes** where applicable. Enter the confirmed price per bottle, using **0** for an approved free dedication.
6. Leave the listing **Draft** during review. Once identity, type, collection, main photo, and the size, price, and stock information are confirmed, select **Confirmed** and **Active**. Use **Hidden** to take a listing out of both preview and the public catalogue.

Use **Short description** for a line on the collection card and **Description** for the product page. Use **Accords** for the scent character. Use **Formulation ingredients** only for a verified ingredient declaration supplied by the client.

## Add or replace photos

Put a square product photo in the appropriate **Designer**, **Niche**, or **Inspired** subfolder of [Product_Photography](../Khadis_Content/Product_Photography). For the standardized two-bottle image, keep the established filename ending `-allsense-10ml-v01.png`. Save an updated photo with `v02` and change **Main photo** to that new filename. The Product ID stays the same.

Enter photo paths relative to `Khadis_Content`. Include the folder name, for example `Product_Photography/Designer/dior-sauvage-eau-de-parfum-allsense-10ml-v01.png`. Enter optional **Gallery photos** paths separated by a vertical bar or a new line in the same cell.

For campaign images, place the file in the appropriate subfolder of [Campaign_Images](../Khadis_Content/Campaign_Images). In its [settings file](../Khadis_Content/Campaign_Images/campaigns.json), add a path to **hero** or **personalization** and a short description in the corresponding **Alt** field. An empty value uses the storefront fallback.

## Add fragrance notes

1. In **Notes_Library**, add each confirmed note once. Give it a permanent Note ID, name, and fragrance family.
2. If there is an ingredient image, save it in the matching family folder under [Fragrance_Notes](../Khadis_Content/Fragrance_Notes). Enter the relative path in **Ingredient image**. An empty image field shows the name as text.
3. In **Fragrance_Notes**, select the Product ID and Note ID, then choose **Top**, **Middle**, or **Base**. Use **Position** to control the order within a group. Each product can reuse the same note image from the library.

## Update promotions and contact information

- Manage the header messages in [announcements.csv](../Khadis_Content/Promotions/announcements.csv). Follow the [announcement instructions in the client README](../Khadis_Content/README.md#manage-website-announcements).
- Use the workbook **Promotions** sheet for product badges. Select the product or leave Product ID blank for a store-wide badge. Enter optional start and end dates, then set **Active** to **Yes**. Dates use East Africa Time and include the end date. Set discounted prices in **Variants** separately.
- Update [store.json](../Khadis_Content/Store_Information/store.json) for telephone, WhatsApp, email, address, opening hours, delivery information, and social links. Leave unsupplied details empty. Keep the WhatsApp number in international format with digits only. Keep `personalizationLimit` at 45 until the printer confirms the available space.

## Publish a change

1. Save and close the workbook or announcements CSV.
2. Ask the website maintainer to run the catalogue check and build described in the [website maintenance guide](Website_Maintenance.md).
3. Review the preview. Ask the maintainer to commit and push the approved workbook or other content changes to GitHub. Keep private working documents and customer details outside this repository.
4. Once hosting is connected to the repository, wait for the host to finish building the new commit. Open the changed product or announcement on the hosted site and check it against the workbook or CSV.

Before launching a live shop, replace sample prices, SKUs, notes, product types and offers with approved values. Disable or replace demo announcements and promotions, switch catalogue mode to `live`, and run production validation.

Tuscan Leather is a draft. The Inspired assignments and the identity of the unlabelled Gucci Bloom source bottle need confirmation. Gucci Bloom source is hidden during testing.
