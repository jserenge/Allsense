const root = new URL("../", import.meta.url);
const statusRegion = document.querySelector("#store-status");
const shillings = new Intl.NumberFormat("en-KE", { maximumFractionDigits: 0 });
const fractionalShillings = new Intl.NumberFormat("en-KE", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const escapeTable = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const html = value => String(value ?? "").replace(/[&<>"']/g, char => escapeTable[char]);
const href = path => new URL(path, root).href;
const ksh = cents => "KSh " + (cents % 100 ? fractionalShillings : shillings).format(cents / 100);
const millilitres = size => size + " ml";
const count = value => Math.min(99, Math.max(1, Number.parseInt(value, 10) || 1));
const dedicationStyles = { "classic-italic": "Classic italic", "modern-minimal": "Modern minimal" };

function dedicationSelection(message = "", typography = "classic-italic") {
  const text = typeof message === "string" && message.trim() ? message : "";
  return { message: text, typography: typography === "modern-minimal" ? typography : "classic-italic" };
}

function announce(text) {
  statusRegion.textContent = "";
  requestAnimationFrame(() => { statusRegion.textContent = text; });
}

function openDialog(id) {
  const dialog = document.getElementById(id);
  if (dialog && !dialog.open) dialog.showModal();
}

document.addEventListener("click", event => {
  const opener = event.target.closest("[data-open-dialog]");
  const closer = event.target.closest("[data-close-dialog]");
  if (opener) openDialog(opener.dataset.openDialog);
  if (closer) closer.closest("dialog")?.close();
  if (event.target instanceof HTMLDialogElement) {
    const { top, right, bottom, left } = event.target.getBoundingClientRect();
    if (event.clientX < left || event.clientX > right || event.clientY < top || event.clientY > bottom) {
      event.target.close();
    }
  }
});

function onHorizontalSwipe(element, changeSlide) {
  let start;
  element.addEventListener("touchstart", event => {
    start = event.touches.length === 1 ? event.touches[0] : null;
  }, { passive: true });
  element.addEventListener("touchend", event => {
    if (!start) return;
    const finish = event.changedTouches[0];
    const horizontal = finish.clientX - start.clientX;
    const vertical = finish.clientY - start.clientY;
    start = null;
    if (Math.abs(horizontal) > 45 && Math.abs(horizontal) > Math.abs(vertical) * 1.3) {
      if (event.cancelable) event.preventDefault();
      changeSlide(horizontal < 0 ? 1 : -1);
    }
  }, { passive: false });
  element.addEventListener("touchcancel", () => { start = null; }, { passive: true });
}

function setupGallery(gallery) {
  const stage = gallery.querySelector(".gallery-stage");
  const slides = [...stage.querySelectorAll(".gallery-slide")];
  const thumbs = [...gallery.querySelectorAll("[data-slide]")];
  const progress = gallery.querySelector("[data-slide-count]");
  const zoom = document.querySelector(".zoom-image");
  let current = 0;

  function show(index) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, position) => { slide.hidden = position !== current; });
    thumbs.forEach((thumb, position) => thumb.setAttribute("aria-pressed", String(position === current)));
    progress.textContent = (current + 1) + " / " + slides.length;
  }

  gallery.addEventListener("click", event => {
    const step = event.target.closest("[data-gallery-step]");
    const thumb = event.target.closest("[data-slide]");
    const zoomButton = event.target.closest("[data-zoom]");
    if (step) show(current + Number(step.dataset.galleryStep));
    if (thumb) show(Number(thumb.dataset.slide));
    if (zoomButton) {
      const photo = new Image();
      photo.src = zoomButton.dataset.zoom;
      photo.alt = zoomButton.dataset.alt;
      photo.tabIndex = 0;
      photo.setAttribute("role", "button");
      photo.setAttribute("aria-label", "Toggle image magnification");
      photo.setAttribute("aria-pressed", "false");
      const toggle = () => {
        const enlarged = zoom.classList.toggle("is-enlarged");
        photo.setAttribute("aria-pressed", String(enlarged));
      };
      photo.addEventListener("click", toggle);
      photo.addEventListener("keydown", event => {
        if (["Enter", " "].includes(event.key)) {
          event.preventDefault();
          toggle();
        }
      });
      zoom.classList.remove("is-enlarged");
      zoom.replaceChildren(photo);
      openDialog("zoom-dialog");
    }
  });
  gallery.addEventListener("keydown", event => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    show(current + (event.key === "ArrowLeft" ? -1 : 1));
    if (event.target.closest(".gallery-thumbs")) thumbs[current].focus();
  });
  onHorizontalSwipe(stage, step => show(current + step));
}

