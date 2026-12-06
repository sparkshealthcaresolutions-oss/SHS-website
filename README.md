# Sparks Healthcare Solutions website

Six-page static website with responsive layouts, typography previews, light and dark color options, and brand artwork.

## Preview locally

Run `python3 -m http.server 4173` in the repository root and open http://localhost:4173/.

## Edit

- `content.json`: page content, in display order.
- `build.py`: page templates and SEO generation. Run `python3 build.py` after changing content, templates, or SEO settings.
- `seo.json`: canonical site address, shared social image, and optional page-specific SEO overrides.
- `check_seo.py`: run `python3 check_seo.py` after building to validate the generated SEO output.
- `style.css`: responsive design and color themes.
- `app.js`: navigation, design options, and artwork switching.
- `font-options.css`: font definitions.
- `assets/`: artwork, logo variants, and fonts used by the site.

Generated HTML is committed for convenient previews. Vercel rebuilds and validates it on every deployment. Manrope and dark navy are the defaults. The sun/moon toggle switches to ivory and remembers the choice. Design comparison controls are hidden.

## Hosting

Serve the repository root. `vercel.json` enables extension-free page URLs on Vercel. For Vercel, select the Other framework preset. The checked-in configuration runs `python3 build.py && python3 check_site.py && python3 package_site.py` and publishes only `public/`. A failed check stops deployment.

Original brand archives and unused image experiments remain in the local working project; this repository contains the assets used by the website.

## SEO workflow

Titles default to each page's headline plus the site name. Descriptions default to the first introductory paragraph. Open Graph and Twitter tags use the same content, with the approved homepage social headline preserved. `build.py` also creates a canonical link on every page, `sitemap.xml` from the rendered page routes, and `robots.txt` pointing to the sitemap. Do not edit those generated files individually.

Optional overrides live under `pages` in `seo.json`, keyed by the same page key as `content.json`. Supported fields: `title`, `description`, `social_title`, `social_image`, `social_image_alt`, `social_image_width`, and `social_image_height`. Relative social image paths start with `/`; external images must use absolute HTTPS URLs.

When moving to the final domain, change `base_url` once in `seo.json`, rebuild, validate, and deploy the generated pages plus sitemap and robots file together. Until then, the stable Vercel production address remains canonical. The sitemap deliberately omits `lastmod` rather than claiming every page changed on each build.

Before publishing:

```sh
python3 build.py
python3 check_seo.py
```

Deploy `seo.json`, `build.py`, `check_seo.py`, the generated HTML files, `sitemap.xml`, and `robots.txt`, along with any changed assets. Vercel now runs the build and checks automatically on each push. Search Console sitemap submission is a separate account-level step after the intended public domain is ready.

## Image performance and release checks

Original PNG artwork stays unchanged. Lossless WebP derivatives at up to 640, 1280, and 1920 pixels preserve transparency and provide responsive sources. The image manifest ties derivatives to SHA-256 fingerprints of their originals. To add or replace artwork, first generate the page references, run `python3 optimize_images.py` in an environment with Pillow, then rebuild. Commit the original, derivative files, and updated manifest together. A changed original with stale derivatives fails the release checks.

`performance.py` selects responsive images and creates `responsive-art.css`; theme switching updates both the source and source set. Font styles load from the page head. Hero artwork loads eagerly; lower-page images remain lazy-loaded.

`check_site.py` includes the SEO checks and verifies internal links/anchors, required files, unique IDs, one main and h1 per page, image alt attributes, responsive dimensions, and original/derivative consistency. This is a regression gate, not a replacement for keyboard, screen-reader, or visual testing.

Vercel serves `404.html` for missing pages. The error page contains navigation and a home link and is excluded from search indexing and the sitemap. Source JSON and Python build files are excluded from the public output.
