"""
Global Header & Footer Sync Engine for Static GitHub Pages
Single source of truth:
  - partials/header.html
  - partials/footer.html

Automatically sets {{HOME_PREFIX}} to "" for index.html and "/" for all subpages.
"""
import glob
import os
import re

HEADER_START = "<!-- GLOBAL:HEADER:START -->"
HEADER_END = "<!-- GLOBAL:HEADER:END -->"
FOOTER_START = "<!-- GLOBAL:FOOTER:START -->"
FOOTER_END = "<!-- GLOBAL:FOOTER:END -->"


def load_partial(path: str, home_prefix: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().replace("{{HOME_PREFIX}}", home_prefix)


def sync_all() -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    header_path = os.path.join(root, "partials", "header.html")
    footer_path = os.path.join(root, "partials", "footer.html")

    html_files = sorted(glob.glob(os.path.join(root, "*.html")))
    updated_count = 0

    for filepath in html_files:
        fname = os.path.basename(filepath)
        home_prefix = "" if fname == "index.html" else "/"

        header_block = f"  {HEADER_START}\n{load_partial(header_path, home_prefix)}\n  {HEADER_END}"
        footer_block = f"  {FOOTER_START}\n{load_partial(footer_path, home_prefix)}\n  {FOOTER_END}"

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        orig = content

        # 1. Sync Header (+ Mobile Nav Overlay)
        if HEADER_START in content and HEADER_END in content:
            content = re.sub(
                rf"[ \t]*{re.escape(HEADER_START)}.*?{re.escape(HEADER_END)}",
                lambda _: header_block,
                content,
                count=1,
                flags=re.DOTALL,
            )
        else:
            h_start_match = re.search(r'[ \t]*<header class="site-header\b', content)
            main_match = re.search(r'[ \t]*(?:<!--\s*Main Content Landmark\s*-->\s*)?<main\b', content)
            if not h_start_match or not main_match:
                raise RuntimeError(f"Could not locate <header>..<main> in {fname}")
            content = (
                content[: h_start_match.start()]
                + header_block
                + "\n\n"
                + content[main_match.start() :]
            )

        # 2. Sync Footer
        if FOOTER_START in content and FOOTER_END in content:
            content = re.sub(
                rf"[ \t]*{re.escape(FOOTER_START)}.*?{re.escape(FOOTER_END)}",
                lambda _: footer_block,
                content,
                count=1,
                flags=re.DOTALL,
            )
        else:
            f_match = re.search(r'[ \t]*<footer class="site-footer">.*?</footer>', content, flags=re.DOTALL)
            if not f_match:
                raise RuntimeError(f"Could not locate <footer> in {fname}")
            content = content[: f_match.start()] + footer_block + content[f_match.end() :]

        if content != orig:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            updated_count += 1
            print(f"Synced: {fname}")
        else:
            print(f"Up-to-date: {fname}")

    print(f"Done. {updated_count} file(s) updated.")
    return updated_count


if __name__ == "__main__":
    sync_all()