document.querySelectorAll("[data-gallery]").forEach(setupGallery);

function setupCollection() {
  const filter = document.getElementById("collection-filter");
  if (!filter) return;
  const sort = document.getElementById("collection-sort");
  const grid = document.querySelector(".collection-page .product-grid");
  const cards = [...grid.querySelectorAll("[data-product-card]")];
  const result = document.getElementById("collection-count");
  const empty = document.getElementById("filter-empty");

  function compare(a, b) {
    if (sort.value.startsWith("price-")) {
      if (a.dataset.price === "" || b.dataset.price === "") {
        return Number(a.dataset.price === "") - Number(b.dataset.price === "");
      }
      const direction = sort.value === "price-asc" ? 1 : -1;
      return direction * (Number(a.dataset.price) - Number(b.dataset.price));
    }
    if (sort.value === "name") return a.dataset.name.localeCompare(b.dataset.name);
    const key = sort.value === "new" ? "new" : "featured";
    return Number(b.dataset[key] === "true") - Number(a.dataset[key] === "true");
  }

  function update() {
    let visible = 0;
    for (const card of [...cards].sort(compare)) {
      card.hidden = filter.value !== "all" && card.dataset[filter.value] !== "true";
      if (!card.hidden) visible += 1;
      grid.append(card);
    }
    result.textContent = visible + (visible === 1 ? " fragrance" : " fragrances");
    empty.hidden = visible !== 0;
  }
  filter.addEventListener("change", update);
  sort.addEventListener("change", update);
  update();
}

setupCollection();

function cartItem(row, products) {
  const product = products.get(row.productId);
  const variant = product?.variants.find(candidate => candidate.id === row.variantId);
  const selection = dedicationSelection(row.message, row.typography);
  return {
    productId: row.productId, variantId: row.variantId,
    productName: product?.name ?? row.productName ?? "", sku: variant?.sku ?? row.sku ?? "",
    size: variant?.size ?? row.size ?? null, unitPrice: variant?.price ?? row.unitPrice ?? null,
    quantity: count(row.quantity), personalized: Boolean(selection.message), ...selection,
  };
}

function loadCart(cartKey, products) {
  try {
    const rows = JSON.parse(localStorage.getItem(cartKey) || "[]");
    if (!Array.isArray(rows)) return [];
    return rows.filter(row => row && typeof row.productId === "string" && typeof row.variantId === "string")
      .map(row => cartItem(row, products));
  } catch {
    return [];
  }
}

