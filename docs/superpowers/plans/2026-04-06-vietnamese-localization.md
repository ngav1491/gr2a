# Vietnamese Localization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Convert the repository from Chinese-first copy to Vietnamese-first copy across UI, locale assets, embedded templates, Python comments/docstrings, and technical documentation without changing runtime behavior.

**Architecture:** First establish Vietnamese as a supported locale in the existing frontend i18n system, then translate hardcoded UI surfaces that bypass i18n, then translate backend comments and repository documentation. Verification stays focused on touched files so localization work does not accidentally alter behavior.

**Tech Stack:** FastAPI, static HTML/JS, JSON locale files, Python 3, ripgrep, workspace diagnostics.

---

## File Structure Map

- `app/static/i18n/i18n.js`: locale detection, supported languages, default language, document `lang` handling.
- `app/static/i18n/locales/zh.json`: current Chinese source locale, preserved for compatibility.
- `app/static/i18n/locales/vi.json`: new Vietnamese locale translated from Chinese.
- `app/static/i18n/README.md`: i18n usage docs that must mention `vi`.
- `app/static/public/pages/*.html`: public-facing HTML shells containing hardcoded Chinese titles and labels.
- `app/static/admin/pages/*.html`: admin HTML shells containing hardcoded Chinese titles and labels.
- `app/static/public/js/*.js`: user-facing scripts with Chinese strings and locale-specific formatting.
- `app/static/admin/js/*.js`: admin scripts with Chinese strings and locale-specific formatting.
- `app/static/common/js/*.js`: shared UI logic with Chinese fallback strings and `zh`-only assumptions.
- `app/api/pages/embedded_assets.py`: embedded HTML payloads that duplicate page copy and language tags.
- `main.py`: Python module docstrings, comments, and CLI help text.
- `readme.md`: repository landing page and deployment documentation.
- `docs/**/*.md`, `app/services/**/README.md`: remaining technical docs with Chinese content.

### Task 1: Add Vietnamese locale infrastructure

**Files:**
- Create: `app/static/i18n/locales/vi.json`
- Modify: `app/static/i18n/i18n.js`
- Modify: `app/static/i18n/README.md`
- Test: `app/static/i18n/locales/vi.json`

- [ ] **Step 1: Write the failing test/check**

Use a content check that proves Vietnamese support does not exist yet.

```bash
rg -n "SUPPORTED = \\[.*vi|DEFAULT = 'vi'|/locales/vi.json" app/static/i18n
```

Expected: no match for supported/default Vietnamese locale, and no `vi.json` file exists.

- [ ] **Step 2: Run the check to verify it fails for Vietnamese support**

Run: `rg -n "SUPPORTED = \\[.*vi|DEFAULT = 'vi'|/locales/vi.json" app/static/i18n`

Expected: exit code `1` or results showing only `zh`/`en`, proving `vi` is not implemented.

- [ ] **Step 3: Write minimal implementation**

Create `app/static/i18n/locales/vi.json` by translating every value from `zh.json` into natural Vietnamese while preserving keys and placeholders.

```json
{
  "common": {
    "save": "Luu",
    "cancel": "Huy",
    "confirm": "Xac nhan"
  }
}
```

Update `app/static/i18n/i18n.js` to support `vi` and make it the default.

```javascript
var SUPPORTED = ['vi', 'zh', 'en'];
var DEFAULT = 'vi';
document.documentElement.lang = lang === 'zh' ? 'zh-CN' : (lang === 'vi' ? 'vi' : lang);
```

Update `app/static/i18n/README.md` examples and guidance.

```md
- `SUPPORTED = ['vi', 'zh', 'en']`
- Add a new namespace in `vi.json`, `zh.json`, and `en.json`
```

- [ ] **Step 4: Run verification checks**

Run: `rg -n "SUPPORTED = \\[|DEFAULT = |vi.json|'vi'" app/static/i18n`

Expected: matches in `i18n.js`, `README.md`, and the new `vi.json` file.

- [ ] **Step 5: Commit**

```bash
git add app/static/i18n/i18n.js app/static/i18n/README.md app/static/i18n/locales/vi.json
git commit -m "feat: add Vietnamese locale support"
```

### Task 2: Translate shared and public/admin UI shells

**Files:**
- Modify: `app/static/public/pages/login.html`
- Modify: `app/static/public/pages/chat.html`
- Modify: `app/static/public/pages/imagine.html`
- Modify: `app/static/public/pages/imagine_workbench.html`
- Modify: `app/static/public/pages/video.html`
- Modify: `app/static/public/pages/voice.html`
- Modify: `app/static/public/pages/nsfw.html`
- Modify: `app/static/admin/pages/login.html`
- Modify: `app/static/admin/pages/config.html`
- Modify: `app/static/admin/pages/token.html`
- Modify: `app/static/admin/pages/cache.html`
- Modify: `app/api/pages/embedded_assets.py`
- Test: `app/static/public/pages/*.html`, `app/static/admin/pages/*.html`

