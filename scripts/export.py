#!/usr/bin/env python3
"""Exporta las entradas publicadas de un WordPress a Markdown.

Lee la API REST pública (/wp-json/wp/v2/posts), que solo devuelve entradas
con estado "publish" a usuarios no autenticados, y escribe una carpeta por
entrada en posts/AAAA/AAAA-MM-DD-slug/ con index.md y sus imágenes.

Uso:
    python scripts/export.py --site https://manuherran.com --out .
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

USER_AGENT = "wp-markdown-archiver/1.0 (+https://github.com)"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".avif", ".bmp"}
PER_PAGE = 100

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT


def get(url, params=None, retries=4):
    for attempt in range(retries):
        try:
            r = session.get(url, params=params, timeout=60)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {r.status_code}")
            return r
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as e:
            if attempt == retries - 1:
                raise
            wait = 2 ** attempt * 3
            print(f"  reintento en {wait}s ({e})", file=sys.stderr)
            time.sleep(wait)


def fetch_all(api, endpoint, extra=None):
    """Recorre todas las páginas de un endpoint de colección."""
    items, page = [], 1
    while True:
        params = {"per_page": PER_PAGE, "page": page}
        params.update(extra or {})
        r = get(f"{api}/{endpoint}", params)
        if r.status_code == 400 and page > 1:
            break  # página fuera de rango
        r.raise_for_status()
        batch = r.json()
        items.extend(batch)
        total_pages = int(r.headers.get("X-WP-TotalPages", "1"))
        print(f"  {endpoint}: página {page}/{total_pages}", file=sys.stderr)
        if page >= total_pages or not batch:
            break
        page += 1
    return items


def text(html):
    """Texto plano a partir de un fragmento HTML (títulos, extractos)."""
    return BeautifulSoup(html or "", "html.parser").get_text(" ", strip=True)


def yaml_str(value):
    # Una cadena JSON es una cadena YAML válida y escapa todo lo necesario.
    return json.dumps(value, ensure_ascii=False)


def yaml_list(values):
    return "[" + ", ".join(yaml_str(v) for v in values) + "]"


def is_upload(url, site_host):
    p = urlparse(url)
    host = p.netloc.lower().removeprefix("www.")
    return host in (site_host, "i0.wp.com", "i1.wp.com", "i2.wp.com") and "/wp-content/uploads/" in p.path


def is_image(url):
    return Path(urlparse(url).path).suffix.lower() in IMAGE_EXT


def local_name(url, used):
    """Nombre de archivo local estable y sin colisiones para una URL."""
    path = urlparse(url).path
    name = unquote(Path(path).name) or "imagen"
    name = re.sub(r"[^\w.\-]", "_", name)
    if name in used and used[name] != url:
        stem, ext = os.path.splitext(name)
        name = f"{stem}-{hashlib.sha1(url.encode()).hexdigest()[:8]}{ext}"
    used[name] = url
    return name


def download(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return True  # ya descargada en una ejecución anterior
    try:
        r = get(url)
    except Exception as e:  # noqa: BLE001
        print(f"  aviso: no se pudo descargar {url}: {e}", file=sys.stderr)
        return False
    if r.status_code != 200:
        print(f"  aviso: {url} devolvió HTTP {r.status_code}", file=sys.stderr)
        return False
    dest.write_bytes(r.content)
    return True


def clean_upload_url(url):
    # Quita el CDN de Jetpack (i0.wp.com/dominio/...) y parámetros de tamaño.
    p = urlparse(url)
    if p.netloc.startswith("i") and p.netloc.endswith(".wp.com"):
        url = "https://" + p.path.lstrip("/")
        p = urlparse(url)
    return p._replace(query="", fragment="").geturl()


def localize_images(soup, site, site_host, post_dir, used):
    """Descarga las imágenes del sitio y reescribe las referencias a rutas locales."""
    mapping = {}

    def localize(url):
        if not url:
            return url
        absolute = urljoin(site + "/", url)
        if not (is_upload(absolute, site_host) and is_image(absolute)):
            return url
        clean = clean_upload_url(absolute)
        if clean in mapping:
            return mapping[clean]
        name = local_name(clean, used)
        if download(clean, post_dir / name):
            mapping[clean] = name
            return name
        return url

    for img in soup.find_all("img"):
        # Si hay srcset, se prefiere la variante más grande.
        src = img.get("data-orig-file") or img.get("data-src") or img.get("src")
        srcset = img.get("srcset") or img.get("data-srcset")
        if srcset:
            candidates = []
            for part in srcset.split(","):
                bits = part.strip().split()
                if bits:
                    w = int(bits[1][:-1]) if len(bits) > 1 and bits[1].endswith("w") and bits[1][:-1].isdigit() else 0
                    candidates.append((w, bits[0]))
            if candidates:
                src = max(candidates)[1]
        img["src"] = localize(src)
        for attr in ("srcset", "sizes", "data-src", "data-srcset", "data-orig-file"):
            img.attrs.pop(attr, None)

    for a in soup.find_all("a", href=True):
        a["href"] = localize(a["href"])


def preprocess(soup):
    # Los iframes (vídeos, mapas) no tienen equivalente en Markdown: se dejan como enlace.
    for iframe in soup.find_all("iframe"):
        src = iframe.get("src") or iframe.get("data-src")
        if src:
            p = soup.new_tag("p")
            a = soup.new_tag("a", href=src)
            a.string = src
            p.append(a)
            iframe.replace_with(p)
        else:
            iframe.decompose()
    for tag in soup.find_all(["script", "style", "noscript"]):
        tag.decompose()


def to_markdown(html):
    md = markdownify(html, heading_style="ATX", bullets="-", strip=["span"])
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


INDEX_HEADING = "Blog posts, newest first"


def norm_url(url):
    u = unquote(url or "").strip().lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    return u.rstrip("/")


def md_link_text(s):
    return s.replace("[", "(").replace("]", ")")


def listed_groups(api):
    """Lee la lista curada de la página /articles/ (sección "Blog posts, newest first").

    Devuelve una lista de (título del grupo, [(idioma, texto, url)]). Si la página
    no existe o cambia de estructura, devuelve una lista vacía.
    """
    try:
        r = get(f"{api}/pages", {"slug": "articles", "_fields": "content"})
        r.raise_for_status()
        pages = r.json()
    except Exception as e:  # noqa: BLE001
        print(f"  aviso: no se pudo leer /articles/: {e}", file=sys.stderr)
        return []
    if not pages:
        return []
    soup = BeautifulSoup(pages[0]["content"]["rendered"], "html.parser")
    heading = soup.find(string=lambda t: t and INDEX_HEADING in t)
    ul = heading.find_next("ul") if heading else None
    if not ul:
        return []
    groups = []
    for li in ul.find_all("li", recursive=False):
        b = li.find(["b", "strong"])
        group_title = b.get_text(" ", strip=True) if b else li.get_text(" ", strip=True)
        links = []
        for a in li.find_all("a", href=True):
            prev = a.previous_sibling
            lang = ""
            if isinstance(prev, str):
                m = re.search(r"([A-Z]{2})\s*:\s*$", prev)
                lang = m.group(1) if m else ""
            links.append((lang, a.get_text(" ", strip=True), a["href"]))
        groups.append((group_title, links))
    return groups


def write_index(out, api, site, index):
    by_url = {norm_url(e["link"]): e for e in index}
    used = set()
    lines = [f"# {INDEX_HEADING} / Entradas del blog, de la más reciente a la más antigua", ""]
    lines.append(f"{len(index)} entradas publicadas en {site}.")
    lines.append("")

    groups = listed_groups(api)
    for group_title, links in groups:
        lines.append(f"- **{md_link_text(group_title)}**")
        for lang, label, url in links:
            entry = by_url.get(norm_url(url))
            prefix = f"{lang}: " if lang else ""
            if entry:
                used.add(norm_url(url))
                lines.append(f"  - {prefix}[{md_link_text(label)}]({entry['path']}) ({url})")
            else:
                lines.append(f"  - {prefix}[{md_link_text(label)}]({url})")

    rest = sorted((e for e in index if norm_url(e["link"]) not in used),
                  key=lambda e: e["date"], reverse=True)
    if rest:
        lines += ["", "## Other posts / Otras entradas", ""]
        if groups:
            lines += [f"Entradas publicadas que no aparecen en la lista de {site}/articles/.", ""]
        for e in rest:
            lines.append(f"- {e['date'][:10]} [{md_link_text(e['title'])}]({e['path']})")
    (out / "INDICE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True, help="URL base del WordPress")
    ap.add_argument("--out", default=".", help="carpeta raíz del repositorio")
    args = ap.parse_args()

    site = args.site.rstrip("/")
    site_host = urlparse(site).netloc.lower().removeprefix("www.")
    api = f"{site}/wp-json/wp/v2"
    out = Path(args.out)
    posts_root = out / "posts"

    print("Leyendo categorías y etiquetas", file=sys.stderr)
    cats = {c["id"]: text(c["name"]) for c in fetch_all(api, "categories")}
    tags = {t["id"]: text(t["name"]) for t in fetch_all(api, "tags")}

    print("Leyendo entradas publicadas", file=sys.stderr)
    posts = fetch_all(api, "posts", {"status": "publish", "orderby": "date", "order": "asc",
                                     "_embed": "author,wp:featuredmedia"})

    kept = set()
    index = []
    for post in posts:
        if post.get("status", "publish") != "publish":
            continue
        date = post["date"][:10]
        year = date[:4]
        slug = unquote(post["slug"]) or str(post["id"])
        rel = Path(year) / f"{date}-{slug}"
        post_dir = posts_root / rel
        post_dir.mkdir(parents=True, exist_ok=True)
        kept.add(rel.as_posix())

        used = {}
        soup = BeautifulSoup(post["content"]["rendered"], "html.parser")
        preprocess(soup)
        localize_images(soup, site, site_host, post_dir, used)
        body = to_markdown(str(soup))

        embedded = post.get("_embedded", {})
        author = ""
        if embedded.get("author") and isinstance(embedded["author"][0], dict):
            author = embedded["author"][0].get("name", "")

        featured = ""
        media = embedded.get("wp:featuredmedia") or []
        if media and isinstance(media[0], dict) and media[0].get("source_url"):
            url = clean_upload_url(media[0]["source_url"])
            name = local_name(url, used)
            if download(url, post_dir / name):
                featured = name

        title = text(post["title"]["rendered"]) or slug
        fm = [
            "---",
            f"title: {yaml_str(title)}",
            f"date: {yaml_str(post['date'])}",
            f"modified: {yaml_str(post['modified'])}",
            f"slug: {yaml_str(slug)}",
            f"url: {yaml_str(post['link'])}",
            f"wordpress_id: {post['id']}",
        ]
        if author:
            fm.append(f"author: {yaml_str(author)}")
        fm.append(f"categories: {yaml_list([cats.get(i, str(i)) for i in post.get('categories', [])])}")
        fm.append(f"tags: {yaml_list([tags.get(i, str(i)) for i in post.get('tags', [])])}")
        if featured:
            fm.append(f"featured_image: {yaml_str(featured)}")
        excerpt = text(post.get("excerpt", {}).get("rendered", ""))
        if excerpt:
            fm.append(f"excerpt: {yaml_str(excerpt)}")
        fm.append("---")

        content = "\n".join(fm) + f"\n\n# {title}\n\n" + body
        (post_dir / "index.md").write_text(content, encoding="utf-8")

        # Borra imágenes que ya no usa la entrada.
        for f in post_dir.iterdir():
            if f.name != "index.md" and f.name not in used:
                f.unlink()

        index.append({"date": post["date"], "title": title, "link": post["link"],
                      "path": f"posts/{rel.as_posix()}/index.md"})
        print(f"  {rel.as_posix()}", file=sys.stderr)

    # Elimina entradas que ya no están publicadas.
    if posts_root.exists():
        for year_dir in posts_root.iterdir():
            if not year_dir.is_dir():
                continue
            for d in year_dir.iterdir():
                if d.is_dir() and f"{year_dir.name}/{d.name}" not in kept:
                    print(f"  retirada: {year_dir.name}/{d.name}", file=sys.stderr)
                    shutil.rmtree(d)
            if not any(year_dir.iterdir()):
                year_dir.rmdir()

    write_index(out, api, site, index)
    print(f"Hecho: {len(index)} entradas", file=sys.stderr)


if __name__ == "__main__":
    main()