function setupShop(data) {
  const products = new Map(data.products.map(product => [product.id, product]));
  const bag = document.getElementById("bag-dialog");
  const demo = data.store.catalogueMode === "demo";
  const limit = data.store.personalizationLimit;
  const cartKey = demo ? "allsense-demo-cart-v1" : "allsense-cart-v1";
  const customer = { name: "", location: "" };
  const editPersonalization = setupPersonalizationEditor();
  let cart = loadCart(cartKey, products);

  function whatsapp(text) {
    return "https://wa.me/" + data.store.whatsapp + "?text=" + encodeURIComponent(text);
  }

  function thumb(product) {
    if (!product?.image) return "";
    const image = href(data.thumbnails[product.image] || product.image);
    return '<img src="' + html(image) + '" alt="" loading="lazy" decoding="async">';
  }

  function saveCart() {
    try {
      localStorage.setItem(cartKey, JSON.stringify(cart));
    } catch {
      announce("Your browser cannot save the shopping bag across pages.");
    }
    renderCart();
  }

  function add(product, variant, quantity, personalization) {
    if (!product || !variant?.orderable) return false;
    const selection = product.personalization && product.personalizationPrice !== null
      ? dedicationSelection(personalization?.message, personalization?.typography) : dedicationSelection();
    if (selection.message.length > limit) return false;
    const existing = cart.find(item => item.productId === product.id &&
      item.variantId === variant.id && item.message === selection.message && item.typography === selection.typography);
    if (existing && existing.quantity + quantity > 99) {
      announce("This line already holds the maximum of 99 bottles.");
      return false;
    }
    if (existing) existing.quantity += quantity;
    else cart.push(cartItem({ productId: product.id, variantId: variant.id, quantity, ...selection }, products));
    saveCart();
    announce(product.name + " added to your shopping bag.");
    openDialog("bag-dialog");
    return true;
  }

  function lines() {
    return cart.map(item => {
      const product = products.get(item.productId);
      const variant = product?.variants.find(candidate => candidate.id === item.variantId);
      const personalizationAvailable = product?.personalization && product.personalizationPrice !== null;
      const canOrder = Boolean(variant?.orderable && (!item.message || (personalizationAvailable && item.message.length <= limit)));
      const unit = variant?.price ?? 0;
      const base = variant?.regularPrice ?? unit;
      const fee = item.message && personalizationAvailable ? product.personalizationPrice : 0;
      return {
        ...item, product, variant, canOrder, personalizationAvailable, unit, base, fee,
        discount: (base - unit) * item.quantity, total: (unit + fee) * item.quantity,
      };
    });
  }

  function totals(lines) {
    return lines.filter(line => line.canOrder).reduce((sum, line) => ({
      subtotal: sum.subtotal + line.base * line.quantity,
      discounts: sum.discounts + line.discount,
      personalization: sum.personalization + line.fee * line.quantity,
      total: sum.total + line.total,
    }), { subtotal: 0, discounts: 0, personalization: 0, total: 0 });
  }

  function orderMessage(details, summary, recipient) {
    const kes = cents => ksh(cents).replace("KSh ", "KES ");
    const order = ["Hello ALLSENSE,", "", "I would like to place the following order:", "", "ORDER DETAILS", ""];
    if (demo) order.unshift("DEMO TEST ORDER — DO NOT FULFIL", "");
    for (const [index, line] of details.entries()) {
      const { name, brand } = line.product;
      const title = brand && !name.toLowerCase().includes(brand.toLowerCase()) ? brand + " " + name : name;
      order.push((index + 1) + ". " + title,
        "SKU: " + line.variant.sku,
        "Size: " + millilitres(line.variant.size),
        "Quantity: " + line.quantity,
        "Unit price: " + kes(line.unit));
      if (line.discount) order.push("Line discount: " + kes(line.discount));
      if (line.message) {
        order.push("Personalized message: " + line.message);
        order.push("Typography: " + dedicationStyles[line.typography]);
        order.push("Personalization per bottle: " + kes(line.fee));
      }
      order.push("Line total: " + kes(line.total), "");
    }
    order.push("Product subtotal: " + kes(summary.subtotal), "Personalization: " + kes(summary.personalization),
      "Discount: " + kes(summary.discounts), "Total: " + kes(summary.total), "", "CUSTOMER DETAILS", "",
      "Name: " + recipient.name, "Delivery location: " + recipient.location, "",
      "Please confirm availability, delivery charges and payment instructions.");
    return order.join("\n");
  }

  function rowHtml(line, index) {
    const { product, variant } = line;
    const name = product?.name || line.productName || "Fragrance no longer listed";
    const title = product ? '<a href="' + href("products/" + product.id + "/") + '">' + html(name) + "</a>" : html(name);
    const price = variant?.price === null || !variant ? "" : '<p class="line-price">' +
      (line.discount ? "<s>" + ksh(line.base) + "</s> " : "") + ksh(line.unit) + " per bottle</p>";
    const savings = line.discount ? '<p class="muted">Discount ' + ksh(line.discount) + "</p>" : "";
    const dedication = line.message ? `<p>Dedication: <span>${html(line.message)}</span></p><p class="muted">${dedicationStyles[line.typography]}</p>` : "";
    const editor = line.personalizationAvailable && variant
      ? `<button type="button" class="edit-dedication" data-edit-dedication="${index}" aria-haspopup="dialog" aria-controls="personalization-dialog">${line.message ? "Edit personalization" : "Add a dedication"}</button>`
      : line.message ? `<button type="button" class="edit-dedication" data-remove-stale-dedication="${index}">Remove dedication</button>` : "";
    return `<article class="cart-line">
      <div class="cart-line-photo">${thumb(product)}</div>
      <div class="cart-line-details">
        <h3>${title}</h3>${line.size ? '<p class="muted">' + html(millilitres(line.size)) + ' · SKU ' + html(line.sku) + '</p>' : ''}
        ${price}${savings}${line.fee ? '<p class="muted">Personalization ' + ksh(line.fee) + ' per bottle</p>' : ''}
        ${line.canOrder ? '<p>Line total <strong>' + ksh(line.total) + '</strong></p>' : '<p class="muted">Unavailable for checkout. Remove this item or review its dedication.</p>'}
        ${dedication || editor ? `<div class="cart-dedication">${dedication}${editor}</div>` : ""}
        <div class="cart-line-controls">
          <div class="cart-qty">
            <button type="button" data-cart-change="-1" data-line="${index}" aria-label="Decrease quantity for ${html(name)}"${line.quantity === 1 ? ' disabled' : ''}>−</button>
            <span aria-label="Quantity">${line.quantity}</span>
            <button type="button" data-cart-change="1" data-line="${index}" aria-label="Increase quantity for ${html(name)}"${line.quantity === 99 ? ' disabled' : ''}>+</button>
          </div>
          <button type="button" class="remove-line" data-remove-line="${index}">Remove</button>
        </div>
      </div>
    </article>`;
  }

  function renderCart() {
    const details = lines();
    const summary = totals(details);
    const itemCount = cart.reduce((sum, item) => sum + item.quantity, 0);
    for (const badge of document.querySelectorAll("[data-cart-count]")) {
      badge.hidden = !itemCount;
      badge.textContent = itemCount;
      badge.closest("button").setAttribute("aria-label", "Shopping bag, " + itemCount + (itemCount === 1 ? " item" : " items"));
    }
    const browse = '<a class="button button-outline" href="' + href("collections/all-fragrances/") + '">Continue shopping</a>';
    const empty = '<p class="empty-state">Your shopping bag is empty.</p><div class="resume-shopping">' + browse + '</div>';
    const ready = details.length > 0 && details.every(line => line.canOrder);
    const checkout = ready
      ? `<form class="checkout-details" data-checkout-form>
          <label>Name<input name="name" autocomplete="name" maxlength="100" value="${html(customer.name)}" required></label>
          <label>Delivery location<input name="location" autocomplete="address-level2" maxlength="160" value="${html(customer.location)}" required></label>
          <button class="button" type="submit" data-checkout>Proceed to WhatsApp Checkout</button>
        </form>`
      : '<button class="button" type="button" disabled>Proceed to WhatsApp Checkout</button>';
    const personal = summary.personalization ? '<div><dt>Personalization</dt><dd>' + ksh(summary.personalization) + '</dd></div>' : "";
    const content = details.length ? `
      <div class="cart-lines">${details.map(rowHtml).join("")}</div>
      <div class="cart-summary">
        <dl><div><dt>Order subtotal</dt><dd>${ksh(summary.subtotal)}</dd></div>
        <div><dt>Total discounts</dt><dd>${ksh(summary.discounts)}</dd></div>${personal}
        <div class="cart-total"><dt>Order total</dt><dd>${ksh(summary.total)}</dd></div></dl>
        <p class="muted">${ready ? (demo ? "Use sample customer details for the demo order." : "Confirm availability, delivery charges, and payment with ALLSENSE on WhatsApp.") : "Only available items are included in these totals."}</p>
        <div class="cart-actions">${checkout}${browse}</div>
      </div>` : empty;
    document.querySelectorAll("[data-cart-view]").forEach(mount => {
      mount.innerHTML = content;
      if (mount.dataset.cartView === "drawer" && details.length) {
        const cartLink = document.createElement("a");
        cartLink.href = href("cart/");
        cartLink.className = "text-link";
        cartLink.textContent = "View shopping bag";
        mount.querySelector(".cart-actions").append(cartLink);
      }
    });
  }

  document.addEventListener("click", event => {
    const quick = event.target.closest("[data-quick-add]");
    const change = event.target.closest("[data-cart-change]");
    const remove = event.target.closest("[data-remove-line]");
    const edit = event.target.closest("[data-edit-dedication]");
    const removeDedication = event.target.closest("[data-remove-stale-dedication]");
    if (quick) {
      const product = products.get(quick.dataset.quickAdd);
      add(product, product?.variants.find(variant => variant.id === quick.dataset.variant), 1);
    }
    if (change && cart[change.dataset.line]) {
      const mount = change.closest("[data-cart-view]");
      const direction = Number(change.dataset.cartChange);
      const item = cart[change.dataset.line];
      item.quantity = count(item.quantity + direction);
      saveCart();
      const updated = mount.querySelector('[data-line="' + change.dataset.line + '"][data-cart-change="' + direction + '"]:not(:disabled)');
      (updated || mount.querySelector('[data-remove-line="' + change.dataset.line + '"]'))?.focus();
    }
    if (remove && cart[remove.dataset.removeLine]) {
      const mount = remove.closest("[data-cart-view]");
      cart.splice(Number(remove.dataset.removeLine), 1);
      saveCart();
      mount.querySelector("button:not(:disabled), a")?.focus();
      announce("Item removed from your shopping bag.");
    }
    if (edit && cart[edit.dataset.editDedication]) {
      const item = cart[edit.dataset.editDedication];
      const mount = edit.closest("[data-cart-view]");
      editPersonalization(item.size, item, selection => updateDedication(item, mount, selection));
    }
    if (removeDedication && cart[removeDedication.dataset.removeStaleDedication]) {
      updateDedication(cart[removeDedication.dataset.removeStaleDedication], removeDedication.closest("[data-cart-view]"), dedicationSelection());
    }
  });

  function updateDedication(item, mount, selection) {
    const index = cart.indexOf(item);
    if (index === -1) {
      announce("Your shopping bag changed. Reopen the item to edit it.");
      return;
    }
    Object.assign(item, selection, { personalized: Boolean(selection.message) });
    saveCart();
    (mount.querySelector(`[data-edit-dedication="${index}"]`) || mount.querySelector(`[data-remove-line="${index}"]`))?.focus();
    announce(selection.message ? "Personalization updated." : "Personalization removed.");
  }

  document.addEventListener("submit", event => {
    const checkout = event.target.closest("[data-checkout-form]");
    if (checkout) {
      event.preventDefault();
      const details = lines();
      if (!details.length || !details.every(line => line.canOrder)) {
        announce("Some items are unavailable. Update the shopping bag before checkout.");
        renderCart();
        return;
      }
      for (const field of ["name", "location"]) {
        const input = checkout.elements[field];
        customer[field] = input.value.trim();
        input.setCustomValidity(customer[field] ? "" : "Enter " + (field === "name" ? "your name." : "a delivery location."));
      }
      if (checkout.reportValidity()) {
        window.open(whatsapp(orderMessage(details, totals(details), customer)), "_blank", "noopener,noreferrer");
      }
      return;
    }
  });

  document.addEventListener("input", event => {
    const field = event.target;
    if (field.closest("[data-checkout-form]")) customer[field.name] = field.value;
    if (field.closest("[data-checkout-form]")) field.setCustomValidity("");
  });

  window.addEventListener("storage", event => {
    if (event.key === cartKey || event.key === null) {
      cart = loadCart(cartKey, products);
      renderCart();
    }
  });
  bag.addEventListener("close", () => { document.querySelector(".bag-button")?.focus(); });
  renderCart();
  setupBuying(products, add, editPersonalization);
  setupSearch(data.products, thumb);
  setupPromotions(data.announcements, data.promotions);
  setupContact(whatsapp);
}