- [ ] **Step 1: Write the failing test/check**

Search for Chinese characters in HTML shells and embedded page assets.

```bash
rg -n "[\\p{Han}]" app/static/public/pages app/static/admin/pages app/api/pages/embedded_assets.py
```

Expected: multiple matches in titles, headings, buttons, and `lang="zh-CN"` blocks.

- [ ] **Step 2: Run the check to verify it fails before translation**

Run: `rg -n "[\\p{Han}]" app/static/public/pages app/static/admin/pages app/api/pages/embedded_assets.py`

Expected: FAIL state represented by many matches.

- [ ] **Step 3: Write minimal implementation**

Translate page titles, static copy, accessibility labels, and default `lang` values to Vietnamese. Keep product names such as `Grok2API`, `LiveKit`, `NSFW`, and `Imagine` intact.

```html
<html lang="vi">
<title>Grok2API - Bang dieu khien video</title>
<button>Dang nhap</button>
```

Mirror the same translated strings inside `app/api/pages/embedded_assets.py` so embedded assets stay synchronized.

```python
"public/pages/login.html": "<!DOCTYPE html>\\n<html lang=\\"vi\\">...<title>Grok2API - Public</title>..."
```

- [ ] **Step 4: Run verification checks**

Run: `rg -n "[\\p{Han}]" app/static/public/pages app/static/admin/pages app/api/pages/embedded_assets.py`

Expected: no Chinese matches remain in those files except intentionally preserved brand terms written in Latin characters.

- [ ] **Step 5: Commit**

```bash
git add app/static/public/pages app/static/admin/pages app/api/pages/embedded_assets.py
git commit -m "feat: translate static html shells to Vietnamese"
```

### Task 3: Translate runtime UI strings in frontend/admin/shared scripts

**Files:**
- Modify: `app/static/public/js/chat.js`
- Modify: `app/static/public/js/imagine.js`
- Modify: `app/static/public/js/imagine_workbench.js`
- Modify: `app/static/public/js/video.js`
- Modify: `app/static/public/js/voice.js`
- Modify: `app/static/public/js/nsfw.js`
- Modify: `app/static/public/js/login.js`
- Modify: `app/static/admin/js/login.js`
- Modify: `app/static/admin/js/config.js`
- Modify: `app/static/admin/js/token.js`
- Modify: `app/static/admin/js/cache.js`
- Modify: `app/static/common/js/header.js`
- Modify: `app/static/common/js/footer.js`
- Modify: `app/static/common/js/public-header.js`
- Modify: `app/static/common/js/admin-auth.js`
- Modify: `app/static/common/js/toast.js`
- Modify: `app/static/common/js/prompt-enhancer.js`
- Modify: `app/static/common/js/mobile-fab.js`
- Test: touched JS files

- [ ] **Step 1: Write the failing test/check**

Search for Chinese strings and `zh-CN`-specific formatting in runtime JS.

```bash
rg -n "[\\p{Han}]|toLocaleString\\('zh-CN'" app/static/public/js app/static/admin/js app/static/common/js
```

Expected: matches in UI messages, toggle text, and date formatting helpers.

- [ ] **Step 2: Run the check to verify it fails before translation**

Run: `rg -n "[\\p{Han}]|toLocaleString\\('zh-CN'" app/static/public/js app/static/admin/js app/static/common/js`

Expected: many matches proving runtime UI is still Chinese-first.

- [ ] **Step 3: Write minimal implementation**

Translate user-visible strings to Vietnamese and replace hardcoded `zh-CN` date formatting with locale-aware formatting that follows the active language where possible.

```javascript
return new Date(ts).toLocaleString(I18n && I18n.getLang ? (I18n.getLang() === 'vi' ? 'vi-VN' : I18n.getLang() === 'zh' ? 'zh-CN' : 'en-US') : 'vi-VN', {
  hour12: false,
});
```

For prompt enhancer logic, keep internal `zh` parsing keys if required for behavior, but translate button labels and visible text to Vietnamese.

```javascript
updateToggleButtonText(toggleBtn, 'vi');
const middleText = mode === 'en' ? state.en : state.vi;
```

If internal parser structure cannot safely rename `zh`, preserve data fields but convert displayed text only.

- [ ] **Step 4: Run verification checks**

Run: `rg -n "[\\p{Han}]|toLocaleString\\('zh-CN'" app/static/public/js app/static/admin/js app/static/common/js`

Expected: no remaining Chinese UI strings; any remaining `zh` tokens should be structural locale keys only and should be reviewed manually.

- [ ] **Step 5: Commit**

```bash
git add app/static/public/js app/static/admin/js app/static/common/js
git commit -m "feat: translate runtime ui strings to Vietnamese"
```

