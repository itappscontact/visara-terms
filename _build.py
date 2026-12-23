#!/usr/bin/env python3
"""
Builds the public-facing Terms of Service site for the
`itappscontact/visara-terms` GitHub repo.

Sources:    terms/src/terms.<locale>.md
Outputs:    terms/index.html              (language picker, redirects by browser locale)
            terms/<locale>/index.html     (rendered policy per locale)

Locales must mirror what the app supports — values in `LOCALES` below match the
folders in `composeApp/src/commonMain/composeResources/values-*` and the URL
that the Kotlin code builds in `SettingsScreen.kt` / `PaywallScreen.kt`.

Run:
    pip install markdown --break-system-packages
    python3 terms/_build.py
"""

from __future__ import annotations

import re
from pathlib import Path

try:
    import markdown  # type: ignore
except Exception as e:
    raise SystemExit(
        "Missing dependency 'markdown'. Install with:\n"
        "  pip install markdown --break-system-packages\n"
        f"Original error: {e}"
    )


HERE = Path(__file__).resolve().parent
SRC = HERE / "src"


# (locale code that maps to URL path, source filename, native name, html lang attr)
LOCALES = [
    ("en",    "terms.en.md",    "English",              "en"),
    ("tr",    "terms.tr.md",    "Türkçe",               "tr"),
]

# Languages that used to have a page. Their addresses forward to English.
RETIRED = ["de", "es", "fr", "pt-br"]


PAGE_TEMPLATE = """<!doctype html>
<html lang="{html_lang}">
<head>
  <meta charset="utf-8" />
  <title>{title} — Visara</title>
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <meta name="robots" content="index,follow" />
  <meta name="description" content="{description}" />
  <link rel="canonical" href="https://itappscontact.github.io/visara-terms/{locale}/" />
  <link rel="preconnect" href="https://fonts.googleapis.com" crossorigin />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet"
        href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500&family=Inter:wght@400;500;600&display=swap" />
  <style>
    :root {{
      --bg-primary:   #0B0B10;
      --bg-secondary: #15151C;
      --text-primary: #F4F1EA;
      --text-secondary: #B8B3A8;
      --text-tertiary: #6B6760;
      --accent: #C9A87C;
      --accent-soft: #FFB6A3;
      --border: rgba(255,255,255,0.08);
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--bg-primary);
      color: var(--text-primary);
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI",
                   Roboto, "Helvetica Neue", sans-serif;
      font-size: 17px;
      line-height: 1.62;
      -webkit-font-smoothing: antialiased;
    }}
    main {{
      max-width: 680px;
      margin: 0 auto;
      padding: 40px 22px 96px;
    }}
    header {{
      padding: 16px 0 32px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 32px;
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 16px;
      flex-wrap: wrap;
    }}
    header .brand {{
      font-family: "Fraunces", serif;
      font-weight: 500;
      font-size: 26px;
      letter-spacing: -0.01em;
      color: inherit;
      text-decoration: none;
    }}
    .lang-picker {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px 12px;
      font-size: 14px;
    }}
    .lang-picker a {{
      color: var(--text-secondary);
      text-decoration: none;
      padding: 4px 8px;
      border-radius: 6px;
    }}
    .lang-picker a:hover {{
      color: var(--text-primary);
      background: var(--bg-secondary);
    }}
    .lang-picker a.current {{
      color: var(--text-primary);
      background: var(--bg-secondary);
    }}
    h1 {{
      font-family: "Fraunces", serif;
      font-weight: 500;
      font-size: 38px;
      letter-spacing: -0.02em;
      line-height: 1.15;
      margin: 0 0 16px;
    }}
    h2 {{
      font-family: "Fraunces", serif;
      font-weight: 500;
      font-size: 24px;
      letter-spacing: -0.015em;
      margin: 44px 0 14px;
    }}
    h3 {{
      font-family: "Inter", sans-serif;
      font-weight: 600;
      font-size: 17px;
      margin: 28px 0 10px;
      color: var(--text-primary);
    }}
    p, ul, ol {{ color: var(--text-primary); }}
    p + p, p + ul, p + ol, ul + p, ol + p {{ margin-top: 12px; }}
    ul, ol {{ padding-left: 22px; }}
    li {{ margin: 5px 0; }}
    strong {{ color: var(--text-primary); font-weight: 600; }}
    em {{ color: var(--text-primary); font-style: italic; }}
    a {{
      color: var(--accent);
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
    a:hover {{ color: var(--accent-soft); }}
    hr {{
      border: 0;
      height: 1px;
      background: var(--border);
      margin: 36px 0;
    }}
    code {{
      background: var(--bg-secondary);
      color: var(--text-primary);
      padding: 2px 6px;
      border-radius: 4px;
      font-family: "Geist Mono", ui-monospace, Menlo, Consolas, monospace;
      font-size: 15px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 18px 0;
      font-size: 14.5px;
      display: block;
      overflow-x: auto;
    }}
    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }}
    th {{
      color: var(--text-secondary);
      font-weight: 500;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    blockquote {{
      border-left: 2px solid var(--accent);
      margin: 14px 0;
      padding: 4px 0 4px 14px;
      color: var(--text-secondary);
    }}
    .meta {{
      color: var(--text-tertiary);
      font-size: 14px;
      margin-bottom: 28px;
    }}
    footer {{
      margin-top: 64px;
      padding-top: 22px;
      border-top: 1px solid var(--border);
      color: var(--text-tertiary);
      font-size: 13px;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 14px;
    }}
    footer a {{ color: var(--text-secondary); }}
    @media (max-width: 480px) {{
      main {{ padding: 28px 18px 80px; }}
      h1 {{ font-size: 32px; }}
      h2 {{ font-size: 21px; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <a href="../" class="brand">Visara</a>
      <nav class="lang-picker">{lang_links}</nav>
    </header>

    {body}

    <footer>
      <span>© 2026 IT Apps · Visara</span>
      <span><a href="mailto:itapps.contact@gmail.com">itapps.contact@gmail.com</a></span>
    </footer>
  </main>
</body>
</html>
"""