function setupPersonalizationEditor() {
  const dialog = document.getElementById("personalization-dialog");
  const form = dialog.querySelector("form");
  const field = form.elements.dedication;
  const preview = dialog.querySelector("[data-dedication-preview]");
  const counter = dialog.querySelector("[data-dedication-count]");
  const capacity = dialog.querySelector("[data-preview-capacity]");
  const remove = dialog.querySelector("[data-remove-personalization]");
  let onSave;

  function fitDedication() {
    if (!dialog.open) return;
    const area = preview.parentElement;
    const available = area.clientHeight - 6;
    let size = 23;
    preview.style.fontSize = size + "px";
    while (size > 12.5 && preview.getBoundingClientRect().height > available) {
      size -= .5;
      preview.style.fontSize = size + "px";
    }
  }

  function render() {
    const selection = dedicationSelection(field.value, form.elements.typography.value);
    counter.textContent = field.value.length + " / " + field.maxLength;
    preview.textContent = selection.message || "Your dedication";
    preview.classList.toggle("classic-dedication", selection.typography === "classic-italic");
    fitDedication();
  }

  function complete(selection) {
    dialog.close();
    onSave(selection);
  }

  field.addEventListener("input", () => {
    field.setCustomValidity("");
    render();
  });
  form.addEventListener("change", render);
  form.addEventListener("click", event => {
    const suggestion = event.target.closest("[data-dedication]");
    if (!suggestion) return;
    field.value = suggestion.dataset.dedication;
    field.dispatchEvent(new Event("input"));
  });
  form.addEventListener("submit", event => {
    event.preventDefault();
    const selection = dedicationSelection(field.value, form.elements.typography.value);
    if (selection.message && selection.message.length <= field.maxLength) {
      complete(selection);
    } else {
      field.setCustomValidity(`Enter a dedication of up to ${field.maxLength} characters.`);
      field.reportValidity();
    }
  });
  remove.addEventListener("click", () => complete(dedicationSelection()));
  new ResizeObserver(fitDedication).observe(preview.parentElement);

  return (size, current, save) => {
    onSave = save;
    field.value = current.message;
    field.setCustomValidity("");
    form.elements.typography.value = current.typography;
    capacity.textContent = millilitres(size);
    remove.hidden = !current.message;
    openDialog(dialog.id);
    dialog.scrollTop = 0;
    render();
    document.fonts.ready.then(fitDedication);
  };
}