### Task 4: Translate Python comments, docstrings, and CLI help

**Files:**
- Modify: `main.py`
- Modify: Python files returned by `rg -n "[\\p{Han}]" --type py .`
- Test: touched Python files

- [ ] **Step 1: Write the failing test/check**

Locate Python files containing Chinese comments, docstrings, or help text.

```bash
rg -n "[\\p{Han}]" --type py .
```

Expected: matches in `main.py` and any other Python modules with Chinese inline documentation.

- [ ] **Step 2: Run the check to verify it fails before translation**

Run: `rg -n "[\\p{Han}]" --type py .`

Expected: one or more Python files contain Chinese text.

- [ ] **Step 3: Write minimal implementation**

Translate module docstrings, lifecycle comments, and CLI `help=` text into Vietnamese without changing identifiers or code flow.

```python
"""
Diem vao ung dung Grok2API.

Khoi tao ung dung FastAPI va dang ky cac route.
"""
```

```python
parser = argparse.ArgumentParser(description="Khoi dong dich vu Grok2API")
```

- [ ] **Step 4: Run verification checks**

Run: `rg -n "[\\p{Han}]" --type py .`

Expected: no Chinese matches remain in Python sources unless intentionally preserved in test data or upstream protocol strings.

- [ ] **Step 5: Commit**

```bash
git add main.py app
git commit -m "docs: translate Python comments and help text to Vietnamese"
```

### Task 5: Translate repository documentation and markdown assets

**Files:**
- Modify: `readme.md`
- Modify: `docs/**/*.md`
- Modify: `app/services/**/README.md`
- Modify: other markdown files returned by `rg -n "[\\p{Han}]" --glob '*.md' .`
- Test: touched markdown files

- [ ] **Step 1: Write the failing test/check**

Search markdown files for Chinese content.

```bash
rg -n "[\\p{Han}]" --glob '*.md' .
```

Expected: matches in `readme.md`, service READMEs, and any technical docs.

- [ ] **Step 2: Run the check to verify it fails before translation**

Run: `rg -n "[\\p{Han}]" --glob '*.md' .`

Expected: multiple markdown files still contain Chinese content.

- [ ] **Step 3: Write minimal implementation**

Translate prose, headings, notes, and deployment instructions to Vietnamese while preserving code blocks, commands, URLs, environment variables, and file references.

```md
## Khoi dong nhanh

### 1. Chay local

Yeu cau:
- Python `3.13+`
- Nen dung `uv`
```

- [ ] **Step 4: Run verification checks**

Run: `rg -n "[\\p{Han}]" --glob '*.md' .`

Expected: no Chinese matches remain in markdown files unless kept intentionally inside image names or external references.

- [ ] **Step 5: Commit**

```bash
git add readme.md docs app/services
git commit -m "docs: translate repository documentation to Vietnamese"
```

### Task 6: Final verification and cleanup

**Files:**
- Modify: any files needing small follow-up fixes
- Test: recently touched files

- [ ] **Step 1: Write the failing test/check**

Run consolidated searches to catch untranslated Chinese and stale locale assumptions.

```bash
rg -n "[\\p{Han}]" .
rg -n "\\bzh\\b|zh-CN|zh_CN" app/static main.py readme.md docs
```

Expected: either no matches or a small reviewed list of intentional compatibility cases.

- [ ] **Step 2: Run the checks and inspect failures**

Run:

```bash
rg -n "[\\p{Han}]" .
rg -n "\\bzh\\b|zh-CN|zh_CN" app/static main.py readme.md docs
```

Expected: remaining matches are limited to compatibility code paths such as retained locale keys or vendor files that must not be edited.

- [ ] **Step 3: Apply minimal cleanup implementation**

Fix any stray untranslated strings, syntax issues, or mismatched page/embedded copy. For lint-safe cleanup, prefer the smallest possible text-only corrections.

```javascript
var SUPPORTED = ['vi', 'zh', 'en'];
var DEFAULT = 'vi';
```

```python
"""Quan ly vong doi ung dung."""
```

- [ ] **Step 4: Run focused verification**

Run: `python3 -m py_compile main.py`

Run: `npm test -- --runInBand` if the existing frontend test setup is already present and fast enough; otherwise skip with a note.

Run: `rg -n "[\\p{Han}]" .`

Expected: Python compile succeeds; test command passes or is explicitly skipped due to project setup; Chinese text search returns only intentional exceptions.

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "chore: finalize Vietnamese localization sweep"
```

## Self-Review

- Spec coverage: locale infrastructure, hardcoded UI, embedded assets, Python comments/docstrings, and docs all map to Tasks 1-6.
- Placeholder scan: no `TODO`/`TBD` placeholders remain.
- Type consistency: plan preserves existing identifiers and limits language changes to displayed strings, doc text, and locale configuration.
