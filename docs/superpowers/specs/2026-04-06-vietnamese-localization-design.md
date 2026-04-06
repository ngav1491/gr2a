# Vietnamese Localization Design

## Goal
Vietnamize the entire repository, including user-facing UI, locale assets, embedded HTML assets, README content, Python comments/docstrings, and technical documentation, while preserving code identifiers, config keys, and protocol-level strings that must remain stable.

## Scope
- Add Vietnamese locale support in `app/static/i18n`.
- Create `app/static/i18n/locales/vi.json` translated from the current Chinese source locale.
- Update the frontend i18n loader to support `vi` and make Vietnamese the default language.
- Translate hardcoded Chinese UI strings in public/admin HTML, frontend JS, and embedded asset templates.
- Translate Chinese README/documentation content to Vietnamese.
- Translate Chinese Python comments/docstrings to Vietnamese without changing runtime behavior.

## Approach
1. Discover and group all Chinese text by surface area: i18n locale files, hardcoded UI strings, backend comments/docs, and repository docs.
2. Add Vietnamese locale infrastructure first so UI pages have a canonical translation source.
3. Replace or localize remaining hardcoded Chinese strings, preserving product names and technical identifiers.
4. Translate repository docs and Python comments/docstrings.
5. Run focused verification on edited files and inspect lints for regressions.

## Constraints
- Do not rename code symbols, endpoints, config keys, or storage keys.
- Preserve existing behavior and page structure.
- Prefer direct, natural Vietnamese rather than word-for-word translation.
- Keep terminology consistent across locale files, docs, and code comments.

## Verification
- Read edited files for spot checks.
- Run relevant tests where available.
- Run lints/diagnostics on touched frontend files when practical.
