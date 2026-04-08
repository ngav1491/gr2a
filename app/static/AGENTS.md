# app/static/ AGENTS.md

**Generated:** 2026-04-07

## OVERVIEW

Frontend static assets for Grok2API. PWA-enabled pages, admin dashboard, shared components, i18n, and vendor libraries.

## STRUCTURE

```
app/static/
├── public/                 # PWA frontend pages
│   ├── pages/             # chat, imagine, video, nsfw, voice, login
│   ├── src/chat/          # Chat modules (stream_blocks, media_items, pretext_layout, stream_renderer)
│   │   └── __tests__/     # vitest unit tests
│   ├── css/               # Page-specific stylesheets
│   ├── js/                # Bundled output + page scripts
│   └── pwa/               # Icons, manifest, service worker
├── admin/                 # Admin dashboard UI (token, cache, config management)
│   ├── pages/             # login, token, cache, config
│   ├── css/               # Admin stylesheets
│   └── js/                # Admin scripts
├── common/                # Shared across all pages
│   ├── css/               # common.css, toast.css, login.css
│   ├── js/                # header, footer, toast, theme, prompt-enhancer, pwa, batch-sse, draggable
│   └── html/              # header, footer templates
├── i18n/                  # Localization
│   ├── i18n.js            # i18n utility
│   └── locales/          # en.json, zh.json, vi.json
├── vendor/                # Third-party
│   ├── geist/             # Geist font families (sans, mono) + woff2 files
│   └── tailwind/          # TailwindCSS CDN loader
└── cf-worker/             # Cloudflare worker script
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Chat streaming UI | `app/static/public/src/chat/` | stream_blocks.js, stream_renderer.js |
| Image generation UI | `app/static/public/js/imagine.js` | Also imagine_workbench.js |
| Video generation UI | `app/static/public/js/video.js` | |
| Voice/LiveKit UI | `app/static/public/js/voice.js` | |
| Admin token mgmt | `app/static/admin/js/token.js` | |
| PWA manifest | `app/static/public/manifest.webmanifest` | |
| i18n strings | `app/static/i18n/locales/*.json` | en, zh, vi |
| Build chat bundle | `package.json` scripts | esbuild |

## CONVENTIONS

- **Build:** `bun run build:chat` bundles `chat.js` to `chat.bundle.js` via esbuild
- **Tests:** `bun run test:chat` runs vitest on `app/static/public/src/chat/__tests__/`
- **Fonts:** Geist vendor fonts via CSS `@font-face` in `vendor/geist/`
- **i18n:** Vietnamese docstrings/comments, English keys in JSON locale files
- **PWA:** Service worker `sw.js`, manifest with 192/512 icons, apple-touch-icon
- **Stylesheets:** Standalone per-page CSS files, no CSS bundler
- **JS modules:** Native ES modules in `src/chat/`, bundled output in `js/`

## ANTI-PATTERNS

- **Never:** Modify vendor files directly (overwritten on dependency update)
- **Never:** Add page-specific logic to `common/` modules
- **Never:** Skip vitest when changing chat streaming logic
- **Never:** Hardcode locale strings, use `i18n.t('key')` instead
- **Must:** Keep admin pages behind auth check (`common/js/admin-auth.js`)