function setupBuying(products, add, editPersonalization) {
  const form = document.querySelector("[data-buy-form]");
  if (!form) return;
  const product = products.get(form.dataset.buyForm);
  if (!product) return;
  const submit = form.querySelector("button[type=submit]");
  const feedback = form.querySelector("[data-buy-feedback]");
  const quantity = form.elements.quantity;
  const personalize = form.querySelector("[data-product-personalization]");
  const selectedDedication = form.querySelector("[data-personalization-selection]");
  let personalization = dedicationSelection();
  const current = () => product.variants.find(variant => variant.id === form.elements.variant?.value);

  function update() {
    const variant = current();
    const regular = document.querySelector("[data-variant-regular]");
    const discount = document.querySelector("[data-variant-discount]");
    const sku = document.querySelector("[data-variant-sku]");
    const stock = product.status === "Active" ? variant?.availability : "";
    document.querySelector("[data-variant-price]").textContent = variant?.price != null ? ksh(variant.price) : "Price to be confirmed";
    document.querySelector("[data-variant-stock]").textContent = stock || "Availability to be confirmed";
    sku.hidden = !variant;
    sku.textContent = variant ? "SKU " + variant.sku : "";
    regular.hidden = discount.hidden = !variant?.onSale;
    if (variant?.onSale) {
      regular.textContent = ksh(variant.regularPrice);
      discount.textContent = variant.discount ? "Save " + variant.discount + "%" : "Sale";
    }
    submit.disabled = !variant?.orderable;
    if (personalize) personalize.disabled = submit.disabled;
    submit.textContent = variant?.orderable ? "Add to bag" : "Ordering unavailable";
    feedback.textContent = variant?.orderable ? "" :
      (stock === "Sold out" ? "This size is sold out." : "Ordering opens once product details are confirmed.");
  }

  form.addEventListener("change", update);
  personalize?.addEventListener("click", () => {
    editPersonalization(current().size, personalization, selection => {
      personalization = selection;
      selectedDedication.hidden = !selection.message;
      selectedDedication.textContent = selection.message
        ? `${selection.message} · ${dedicationStyles[selection.typography]}` : "";
      personalize.textContent = selection.message ? "Edit personalization" : "Personalize your bottle";
      announce(selection.message ? "Personalization saved." : "Personalization removed.");
    });
  });
  form.addEventListener("click", event => {
    const step = event.target.closest("[data-quantity-step]");
    if (step) quantity.value = count(Number(quantity.value) + Number(step.dataset.quantityStep));
  });
  form.addEventListener("submit", event => {
    event.preventDefault();
    if (!add(product, current(), count(quantity.value), personalization)) {
      feedback.textContent = "This selection could not be added. Check the bottle size and quantity.";
    }
  });
  update();
}

