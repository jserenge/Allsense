"""Read the client workbook and validate records before generating a storefront."""

from collections import defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from zipfile import ZipFile


SITE = Path(__file__).resolve().parent
CONTENT = SITE.parent / "Khadis_Content"
WORKBOOK = CONTENT / "Product_Catalogue" / "ALLSENSE_Product_Catalogue.xlsx"
SCHEMA = json.loads((SITE / "catalogue-schema.json").read_text(encoding="utf-8"))
SHEET_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
DOC_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
ID_PATTERN = r"[a-z0-9]+(?:-[a-z0-9]+)*"
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".avif"}
ANNOUNCEMENT_COLUMNS = (
    "Announcement_ID", "Message", "Is_Active", "Start_Date", "End_Date", "Display_Order", "Link_URL",
)


def text_runs(node):
    return "".join(part.text or "" for part in node.iter(SHEET_NS + "t"))


def cell_value(cell, shared):
    kind = cell.attrib.get("t", "n")
    value = cell.findtext(SHEET_NS + "v")
    if kind == "inlineStr":
        return text_runs(cell).strip()
    if kind == "e" or (value is None and cell.find(SHEET_NS + "f") is not None):
        raise ValueError(f"{cell.attrib['r']} contains an Excel error or an unsaved formula result.")
    if kind == "s":
        return shared[int(value)].strip()
    if value is None:
        return ""
    if kind == "b":
        return "Yes" if value == "1" else "No"
    return value.strip()


def open_workbook(path):
    """Allow read-only builds while Windows sync tools share the workbook."""
    try:
        return Path(path).open("rb")
    except PermissionError:
        if os.name != "nt":
            raise

    import ctypes
    from ctypes import wintypes
    from msvcrt import open_osfhandle

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel.CreateFileW
    create_file.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    create_file.restype = wintypes.HANDLE
    generic_read, share_read_write_delete, open_existing, normal_file = 0x80000000, 0x7, 3, 0x80
    handle = create_file(str(Path(path).absolute()), generic_read, share_read_write_delete,
                         None, open_existing, normal_file, None)
    if handle == ctypes.c_void_p(-1).value:
        raise OSError(ctypes.get_last_error(), "Could not open the workbook for shared reading", str(path))
    try:
        descriptor = open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except OSError:
        kernel.CloseHandle(wintypes.HANDLE(handle))
        raise
    return os.fdopen(descriptor, "rb")


def read_workbook(path):
    """Return rows keyed by their visible header text and the workbook date epoch."""
    with open_workbook(path) as stream, ZipFile(stream) as file:
        book = ET.fromstring(file.read("xl/workbook.xml"))
        relations = {
            item.attrib["Id"]: item.attrib["Target"]
            for item in ET.fromstring(file.read("xl/_rels/workbook.xml.rels"))
        }
        properties = book.find(SHEET_NS + "workbookPr")
        date1904 = properties is not None and properties.get("date1904") in ("1", "true")
        try:
            shared = [text_runs(item) for item in ET.fromstring(file.read("xl/sharedStrings.xml"))]
        except KeyError:
            shared = []
        sheet_paths = {}
        for sheet in book.find(SHEET_NS + "sheets"):
            target = relations[sheet.attrib[DOC_REL + "id"]]
            sheet_paths[sheet.attrib["name"]] = posixpath.normpath(
                target.lstrip("/") if target.startswith("/") else f"xl/{target}"
            )
        tables = {}
        for name, required in SCHEMA["sheets"].items():
            optional = SCHEMA["optionalColumns"].get(name, [])
            if name not in sheet_paths:
                raise ValueError(f"The workbook is missing the {name} worksheet.")
            mapping = None
            data_columns = None
            rows = []
            sheet = ET.fromstring(file.read(sheet_paths[name]))
            for row in sheet.find(SHEET_NS + "sheetData"):
                number = int(row.attrib["r"])
                if number < SCHEMA["headerRow"]:
                    continue
                try:
                    values = {}
                    for cell in row.findall(SHEET_NS + "c"):
                        column = re.match(r"[A-Z]+", cell.attrib["r"]).group()
                        if data_columns is None or column in data_columns:
                            values[column] = cell_value(cell, shared)
                except ValueError as error:
                    raise ValueError(f"{name}: {error}") from error
                if number == SCHEMA["headerRow"]:
                    duplicates = [label for label in required + optional if list(values.values()).count(label) > 1]
                    mapping = {value: column for column, value in values.items() if value}
                    missing = set(required) - mapping.keys()
                    if missing or duplicates:
                        raise ValueError(f"{name}, row {number}: restore the original column headings "
                                         f"(missing: {', '.join(sorted(missing)) or 'none'}; "
                                         f"duplicates: {', '.join(duplicates) or 'none'}).")
                    data_columns = {mapping[field] for field in required + optional if field in mapping}
                    continue
                if mapping is None:
                    raise ValueError(f"{name}: row {SCHEMA['headerRow']} must contain the column headings.")
                record = {key: values.get(mapping.get(key), "") for key in required + optional}
                if any(record.values()):
                    rows.append((f"{name}, row {number}", record))
            if mapping is None:
                raise ValueError(f"{name}: the column headings are missing.")
            tables[name] = rows
        epoch = date(1904, 1, 1) if date1904 else date(1899, 12, 30)
        return tables, epoch


