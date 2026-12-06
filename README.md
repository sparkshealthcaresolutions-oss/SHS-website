# Sparks Healthcare Solutions website

Six-page static website with responsive layouts, typography previews, light and dark color options, and brand artwork.

## Preview locally

Run `python3 -m http.server 4173` in the repository root and open http://localhost:4173/.

## Edit

- `content.json`: page content, in display order.
- `build.py`: page templates. Run `python3 build.py` after changing content or templates.
- `style.css`: responsive design and color themes.
- `app.js`: navigation, design options, and artwork switching.
- `font-options.css`: font definitions.
- `assets/`: artwork, logo variants, and fonts used by the site.

Generated HTML is committed, so hosting does not require a build step. Manrope and dark navy are the defaults. The sun/moon toggle switches to ivory and remembers the choice. Design comparison controls are hidden.

## Hosting

Serve the repository root. `vercel.json` enables extension-free page URLs on Vercel. For Vercel, select the Other framework preset, leave the build command empty, and use the repository root as the output directory.

Original brand archives and unused image experiments remain in the local working project; this repository contains the assets used by the website.