function setupSearch(products, thumb) {
  const dialog = document.getElementById("search-dialog");
  const input = document.getElementById("shop-search");
  const output = document.getElementById("search-results");
  const searchable = products.map(product => ({
    product,
    text: [product.name, product.brand, product.collection, product.concentration, product.shortDescription,
      product.description, product.accords, ...Object.values(product.notes).flat().map(note => note.name)]
      .join(" ").toLocaleLowerCase(),
  }));

  function search() {
    const terms = input.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) {
      output.textContent = "Enter a fragrance name, brand, or note.";
      return;
    }
    const found = searchable.filter(item => terms.every(term => item.text.includes(term))).slice(0, 20);
    output.innerHTML = found.length ? found.map(({ product }) =>
      '<a href="' + href("products/" + product.id + "/") + '">' + thumb(product) +
      '<span><b>' + html(product.name) + '</b><small>' + html(product.brand || product.collection) + '</small></span></a>'
    ).join("") : "<p>No fragrances match your search.</p>";
  }
  input.addEventListener("input", search);
  input.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      event.preventDefault();
      dialog.close();
    }
  });
  dialog.addEventListener("close", () => { input.value = ""; search(); });
  search();
}

function withinDates(items, today) {
  return items.filter(item => (!item.start || item.start <= today) && (!item.end || today <= item.end));
}