def asset_url(path):
    return "media/" + path


def load_announcements(content):
    path = content / "Promotions" / "announcements.csv"
    if not path.is_file():
        return []
    issues, announcements, seen = [], [], set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file, strict=True)
        headings = rows.fieldnames or []
        if len(headings) != len(ANNOUNCEMENT_COLUMNS) or set(headings) != set(ANNOUNCEMENT_COLUMNS):
            raise ValueError("announcements.csv: keep the seven original column headings.")
        for row in rows:
            label = f"announcements.csv, line {rows.line_num}"
            if not any(row.values()):
                continue
            if None in row or None in row.values():
                issues.append(f"{label}: check that the row has seven fields. Put messages containing commas in quotes.")
                continue
            item = {key: value.strip() for key, value in row.items()}
            if not any(item.values()):
                continue
            identifier = item["Announcement_ID"]
            if not identifier or identifier in seen:
                issues.append(f"{label}: enter a unique Announcement_ID.")
            seen.add(identifier)
            flag = item["Is_Active"].lower()
            if flag not in {"yes", "no", "true", "false", "1", "0", ""}:
                issues.append(f"{label}: enter Yes or No in Is_Active.")
            active = flag in {"yes", "true", "1"}
            message = item["Message"]
            if active and not message:
                issues.append(f"{label}: enter a Message for the active announcement.")
            dates = [item["Start_Date"], item["End_Date"]]
            try:
                for value in filter(None, dates):
                    if date.fromisoformat(value).isoformat() != value:
                        raise ValueError
            except ValueError:
                issues.append(f"{label}: enter dates as YYYY-MM-DD or leave them empty.")
            if all(dates) and dates[0] > dates[1]:
                issues.append(f"{label}: End_Date must be on or after Start_Date.")
            order = item["Display_Order"]
            valid_order = re.fullmatch(r"[0-9]{1,9}", order)
            if order and not valid_order:
                issues.append(f"{label}: enter a nonnegative whole number in Display_Order.")
            raw_link = item["Link_URL"]
            link = raw_link.removeprefix("/")
            try:
                target = urlsplit(link)
                if (re.search(r"[\x00-\x20\x7f\\]", raw_link) or raw_link.startswith("//") or
                        (target.scheme and (target.scheme != "https" or not target.hostname))):
                    raise ValueError
            except ValueError:
                issues.append(f"{label}: use a site path or a complete HTTPS URL in Link_URL.")
            if active and message:
                announcements.append((int(order) if valid_order else 999999999,
                                      dict(id=identifier, message=message, start=dates[0], end=dates[1],
                                           link=link)))
    if issues:
        raise ValueError("\n".join(issues))
    return [item for _, item in sorted(announcements, key=lambda entry: entry[0])]