INDEX_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Visara — Terms of Service</title>
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <meta name="robots" content="index,follow" />
  <meta name="description" content="Visara Terms of Service. Available in English and Turkish." />
  <link rel="canonical" href="https://itappscontact.github.io/visara-terms/" />
  {hreflang_tags}
  <link rel="preconnect" href="https://fonts.googleapis.com" crossorigin />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet"
        href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500&family=Inter:wght@400;500;600&display=swap" />
  <style>
    :root {{
      --bg-primary:   #0B0B10;
      --bg-secondary: #15151C;
      --text-primary: #F4F1EA;
      --text-secondary: #B8B3A8;
      --accent: #C9A87C;
      --accent-soft: #FFB6A3;
      --border: rgba(255,255,255,0.08);
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--bg-primary);
      color: var(--text-primary);
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI",
                   Roboto, "Helvetica Neue", sans-serif;
      font-size: 17px;
      line-height: 1.6;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 32px;
    }}
    main {{
      max-width: 520px;
      width: 100%;
      text-align: center;
    }}
    .brand {{
      font-family: "Fraunces", serif;
      font-weight: 500;
      font-size: 28px;
      letter-spacing: -0.01em;
      margin-bottom: 32px;
      color: var(--text-primary);
    }}
    h1 {{
      font-family: "Fraunces", serif;
      font-weight: 500;
      font-size: 36px;
      letter-spacing: -0.02em;
      line-height: 1.15;
      margin: 0 0 12px;
    }}
    .lead {{
      color: var(--text-secondary);
      margin-bottom: 32px;
    }}
    .langs {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      margin-bottom: 24px;
    }}
    .langs a {{
      display: block;
      padding: 14px 16px;
      border: 1px solid var(--border);
      border-radius: 12px;
      color: var(--text-primary);
      text-decoration: none;
      background: var(--bg-secondary);
      transition: border-color 120ms ease;
    }}
    .langs a:hover {{
      border-color: var(--accent);
      color: var(--accent-soft);
    }}
    .langs .label {{
      display: block;
      font-weight: 500;
      font-size: 16px;
    }}
    .langs .code {{
      display: block;
      color: var(--text-secondary);
      font-size: 13px;
      margin-top: 2px;
      font-family: "Geist Mono", ui-monospace, Menlo, Consolas, monospace;
      letter-spacing: 0.04em;
    }}
    footer {{
      margin-top: 32px;
      color: var(--text-secondary);
      font-size: 13px;
    }}
    footer a {{ color: var(--accent); text-decoration: none; }}
    @media (max-width: 420px) {{
      .langs {{ grid-template-columns: 1fr; }}
    }}
  </style>
  <script>
    // Auto-redirect to the visitor's preferred language if it matches one we ship.
    // Fired before render so the picker is shown only when no auto-match is found
    // (or when the page is hit with ?stay=1).
    (function () {{
      try {{
        if (location.search.indexOf('stay=1') !== -1) return;
        var supported = {js_locales};
        var prefs = (navigator.languages || [navigator.language || 'en'])
          .map(function (l) {{ return l.toLowerCase(); }});
        for (var i = 0; i < prefs.length; i++) {{
          var p = prefs[i];
          // try full match first (e.g. pt-br), then language tag (e.g. pt → pt-br fallback)
          if (supported.indexOf(p) !== -1) {{
            location.replace('./' + p + '/');
            return;
          }}
          var base = p.split('-')[0];
          for (var j = 0; j < supported.length; j++) {{
            if (supported[j].split('-')[0] === base) {{
              location.replace('./' + supported[j] + '/');
              return;
            }}
          }}
        }}
      }} catch (e) {{ /* graceful fallback to picker */ }}
    }})();
  </script>
</head>
<body>
  <main>
    <div class="brand">Visara</div>
    <h1>Terms of Service</h1>
    <p class="lead">Choose your language</p>

    <div class="langs">{lang_buttons}</div>

    <footer>
      Operated by İsmail Taşpınar (IT Apps) · <a href="mailto:itapps.contact@gmail.com">itapps.contact@gmail.com</a>
    </footer>
  </main>
