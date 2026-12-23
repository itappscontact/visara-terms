# Visara — Terms of Service (public site)

> **24 December 2026:** only English and Turkish are maintained; `de`, `es`, `fr` and `pt-br` forward to English.
> The notes below about six languages and a cloud (Gemini) path are out of date.

Public GitHub Pages site backing Visara's Terms of Service link. Served at
**https://itappscontact.github.io/visara-terms/** once Pages is enabled on
the `itappscontact/visara-terms` repo.

This URL is hard-coded in the app — see `LegalUrls` in
`composeApp/src/commonMain/kotlin/com/itapps/visara/i18n/Strings.kt`,
`PaywallScreen.kt`, and the onboarding consent screen.

## Live URLs

| Page | URL |
|---|---|
| Landing (auto-redirects to user's locale, falls back to picker) | https://itappscontact.github.io/visara-terms/ |
| English | https://itappscontact.github.io/visara-terms/en/ |
| Türkçe | https://itappscontact.github.io/visara-terms/tr/ |
| Deutsch | https://itappscontact.github.io/visara-terms/de/ |
| Español | https://itappscontact.github.io/visara-terms/es/ |
| Français | https://itappscontact.github.io/visara-terms/fr/ |
| Português (Brasil) | https://itappscontact.github.io/visara-terms/pt-br/ |

## Initial setup (one-time)

This folder is the working copy. To turn it into the live `visara-terms`
repo:

```bash
# In a fresh shell, from this folder:
cd terms

# 1. Initialize git here (if not already)
git init -b main

# 2. Point at the GitHub repo
git remote add origin https://github.com/itappscontact/visara-terms.git

# 3. Stage everything and ship
git add .
git commit -m "Initial Terms of Service site (Visara 1.0)"
git push -u origin main
```

Then on GitHub:

1. Repo → **Settings → Pages**.
2. Build and deployment:
   - Source: **Deploy from a branch**
   - Branch: **`main`** · Folder: **`/ (root)`**
3. Save. Wait ~1 minute, then verify
   `https://itappscontact.github.io/visara-terms/` resolves and shows the
   "30 April 2026" effective date in `/en/`.

## Translation status (1.0 build)

Right now only the **English** source is final. The other five locale
files (`tr`, `de`, `es`, `fr`, `pt-br`) are placeholder copies of the
English text so the locale-router still has a valid page to land on. Each
will be properly localized in a follow-up before any non-English store
launch — until then non-English visitors are gracefully served the English
text rather than a 404.

If you want to localize one now, edit the matching file in `src/`:

```
src/terms.en.md     <- the canonical source (already final)
src/terms.tr.md     <- TODO: translate
src/terms.de.md     <- TODO: translate
src/terms.es.md     <- TODO: translate
src/terms.fr.md     <- TODO: translate
src/terms.pt-br.md  <- TODO: translate
```

After editing, regenerate the HTML with `python3 _build.py` from this
folder and commit + push. Pages will redeploy in ~1 minute.

## Regenerating the HTML

The HTML files in this folder are **generated** from `src/terms.<locale>.md`.
Don't hand-edit the generated `index.html` files — they get clobbered.

```bash
# One-time (host machine)
pip install markdown --break-system-packages

# Rebuild
python3 _build.py
```

## Why GitHub Pages

Visara ships with $0 monthly infra (CLAUDE.md §15.5). GitHub Pages is
free, terminates TLS, accepts a `.github.io` URL for App Store and Play
Store legal links, and avoids the $12/yr custom-domain cost we deferred
to Phase 4.

## Cross-references

If you ever rename this repo or move to a custom domain, update every
reference to the URL above:

- `composeApp/src/commonMain/kotlin/com/itapps/visara/i18n/Strings.kt` (`LegalUrls`)
- `composeApp/src/commonMain/kotlin/com/itapps/visara/feature/onboarding/OnboardingScreens.kt` (`TERMS_URL`)
- `composeApp/src/commonMain/kotlin/com/itapps/visara/feature/paywall/PaywallScreen.kt` (`EULA_URL`)
- `docs/TERMS_OF_SERVICE.md` (cross-references)
- `docs/APP_STORE_REVIEW_NOTES.md`
- App Store Connect → App Information → Custom EULA URL (if set)