def load_catalogue(workbook=WORKBOOK, content=CONTENT, production=False, review=False):
    tables, epoch = read_workbook(workbook)
    content = content.resolve()
    errors, warnings = [], []
    assets = {}

    def choice(row, field, options, label, required=False):
        value = row[field]
        if value not in options and (value or required):
            errors.append(f"{label}: {field} must be one of {', '.join(options)}.")
            return ""
        return value

    def yes(row, field, label):
        return choice(row, field, SCHEMA["yesNo"], label) == "Yes"

    def identifier(value, label, field):
        if len(value) > 80 or not re.fullmatch(ID_PATTERN, value):
            errors.append(f"{label}: enter a {field} with lowercase words separated by hyphens.")
            return ""
        return value

    def number(value, label, field, minimum, maximum, digits, required=False):
        if not value:
            if required:
                errors.append(f"{label}: enter {field}.")
            return None
        try:
            parsed = Decimal(value)
            if parsed.is_finite() and minimum <= parsed <= maximum:
                scaled = parsed.scaleb(digits)
                if scaled == scaled.to_integral_value():
                    return int(scaled)
        except InvalidOperation:
            pass
        errors.append(f"{label}: {field} must be between {minimum} and {maximum}, with up to {digits} decimal places.")
        return None

    def image(value, folder, label):
        if not value:
            return ""
        path = PurePosixPath(value.replace("\\", "/"))
        if (not path.parts or path.parts[0] != folder or len(path.parts) < 2 or
                ".." in path.parts or path.suffix.lower() not in IMAGE_TYPES or
                any(char in value for char in ("?", "#", "%", ":"))):
            errors.append(f"{label}: use an image path starting with {folder}/ inside Khadis_Content.")
            return ""
        resolved = (content / path).resolve()
        if not resolved.is_relative_to(content):
            errors.append(f"{label}: image path points outside Khadis_Content.")
            return ""
        if not resolved.is_file():
            warnings.append(f"{label}: image is missing ({path.as_posix()}). Using the page fallback.")
            return ""
        relative = path.as_posix()
        assets[relative] = resolved
        return asset_url(relative)

    def read_config(relative, defaults):
        try:
            with (content / relative).open(encoding="utf-8-sig") as file:
                config = json.load(file)
            if not isinstance(config, dict):
                raise ValueError("use a JSON object.")
            return defaults | {key: config[key] for key in defaults if key in config}
        except FileNotFoundError:
            return defaults
        except ValueError as error:
            errors.append(f"{relative}: {error}")
            return defaults

    def date_value(value, label, field):
        if not value:
            return ""
        try:
            if re.fullmatch(r"\d{1,7}(?:\.0+)?", value):
                return (epoch + timedelta(days=int(Decimal(value)))).isoformat()
            if re.fullmatch(r"\d{4}-\d\d-\d\d", value):
                return date.fromisoformat(value).isoformat()
            if re.fullmatch(r"\d{4}-\d\d-\d\dT00:00:00(?:\.0+)?", value):
                return date.fromisoformat(value[:10]).isoformat()
        except (ValueError, OverflowError):
            pass
        errors.append(f"{label}: enter {field} as an Excel date or YYYY-MM-DD.")
        return ""

    store = read_config("Store_Information/store.json", dict(
        telephone="0708236755", whatsapp="254708236755", email="", address="", openingHours="",
        deliveryInformation="", socialLinks=[], catalogueMode="live", personalizationLimit=45,
        personalizationMethod="Bottle dedication",
    ))
    mode = store["catalogueMode"]
    if mode not in ("demo", "live"):
        errors.append("Store information: catalogueMode must be demo or live.")
    demo = mode == "demo"
    if demo and production:
        raise ValueError("Production builds are blocked in demo mode. Replace the demonstration data with approved content before changing catalogueMode to live.")
    if review and not demo:
        raise ValueError("Client review builds require demo mode. Use --production for the approved live catalogue.")
    if type(store["personalizationLimit"]) is not int or not 1 <= store["personalizationLimit"] <= 45:
        errors.append("Store information: personalizationLimit must be a whole number from 1 to 45.")

    products = {}
    for label, row in tables["Products"]:
        key = identifier(row["Product ID"], label, "Product ID")
        if not key:
            continue
        if key in products:
            errors.append(f"{label}: duplicate Product ID {key}.")
            continue
        name = row["Product name"]
        if not name:
            errors.append(f"{label}: enter the product name.")
        collection = choice(row, "Collection", SCHEMA["collections"], label, True)
        status = choice(row, "Listing status", SCHEMA["listingStatuses"], label) or "Draft"
        review_status = choice(row, "Review status", SCHEMA["reviewStatuses"], label)
        allowed_types = SCHEMA["productTypes"] + (["Decant (demo)"] if demo else [])
        product_type = choice(row, "Product type", allowed_types, label)
        personal = yes(row, "Personalization", label)
        personal_price = number(row["Personalization price (KSh)"], label, "Personalization price (KSh)", 0, 9999999, 2)
        active = status == "Active"
        if active and (not product_type or (not demo and review_status != "Confirmed")):
            errors.append(f"{label}: confirm the product identity and select its type before setting it Active.")
        if active and personal and personal_price is None:
            errors.append(f"{label}: enter the confirmed personalization price. Use 0 if there is no charge.")
        photos = [
            image(path.strip(), "Product_Photography", f"{label} gallery")
            for path in row["Gallery photos"].replace("\n", "|").split("|") if path.strip()
        ]
        main_photo = image(row["Main photo"], "Product_Photography", f"{label} main photo")
        if active and not main_photo:
            (errors if production or review else warnings).append(f"{label}: confirm the main product photo before publishing.")
        products[key] = dict(
            id=key, name=name, brand=row["Brand"], collection=collection, status=status,
            type=product_type, description=row["Description"], concentration=row["Concentration"],
            shortDescription=row["Short description"], accords=row["Accords"],
            image=main_photo,
            gallery=list(dict.fromkeys(photo for photo in photos if photo)),
            isNew=yes(row, "New arrival", label), featured=yes(row, "Featured", label),
            personalization=personal, personalizationPrice=personal_price,
            ingredients=row["Formulation ingredients"], variants=[], notes={layer: [] for layer in SCHEMA["layers"]},
        )
        if status == "Draft":
            warnings.append(f"{label}: {name} is a draft. Confirm the listing and add verified variant data before publication.")

    sized, used_skus = set(), set()
    for label, row in tables["Variants"]:
        key = row["Product ID"]
        if key not in products:
            errors.append(f"{label}: select an existing Product ID.")
            continue
        size = number(row["Size (ml)"], label, "Size (ml)", Decimal("0.1"), 10000, 1, True)
        regular = number(row["Regular price (KSh)"], label, "Regular price (KSh)", Decimal("0.01"), 9999999, 2)
        selling = number(row["Selling price (KSh)"], label, "Selling price (KSh)", Decimal("0.01"), 9999999, 2)
        availability = choice(row, "Availability", SCHEMA["availability"], label)
        if size is None:
            continue
        if (key, size) in sized:
            errors.append(f"{label}: this product already has a row for {size / 10:g} ml.")
            continue
        sized.add((key, size))
        price = selling if selling is not None else regular
        sku = row["SKU"] or f"{key}-{size / 10:g}ml"
        if len(sku) > 100 or sku.casefold() in used_skus:
            errors.append(f"{label}: enter a unique SKU of up to 100 characters.")
        used_skus.add(sku.casefold())
        if production and products[key]["status"] == "Active" and sku.casefold().startswith("demo-"):
            errors.append(f"{label}: replace the demonstration SKU and prices before publication.")
        if selling is not None and regular is None:
            errors.append(f"{label}: enter the regular price when a selling price is supplied.")
        if regular is not None and selling is not None and selling > regular:
            errors.append(f"{label}: selling price cannot exceed regular price.")
        if products[key]["status"] == "Active" and (not availability or price is None):
            errors.append(f"{label}: active variants need confirmed availability and a price.")
        on_sale = bool(regular and price is not None and price < regular)
        products[key]["variants"].append(dict(
            id=f"{size}ml10", sku=sku, size=size / 10, price=price, regularPrice=regular,
            availability=availability,
            onSale=on_sale, discount=round((regular - price) * 100 / regular, 1) if on_sale else 0,
            orderable=products[key]["status"] == "Active" and availability == "Available" and price is not None,
        ))
    for product in products.values():
        product["variants"].sort(key=lambda variant: variant["size"])
        if product["status"] == "Active" and not product["variants"]:
            errors.append(f"{product['id']}: add an approved variant before setting the listing Active.")

    library = {}
    for label, row in tables["Notes_Library"]:
        key = identifier(row["Note ID"], label, "Note ID")
        if not key:
            continue
        if key in library:
            errors.append(f"{label}: duplicate Note ID {key}.")
            continue
        if not row["Note name"]:
            errors.append(f"{label}: enter the note name.")
        family = choice(row, "Family", SCHEMA["families"], label, True)
        photo = image(row["Ingredient image"], "Fragrance_Notes", label)
        if photo and not photo.startswith(f"media/Fragrance_Notes/{family}/"):
            errors.append(f"{label}: store the note image in the {family} fragrance family folder.")
        library[key] = dict(id=key, name=row["Note name"], family=family, image=photo)

    seen_notes, assigned = set(), defaultdict(list)
    for label, row in tables["Fragrance_Notes"]:
        product, note = row["Product ID"], row["Note ID"]
        layer = choice(row, "Layer", SCHEMA["layers"], label, True)
        position = number(row["Position"], label, "Position", 1, 200, 0)
        if product not in products or note not in library:
            errors.append(f"{label}: select an existing Product ID and Note ID.")
            continue
        if not layer:
            continue
        if production and products[product]["status"] == "Active" and note.startswith("demo-"):
            errors.append(f"{label}: replace the demonstration note before publication.")
        if (product, layer, note) in seen_notes:
            errors.append(f"{label}: this note is already assigned to this product and layer.")
            continue
        seen_notes.add((product, layer, note))
        assigned[(product, layer)].append((position or 200, library[note]))
    for (product, layer), notes in assigned.items():
        products[product]["notes"][layer] = [note for _, note in sorted(notes, key=lambda pair: pair[0])]

    promotions, promotion_ids = [], set()
    for label, row in tables["Promotions"]:
        key = identifier(row["Promotion ID"], label, "Promotion ID")
        if not key:
            continue
        if key in promotion_ids:
            errors.append(f"{label}: duplicate Promotion ID {key}.")
            continue
        promotion_ids.add(key)
        target = row["Product ID"]
        if target and target not in products:
            errors.append(f"{label}: choose an existing Product ID or leave it blank.")
        start = date_value(row["Starts (EAT)"], label, "Starts (EAT)")
        end = date_value(row["Ends (EAT)"], label, "Ends (EAT)")
        if start and end and start > end:
            errors.append(f"{label}: the end date must be on or after the start date.")
        if yes(row, "Active", label):
            if not (row["Announcement"] or row["Badge"]):
                errors.append(f"{label}: add wording before activating the promotion.")
            promotions.append(dict(id=key, announcement=row["Announcement"], badge=row["Badge"],
                                   product=target, start=start, end=end))
            if production and key.startswith("demo-"):
                errors.append(f"{label}: disable or replace the demonstration promotion before publication.")

    campaigns = read_config("Campaign_Images/campaigns.json",
                            {"hero": "", "heroAlt": "", "personalization": "", "personalizationAlt": ""})
    for config in (campaigns, store):
        for key in config:
            if key not in ("socialLinks", "personalizationLimit") and not isinstance(config[key], str):
                errors.append(f"Content settings: {key} must be text.")
                config[key] = ""
    for key in ("hero", "personalization"):
        campaigns[key] = image(campaigns[key], "Campaign_Images", f"{key} campaign")
    if not re.fullmatch(r"[1-9]\d{7,14}", store["whatsapp"]):
        errors.append("Store information: WhatsApp must use international digits without a plus sign or spaces.")
    if store["telephone"] and not re.fullmatch(r"[+\d ()-]{7,24}", store["telephone"]):
        errors.append("Store information: enter a valid telephone number.")
    if store["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", store["email"]):
        errors.append("Store information: enter a valid email address.")
    if not isinstance(store["socialLinks"], list):
        errors.append("Store information: socialLinks must be a list.")
        store["socialLinks"] = []
    for item in store["socialLinks"]:
        if (not isinstance(item, dict) or not isinstance(item.get("label"), str) or
                not isinstance(item.get("url"), str) or not re.fullmatch(r"https://[^\s]+", item["url"])):
            errors.append("Store information: use a label and an HTTPS URL for each social link.")

    announcements = load_announcements(content)
    if production and any(item["id"].casefold().startswith("demo-") for item in announcements):
        errors.append("announcements.csv: disable or replace the demonstration announcements before publication.")
    if errors:
        raise ValueError("\n".join(errors))
    return dict(products=list(products.values()), promotions=promotions, announcements=announcements,
                campaigns=campaigns, store=store, assets=assets, warnings=warnings)
