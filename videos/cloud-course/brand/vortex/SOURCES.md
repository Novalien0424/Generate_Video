# Vortex by VIVOTEK brand assets: sources

Retrieved 2026-11-14. Every file below came from the official Vortex site, `www.vortexcloud.com`
(operated by VIVOTEK Inc.). No third-party logo site was used. Files are byte-for-byte as served:
nothing was redrawn, traced, recoloured, cropped or re-exported. The only derived files are the
previews under `preview/`.

## Licence terms attached to the partner kit

The Download Center page shows this click-through before any download ("End User License &
Prohibited End-Use Terms", popup `#download_popup` on
https://www.vortexcloud.com/en/resource/download/marketing). The kit was fetched from the direct
link the "Agree" button opens; no form was filled in and nothing was sent. The terms say they apply
"By downloading or using the software or documentation", so they apply to this folder:

> 1. License Grant: VIVOTEK grants User a non-exclusive, non-transferable, limited license to use
> the Materials solely for lawful internal use.
> 2. Prohibited End-Uses: [no] development, manufacture, testing, or use of weapons or military
> applications; [not] in, or for the benefit of, any country or region subject to comprehensive
> embargoes or sanctions [...]; any end-use that is prohibited under applicable laws.
> 3. Termination: Any breach of these terms may result in immediate termination of the license
> without notice.

If these terms are not acceptable, delete `partner-kit/`. The three files at the folder root come
from the public site header, footer and favicon and carry no click-through.

## A. Official partner kit ("VORTEX Logo & Style Guide")

- Source URL (zip): https://www.vortexcloud.com/storage/resource/Download/MKT-kits/Partner%20Kits/VORTEX%20LOGO.zip
- Found on: https://www.vortexcloud.com/en/resource/download/marketing, section "Partner Kits"
  ("Promotional resources for partners, including VORTEX logos, style guidelines, and marketing assets.")
- Server Last-Modified: 2026-02-23. Extracted unchanged into `partner-kit/VORTEX LOGO/`.

| File (under `partner-kit/`) | What it is | Size / viewBox | Vector | sha256 |
|---|---|---|---|---|
| `VORTEX LOGO.zip` | the kit as served | 12,938,890 bytes | n/a | `9ff97c9ca938065c4d23b66fc51ecc54aebee15d4fe5040e91192d2966dc72b9` |
| `VORTEX LOGO/Primary_Horizontal logo/svg/Primary logo (blue).svg` | horizontal lockup, full colour, for light backgrounds | viewBox 0 0 920 176 | yes, paths only (gradient drawn as stepped bands #0099FF to #33CCFF, wordmark #3E3E3E) | `ce8ea3ba71b80be50b6558f1f90c1dcd5e44af8c40c282051d39e9513bafa67e` |
| `VORTEX LOGO/Primary_Horizontal logo/svg/Primary logo (white).svg` | horizontal lockup, inverted (all white), for dark backgrounds | viewBox 0 0 920 176 | partly: wordmark is paths; the cloud's shading is two embedded PNGs (168x168 and 121x121) behind vector masks | `c911ea296c75ae181ec75367bf238b588c76481fb5d398d6acafdfebf3f0b006` |
| `VORTEX LOGO/Primary_Horizontal logo/ai/Primary logo (blue).ai` | Illustrator source of the blue lockup | 920 x 176 pt | yes | `68d0e4851da292a9d8a02ad928573f55e9ffd449601549598936b36fc2f8e900` |
| `VORTEX LOGO/Primary_Horizontal logo/ai/Primary logo (white).ai` | Illustrator source of the white lockup | 920 x 176 pt | yes, but see note 1 | `fbb10d5340d4ad8a2b8c08013af951f14907798a2d9c0a4e7b6d114cabacf353` |
| `VORTEX LOGO/Primary_Horizontal logo/png/Vortex logo cloud.png` | symbol alone (blue cloud), transparent | 362 x 286 px | no | `8e663789d4be2a6c3e77a4ba4a64142e71891b4f37fc4a5e9e9dd6b2b6b02b4b` |
| `VORTEX LOGO/Primary_Horizontal logo/png/Vortex logo cloud_Resize 80x80.png` | symbol alone on an opaque white square | 80 x 80 px | no | `6ddd8c1e2fe7ae98e474030f578cd7c94c7e21009f3c17e31f4991d60519277b` |
| `VORTEX LOGO/Vertical logo/VORTEX logo_Vertical lockup.ai` | vertical (stacked) lockup, full colour, Illustrator source | 480 x 388 pt | yes | `8ad457804a23d521f41f7fa7a780c0bdc3d9af693981e8d38cf10bdcddac985e` |
| `VORTEX LOGO/Vertical logo/VORTEX logo_Vertical lockup.png` | vertical lockup, full colour, transparent | 480 x 388 px | no | `39fdaf039b3c174eef8c096810788999e26e5c92f1ffb585e63733894418edae` |
| `VORTEX LOGO/Vertical logo/VORTEX logo_Vertical lockup.jpg` | vertical lockup on opaque white | 480 x 388 px | no | `db3f696bc8e0725549987b1ebb7f9010719689522e986b1337a40bb2ecf2823b` |
| `VORTEX LOGO/VORTEX Style Guide_V1.4.0 2.pdf` | official style guide, "Ver. 1.4.0 2024.07", 34 pages, no text layer | 1920 x 1080 pt pages | n/a | `01947b5a98bfa5b1bf45508ab73e857d45c096e49ace87a552efad9299e229d7` |

Note 1: `Primary logo (white).ai` does not render fully outside Illustrator. Both poppler and the
macOS PDF renderer draw the wordmark but only the bottom arc of the cloud, so its PDF-compatible
part is incomplete. Use `Primary logo (white).svg` for the dark version.

## B. Logos as used on the live site

| File | Source URL | Found on | Size / viewBox | Vector | sha256 |
|---|---|---|---|---|---|
| `vortexcloud-logo.svg` | https://www.vortexcloud.com/images/logo.svg | https://www.vortexcloud.com/en, header `a.header-logo img`; also the page's `og:image` and `twitter:image` | viewBox 0 0 921 176 | yes, paths only | `e8358406d629b59ae066e341d7979729aea3e28d04118f693661a24ae9156a94` |
| `vortexcloud-logo-white.svg` | https://www.vortexcloud.com/images/logo-white.svg | https://www.vortexcloud.com/en, footer `a.footer-logo img` | 281 x 55, viewBox 0 0 281 55 | partly: same construction as the kit's white SVG (two embedded PNGs, 168x168 and 121x121) | `a6c56bb76cfbf5b0cae3539756506c200d887361457bf7b1ec3d7287f1d4530a` |
| `vortexcloud-favicon.ico` | https://www.vortexcloud.com/favicon.ico | https://www.vortexcloud.com/en, `<link rel="icon">` | one 48 x 48 image, 32-bit | no | `8a687c2db49debc7dffa6f4dfd3ec401614c400a9145237703f9a29ae64b66bf` |

These are standalone files on the server, not inline SVG, so no wrapping was needed. They show the
same artwork as the kit's blue and white lockups; prefer the kit files, which are the ones VIVOTEK
distributes for reuse.

## C. Parent brand, for reference only (not the Vortex logo)

Kept in `parent-brand-vivotek/` so they are not mistaken for the Vortex lockup.

| File | Source URL | Found on | Size / viewBox | Vector | sha256 |
|---|---|---|---|---|---|
| `parent-brand-vivotek/vivotk-logo-white.svg` | https://www.vortexcloud.com/images/vivotk-logo-white.svg | https://www.vortexcloud.com/en, footer `a.footer-outlinks__logo img` | viewBox 0 0 148 43 | yes | `a79acfdb9016fd5bdb3834ffd33f2107a88f514965550618d708307ff5d4fa2b` |
| `parent-brand-vivotek/Vivotek_Logo_RGB.png` | https://www.vortexcloud.com/images/Vivotek_Logo_RGB.png | https://www.vortexcloud.com/en/resource/download/marketing, download popup header | 400 x 106 px, transparent | no | `8b8e83249f59b00b4c9ad08f88d8fc3c6c6e010ee6f2ac85b454701e5e7f0523` |

Both read "VIVOTEK, A Delta Group Company".

## Previews (derived, for checking only; do not use in the video)

- `preview/contact-sheet.png`: sections B and C on #FAFAF7 and #111827 (built by `preview/contact-sheet.html`).
- `preview/contact-sheet-partner-kit.png`: every kit logo on #FAFAF7 and #111827 (built by `preview/contact-sheet-partner-kit.html`).
- `preview/kit-ai-*.png`: the three `.ai` files rasterised with `pdftocairo -png -transp -r 200`.

All were opened and checked: each Vortex file shows the cloud symbol and/or the "VORTEX BY VIVOTEK"
wordmark; none is another product's logo.

## Colours

From the style guide (PDF pages 16 to 19, folios Color 010 to 013). The site's CSS
(https://www.vortexcloud.com/chunks/404.206c3d15.css, `:root` variables) uses the same values.

| Role | Hex | Where it appears |
|---|---|---|
| Primary "Blue" | `#0099FF` | guide; site `--vi-primary`, links, buttons |
| Primary "Blue_light" | `#33CCFF` | guide; site hover state, gradient end |
| Primary "Blue_dark" | `#0874C5` | guide; site active/pressed state |
| Primary gradient | `#0099FF` to `#33CCFF` | guide "Primary / blue_gradient"; site `linear-gradient(to right,#09f,#3cf)` |
| Text / "Black" | `#121212` | guide; site `--text-color`, body colour, footer background |
| Secondary text / "Tint 90%" | `#4F4F4F` | sampled from guide swatch; site `--text-color-light` |
| "Tint 50%" | `#ADADAD` | sampled from guide swatch; site grey |
| "Tint 10%" | `#E0E0E0` | sampled from guide swatch; site borders |
| Background "Bg" | `#FBFBFB` | sampled from guide swatch; site section backgrounds |
| Background "White" | `#FFFFFF` | guide; site header and page background |
| Logo wordmark grey | `#3E3E3E` | fill in the blue lockup SVGs |

Secondary palette in the guide (PDF page 17), limited to 10% of a composition: `#0066FF`, `#213FE2`,
`#4BDAC9`, `#8A64FE`, `#F627B5`, `#FF50B1`, `#FF6762`, `#FFC555`. Extra gradients (PDF page 19):
purple `#5364FF` to `#FB7CFF`, pink `#FF58CB` to `#FF9345`, orange `#FD6E6A` to `#FFC600`.

The site CSS also declares `--vi-secondary: #f596aa`, used only by one utility class and absent from
the style guide; it looks like a template leftover, not a brand colour.

## Typefaces

- Live site (https://www.vortexcloud.com/en), body and headings alike:
  `font-family: Open Sans, Noto Sans TC, Noto Sans JP, system-ui, ...`, loaded from Google Fonts.
  Headings are Open Sans 700, body 400, body size 0.875rem.
- Style guide (PDF pages 22 and 23, folios Typography 015 and 016): "Primary English Font - Mulish",
  "Primary Chinese - Noto Sans CJK TC" (Microsoft JhengHei in Office documents), "Primary Japanese -
  Meiryo". The guide itself is set in Mulish.
- The site and the guide therefore differ for Latin text (Open Sans on the site, Mulish in the guide).
  The wordmark is custom lettering supplied as outlines, not a font.

## Usage guidance (quotes from `VORTEX Style Guide_V1.4.0 2.pdf`)

Source: inside the zip at
https://www.vortexcloud.com/storage/resource/Download/MKT-kits/Partner%20Kits/VORTEX%20LOGO.zip.
Page numbers are PDF pages; the guide has no text layer, so these were read from page renders.

- p6: "The integrity of the logo must be respected at all times. Never recreate or modify it in any
  way." "The preferred configuration is the horizontal lockup, which should be used across the
  majority of content."
- p7: "If it is impossible to use Primary logotype for some reason, the Secondary logotype may be
  used." (the vertical lockup)
- p8: "The logo should be use it only on a very light or very dark pure color background." Contrast
  must reach "at least an AA rating as per WCAG". The page shows the normal (blue + dark grey)
  version on white; on black it shows a blue-cloud-with-white-wordmark version and the all-white
  "Inverted version". The inverted version on white is marked wrong.
- p9: "If the photo is dark, use a white or light-colored logo. If the photo is light, use a black or
  dark-colored logo." "Logos gets lost in midtones, or areas with lots of color".
- p10, "Don't": "Don't re-color", "Don't stretch the logo", "Don't reduce the outline stoke", "Don't
  use other font", "Don't use shades", "Don't use logo in a sentence", "Don't adjust the size",
  "Don't rotate the logo", "Don't break the Logo Type".
- p13, minimum size: "The lockup's height should never appear smaller than 32px height when used in
  digital." Recommended heights are 64, 48, 40 and 32 px; the vertical lockup is shown only at 64
  and 48 px.
- p14, placement: "Place the logo at the top or bottom, aligned to the left or right." "Ensure the
  logo is clear, with sufficient white space around it".
- p30, clear space: "The clear space is based on the Symbol in the logo. Horizontal and vertical
  space requires the full height and width of the Symbol on either side as shown here." The diagram
  on p6 shows the same thing for the primary lockup: one cloud symbol of empty space on every side.
- p20, colour: "Don't use secondary color as primary", "Don't alter the color proportions", "Don't
  create overlay on top of images".
- p32 and p33, permitted contexts: "The VORTEX Logo can be used in architectural diagrams, training
  materials, or documentation." "Don't use VORTEX Blue cloud icons only to represent your product or
  service." "Don't distort or change icon shape in any way." "Don't crop, flip, or rotate icons."
  "Using the VORTEX logo in your customer assets outside of the approved use cases shown here could
  be interpreted as a co-branding scenario and is not permitted. Please reach out to your Delta group
  or VIVOTEK representative for usage guidance."

## Not found

- No vector file of the symbol alone. The only symbol-only files are the 362 x 286 PNG, the 80 x 80
  PNG on white, and the 48 x 48 favicon.
- No white or reversed symbol-only file, and no reversed vertical lockup.
- No file of the "blue cloud + white wordmark" version that the guide shows on dark backgrounds
  (PDF pages 8, 28 and 30). The only dark-background file is the all-white inverted lockup.
- No fully vector white lockup that renders outside Illustrator (see note 1).
- `www.vivotek.com` (corporate site, Vortex pages, newsroom) could not be read: plain requests and the
  headless browser both got the site's bot-protection page ("Request unsuccessful"). No attempt was
  made to get around it.
- `www.vortexcloud.com` has no separate press-kit or media-kit page; unknown paths return the home
  page. The partner kit above is the brand resource it publishes.