function updatePromotionBadges(promotions) {
  document.querySelectorAll("[data-promotion-badge]").forEach(badge => {
    const id = badge.closest("[data-product-card]")?.dataset.productCard ||
      badge.closest(".product-info")?.querySelector("[data-buy-form]")?.dataset.buyForm;
    const promotion = promotions.find(promo => promo.badge && (promo.product === id || !promo.product));
    badge.hidden = !promotion;
    badge.textContent = promotion?.badge || "";
  });
}

function setupPromotions(announcements, promotions) {
  const bar = document.querySelector(".announcement");
  const message = bar.querySelector(".announcement-message");
  const text = bar.querySelector("[data-announcement-text]");
  const link = bar.querySelector("[data-announcement-link]");
  const controls = [...bar.querySelectorAll("[data-announcement-step]")];
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const canHover = matchMedia("(hover: hover)");
  let current, animation, timer, badgeDate;

  function render(step = 0) {
    const today = new Date(Date.now() + 3 * 60 * 60 * 1000).toISOString().slice(0, 10);
    if (badgeDate !== today) {
      updatePromotionBadges(withinDates(promotions, today));
      badgeDate = today;
    }
    const eligible = withinDates(announcements, today);
    bar.hidden = eligible.length === 0;
    controls.forEach(control => { control.hidden = eligible.length < 2; });
    if (!eligible.length) {
      current = undefined;
      return false;
    }
    const index = eligible.findIndex(item => item.id === current?.id);
    const next = eligible[index < 0 ? 0 : (index + step + eligible.length) % eligible.length];
    if (next === current) return false;
    const linkHadFocus = document.activeElement === link;
    link.hidden = !next.link;
    text.hidden = Boolean(next.link);
    if (next.link) {
      link.href = href(next.link);
      link.textContent = next.message;
    } else {
      link.removeAttribute("href");
      text.textContent = next.message;
      if (linkHadFocus && eligible.length > 1) controls[step < 0 ? 0 : 1].focus();
    }
    animation?.cancel();
    if (current && !reducedMotion.matches) {
      animation = message.animate(
        [{ opacity: .25, transform: "translateX(" + (step * 4) + "px)" }, { opacity: 1, transform: "none" }],
        { duration: 210, easing: "ease-out" },
      );
    }
    current = next;
    return true;
  }

  function schedule() {
    clearInterval(timer);
    timer = setInterval(() => {
      const paused = (canHover.matches && bar.matches(":hover")) || bar.contains(document.activeElement) ||
        document.hidden || reducedMotion.matches;
      render(paused ? 0 : 1);
    }, 5000);
  }

  function navigate(step) {
    if (render(step)) announce(current.message);
    schedule();
  }

  for (const control of controls) control.addEventListener("click", () => navigate(Number(control.dataset.announcementStep)));
  bar.addEventListener("keydown", event => {
    if (controls[0].hidden || !["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault();
    navigate(event.key === "ArrowLeft" ? -1 : 1);
  });
  onHorizontalSwipe(bar, navigate);
  render();
  schedule();
}

function setupContact(whatsapp) {
  const form = document.querySelector("#contact-form");
  if (!form) return;
  const topic = new URL(location.href).searchParams.get("topic");
  if ([...form.elements.topic.options].some(option => option.value === topic)) {
    form.elements.topic.value = topic;
  }
  form.addEventListener("submit", event => {
    event.preventDefault();
    const fields = new FormData(form);
    const text = ["Hello ALLSENSE,", "", String(fields.get("topic")), "", String(fields.get("message")),
      "", "Name: " + fields.get("name"), fields.get("phone") ? "Phone: " + fields.get("phone") : ""];
    window.open(whatsapp(text.join("\n").trim()), "_blank", "noopener,noreferrer");
  });
}

try {
  const response = await fetch(href("data/catalogue.json"));
  if (!response.ok) throw new Error("Catalogue data is unavailable.");
  setupShop(await response.json());
} catch (error) {
  const message = "The catalogue controls could not load. Refresh to try again.";
  document.querySelectorAll("[data-cart-view], #search-results").forEach(mount => { mount.textContent = message; });
  announce(message);
  console.error(error);
}