</body>
</html>
"""


def render_markdown(md_path: Path) -> str:
    raw = md_path.read_text(encoding="utf-8")
    html = markdown.markdown(
        raw,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        output_format="html5",
    )
    # First <p> after <h1> that contains "Effective" / "Yürürlük" / "Gültig" /
    # "Fecha" / "Date" / "Data de vigência" → mark it as .meta.
    html = re.sub(
        r"(<h1[^>]*>.*?</h1>\s*<p)>(\s*<strong>(?:"
        r"Last updated|Son güncelleme|Effective date|Yürürlük tarihi|Gültig ab|Fecha de entrada|"
        r"Date d&#8217;entrée|Date d'entrée|Data de vigência"
        r"))",
        r'\1 class="meta">\2',
        html,
        count=1,
        flags=re.DOTALL,
    )
    return html


def lang_links_for(current: str) -> str:
    parts = []
    for code, _src, label, _html_lang in LOCALES:
        if code == current:
            parts.append(f'<a href="../{code}/" class="current">{label}</a>')
        else:
            parts.append(f'<a href="../{code}/">{label}</a>')
    return "\n      ".join(parts)


def build_locale_page(code: str, src_filename: str, html_lang: str) -> None:
    src = SRC / src_filename
    if not src.exists():
        raise SystemExit(f"Missing source: {src}")

    body = render_markdown(src)
    title = {
        "en": "Terms of Service",
        "tr": "Kullanım Koşulları",
        "de": "Nutzungsbedingungen",
        "es": "Términos de Servicio",
        "fr": "Conditions d'Utilisation",
        "pt-br": "Termos de Serviço",
    }[code]
    description = {
        "en": "The Terms of Service that govern your use of Visara, including subscriptions, refunds, and disclaimers.",
        "tr": "Visara kullanımınızı düzenleyen Kullanım Koşulları — abonelikler, iadeler ve sorumluluk reddi dâhil.",
        "de": "Die Nutzungsbedingungen, die Ihre Nutzung von Visara regeln — Abonnements, Erstattungen und Haftungsausschlüsse.",
        "es": "Términos de Servicio que rigen tu uso de Visara — suscripciones, reembolsos y exenciones de responsabilidad.",
        "fr": "Conditions de Service qui régissent votre utilisation de Visara — abonnements, remboursements et avis de non-responsabilité.",
        "pt-br": "Termos de Serviço que regem seu uso da Visara — assinaturas, reembolsos e isenções de responsabilidade.",
    }[code]

    out_dir = HERE / code
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "index.html"
    out.write_text(
        PAGE_TEMPLATE.format(
            html_lang=html_lang,
            locale=code,
            title=title,
            description=description.replace('"', "&quot;"),
            lang_links=lang_links_for(code),
            body=body,
        ),
        encoding="utf-8",
    )
    print(f"  · wrote {out.relative_to(HERE.parent)}  ({len(out.read_text())} bytes)")


def build_index() -> None:
    buttons = []
    for code, _src, label, _html_lang in LOCALES:
        buttons.append(
            f'<a href="./{code}/?stay=1"><span class="label">{label}</span>'
            f'<span class="code">{code.upper()}</span></a>'
        )
    hreflang = []
    for code, _src, _label, html_lang in LOCALES:
        hreflang.append(
            f'<link rel="alternate" hreflang="{html_lang}" '
            f'href="https://itappscontact.github.io/visara-terms/{code}/" />'
        )
    hreflang.append(
        '<link rel="alternate" hreflang="x-default" '
        'href="https://itappscontact.github.io/visara-terms/en/" />'
    )

    js_locales = "[" + ", ".join(f'"{c}"' for c, *_ in LOCALES) + "]"

    out = HERE / "index.html"
    out.write_text(
        INDEX_TEMPLATE.format(
            lang_buttons="\n      ".join(buttons),
            hreflang_tags="\n  ".join(hreflang),
            js_locales=js_locales,
        ),
        encoding="utf-8",
    )
    print(f"  · wrote {out.relative_to(HERE.parent)}  ({len(out.read_text())} bytes)")


def write_nojekyll() -> None:
    p = HERE / ".nojekyll"
    p.write_text("", encoding="utf-8")
    print(f"  · wrote {p.relative_to(HERE.parent)}")


def main() -> None:
    print("Visara terms site build")
    print("=====================")
    write_nojekyll()
    build_index()
    for code, src, _label, html_lang in LOCALES:
        build_locale_page(code, src, html_lang)
    for code in RETIRED:
        (HERE / code).mkdir(exist_ok=True)
        (HERE / code / "index.html").write_text(
            '<!doctype html><html lang="en"><head><meta charset="utf-8" /><title>Visara</title>'
            '<meta name="robots" content="noindex" /><meta http-equiv="refresh" content="0; url=../en/" />'
            '</head><body><a href="../en/">Continue in English</a></body></html>\n',
            encoding="utf-8",
        )
    print("Done.")


if __name__ == "__main__":
    main()
