---
name: "ALLSENSE Minimalist Fragrance Design System"
description: "A monochromatic, editorial luxury design system for ALLSENSE, pairing Milky White, Soft Ash, and Charcoal Black with Montserrat and Lato."
---

## Overview

ALLSENSE is a contemporary Kenyan fragrance boutique offering curated signature scents and bespoke bottle personalization ("A memory in every note."). The design system embodies **quiet editorial minimalism**: generous whitespace, architectural grid alignment, restrained monochromatic surfaces, and crisp typographic hierarchy that lets the natural amber, rose, and glass tones of the fragrance photography provide visual richness.

Target audience: discerning fragrance enthusiasts and gift-givers in Kenya seeking accessible luxury, individuality, and personal expression through custom bottle dedications.

## Colors

The palette is strictly monochromatic, built around three core brand tones and two supporting neutrals. No loud accent hues, gold gradients, or decorative semantic colors are used.

- **Milky White (`#FAF9F6`)**: Primary website background and studio product canvas.
- **Soft Ash (`#E7E7E5`)**: Secondary surface for the announcement bar, collection cards, subtle hover states, and footer/panel contrast.
- **Charcoal Black (`#242424`)**: Primary ink for headings, navigation tabs, primary buttons, and active states.
- **Muted Text (`#666666`)**: Secondary descriptions, fragrance inspiration references, strikethrough prices, and metadata.
- **Subtle Border (`#D8D8D6`)**: Hairline 1px dividers, form field outlines, and structural grid separators.

```yaml
colors:
  milky-white: "#FAF9F6"
  on-milky-white: "#242424"
  soft-ash: "#E7E7E5"
  on-soft-ash: "#242424"
  charcoal-black: "#242424"
  on-charcoal-black: "#FAF9F6"
  muted-text: "#666666"
  subtle-border: "#D8D8D6"
  primary: "#242424"
  on-primary: "#FAF9F6"
  surface: "#FAF9F6"
  on-surface: "#242424"
  surface-container: "#E7E7E5"
  on-surface-variant: "#666666"
  outline: "#D8D8D6"
  error: "#BA1A1A"
  on-error: "#FFFFFF"
```

## Logo placement

| Logo asset | Placement | Background |
| --- | --- | --- |
| `Elegant Allsense Monogram Logo-1.png` | Desktop and mobile header, mobile navigation drawer, and light brand surfaces | Milky White `#FAF9F6` |
| `Ivory Allsense Memory Logo-2.png` | Footer and dark brand surfaces | Charcoal Black `#242424` |

Use the supplied transparent PNG for each surface. Keep its proportions and the full monogram, wordmark, and tagline visible. The website trims the empty margins in the display frame and uses the original PNG pixels.

## Typography

ALLSENSE uses a strict two-font system: **Montserrat** for structural, editorial, and interactive moments (headings, navigation tabs, buttons, promotional announcements, category labels, product titles), and **Lato** for all reading, descriptive, pricing, form, and cart copy. Do not introduce decorative serif fonts or additional typefaces.

```yaml
typography:
  display-lg:
    fontFamily: "Montserrat"
    fontSize: 48px
    fontWeight: 500
    lineHeight: 56px
    letterSpacing: 1.5px
  display-lg-mobile:
    fontFamily: "Montserrat"
    fontSize: 30px
    fontWeight: 500
    lineHeight: 36px
    letterSpacing: 1px
  headline-lg:
    fontFamily: "Montserrat"
    fontSize: 32px
    fontWeight: 500
    lineHeight: 40px
    letterSpacing: 1px
  headline-md:
    fontFamily: "Montserrat"
    fontSize: 24px
    fontWeight: 500
    lineHeight: 32px
    letterSpacing: 0.75px
  headline-sm:
    fontFamily: "Montserrat"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0.5px
  title-md:
    fontFamily: "Montserrat"
    fontSize: 15px
    fontWeight: 500
    lineHeight: 22px
    letterSpacing: 0.4px
  title-sm:
    fontFamily: "Montserrat"
    fontSize: 13px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0.5px
  label-lg:
    fontFamily: "Montserrat"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 1.4px
  label-md:
    fontFamily: "Montserrat"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 1.2px
  label-sm:
    fontFamily: "Montserrat"
    fontSize: 10px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 1.2px
  body-lg:
    fontFamily: "Lato"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 26px
    letterSpacing: 0px
  body-md:
    fontFamily: "Lato"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Lato"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.2px
```

## Layout & Spacing

The desktop layout uses a **Fixed-Max-Width Grid** (`max-w-[1440px]`, inner content `max-w-[1320px]`) with 12 columns and 24px gutters. Mobile (`390px`) uses a 4-column fluid grid with 16px page margins and 12px gutters, collapsing four-column product grids to two columns (`grid-cols-2`). Spacing follows a strict 4px/8px base rhythm.

```yaml
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  2xl: 48px
  3xl: 64px
  section: 80px
```

## Elevation & Depth

Surfaces rely on **tonal contrast and hairline borders** (`1px solid #D8D8D6`) rather than drop shadows. Product photography sits cleanly on Milky White or Soft Ash studio backgrounds with natural, subtle studio shadows inherent to the photography itself. Overlays (search, cart drawer, mobile menu) use a clean Charcoal Black scrim (`bg-charcoal-black/40`) without backdrop blur.

## Shapes

Architectural, crisp geometry defines ALLSENSE. Buttons, product cards, input fields, and promotional badges use sharp or minimal corner radii (`0px` to `2px`), avoiding overly rounded pill buttons or soft consumer-app cards. Circular radius (`9999px`) is reserved solely for the compact shopping bag count badge and small fragrance note indicators.

```yaml
rounded:
  none: 0px
  sm: 2px
  DEFAULT: 2px
  md: 4px
  full: 9999px
```

## Motion & Micro-interaction

Motion is restrained, deliberate, and tactile. Interactive elements respond immediately and product imagery scales gently (`scale-[1.03]`) on hover within its frame. The announcement bar rotates every five seconds and pauses on hover, keyboard focus, or reduced motion.

```yaml
motion:
  state-change:
    duration: 200ms
    delay: 0ms
    timingFunction: ease-out
  image-zoom:
    duration: 500ms
    delay: 0ms
    timingFunction: cubic-bezier(0.22, 1, 0.36, 1)
  drawer-slide:
    duration: 300ms
    delay: 0ms
    timingFunction: cubic-bezier(0.22, 1, 0.36, 1)
```

## Voice & Content Strategy

- **Tone of voice**: Warm, poised, intimate, and commercially clear. Avoids hype, exclamation-heavy sales copy, and generic luxury clichés.
- **Capitalisation**: Uppercase Montserrat with generous tracking (`tracking-widest` / `1.2px–1.5px`) for navigation tabs, announcement bar messages, primary buttons, section eyebrows, and promotional labels. Sentence case Lato for product descriptions, fragrance notes, and cart summaries.
- **Currency**: Always Kenyan Shillings formatted as `KSh 1,200` (with `tabular-nums`), never dollars or pounds.
- **Checkout & Contact**: Orders conclude via WhatsApp (`0708236755`) without account registration or login. Do not invent physical store addresses, social handles, or delivery/return policies.

## Components

The full-width announcement bar sits above the global navigation. Use Soft Ash `#E7E7E5` with centred uppercase Montserrat text and Charcoal Black `#242424` chevrons. The desktop bar is 40 px high for a single line and adapts to the message on mobile. The chevrons appear when two or more announcements are eligible.

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
