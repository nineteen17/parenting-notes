"""Builds this website from the Markdown notes in the parent folder.

The notes are only read, never changed.

    pip install markdown-it-py
    python build_site.py
"""
import html
import re
from pathlib import Path

from markdown_it import MarkdownIt

OUT = Path(__file__).resolve().parent
SITE = "The Everyday Parenting Toolkit: Notes"

NOTES = sorted(OUT.parent.glob("0*.md"))
PAGES = {
    n.name: "index.html" if n.name.startswith("00") else re.sub(r"[^a-z0-9]+", "-", n.stem.lower()).strip("-") + ".html"
    for n in NOTES
}

CSS = """
:root{--bg:#fff;--fg:#24292f;--muted:#59636e;--line:#d8dee4;--link:#0a5cc2;--quote:#f3f6f9;--bar:#3b82c4;--side:#f8f9fa}
@media (prefers-color-scheme:dark){:root{--bg:#1f1f1f;--fg:#d4d4d4;--muted:#a0a0a0;--line:#3c3c3c;--link:#6cb6ff;--quote:#292929;--bar:#4a90c8;--side:#181818}}
*{box-sizing:border-box}
html{color-scheme:light dark}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe WPC","Segoe UI",system-ui,Ubuntu,sans-serif}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
main p a{text-decoration:underline;text-underline-offset:2px}
.layout{display:grid;grid-template-columns:290px minmax(0,1fr)}
.side{position:sticky;top:0;height:100vh;overflow-y:auto;background:var(--side);border-right:1px solid var(--line);padding:20px 16px;font-size:14px;line-height:1.4}
.side ul{list-style:none;margin:0;padding:0}
.side a{display:block;padding:6px 8px;border-radius:4px;color:var(--fg)}
.side a:hover{background:var(--line);text-decoration:none}
.side a[aria-current]{color:var(--link)}
.chap>summary{font-weight:400;padding:6px 8px 6px 22px;text-indent:-14px;border-radius:4px}
.chap>summary:hover{background:var(--line)}
.chap.here>summary{font-weight:600;color:var(--link)}
.side ul ul{margin:2px 0 10px 10px;border-left:1px solid var(--line);padding-left:6px}
.side ul ul a{padding:4px 8px;color:var(--muted)}
.side summary{cursor:pointer;user-select:none;-webkit-user-select:none;touch-action:manipulation}
.menu>summary{font-weight:600;padding:4px 8px}
main{max-width:900px;width:100%;margin:0 auto;padding:24px 32px 80px;overflow-wrap:break-word}
h1,h2,h3{line-height:1.25;font-weight:600;scroll-margin-top:16px}
h1{font-size:2em;margin:.4em 0 .6em;padding-bottom:.3em;border-bottom:1px solid var(--line)}
h2{font-size:1.5em;margin:1.2em 0 .7em}
h3{font-size:1.2em;margin:1.3em 0 .6em}
p,ul,ol{margin:0 0 .8em}li{margin:.25em 0}
main ul,main ol{padding-left:1.8em}
blockquote{margin:0 0 1em;padding:.7em 1em;background:var(--quote);border-left:5px solid var(--bar);border-radius:2px}
blockquote>:last-child{margin-bottom:0}
hr{border:0;border-top:1px solid var(--line);margin:2em 0}
blockquote hr{margin:1.2em 0 .4em}
.tbl{overflow-x:auto;margin:0 0 1em}
table{border-collapse:collapse;min-width:60%}
th,td{padding:7px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{border-bottom-width:2px}
li.task{list-style:none;margin-left:-1.4em}
li.task label{display:flex;gap:.6em;align-items:flex-start}
li.task input{margin:.4em 0 0;flex:none}
@media (max-width:860px){.layout{display:block}.side{z-index:10;height:auto;overflow:visible;border-right:0;border-bottom:1px solid var(--line);padding:0;font-size:16px}.menu>summary{padding:13px 16px}.chap>summary{padding:10px 8px 10px 22px}.menu>ul{position:absolute;top:100%;left:0;right:0;max-height:calc(100vh - 52px);max-height:calc(100dvh - 52px);overflow-y:auto;overscroll-behavior:contain;background:var(--side);border-bottom:1px solid var(--line);padding:8px 12px 24px;box-shadow:0 12px 24px rgba(0,0,0,.25)}.side a{padding:10px 8px}.side ul ul a{padding:9px 8px}h1,h2,h3{scroll-margin-top:68px}main{padding:16px 16px 60px}h1{font-size:1.6em}h2{font-size:1.35em}th,td{padding:6px 8px}}
@media print{.side{display:none}.layout{display:block}}
"""

JS = """
// On phones the menu is a bar fixed to the top: closed at first, and closed again after use.
const menu=document.querySelector('.menu');
const phone=matchMedia('(max-width:860px)');
const setMenu=()=>{menu.open=!phone.matches};
setMenu();
phone.addEventListener('change',setMenu);
document.addEventListener('click',e=>{
  if(phone.matches&&(e.target.closest('.side a')||!e.target.closest('.side')))menu.open=false;
});
document.addEventListener('keydown',e=>{if(phone.matches&&e.key==='Escape')menu.open=false});
// One tap on a chapter expands it; two quick taps open it.
// Timed by hand because phones don't reliably send a double-click event.
let lastTap={};
document.querySelectorAll('.chap>summary').forEach(title=>title.addEventListener('click',e=>{
  if(!e.detail)return; // keyboard use only expands
  if(lastTap.title===title&&e.timeStamp-lastTap.time<400){
    e.preventDefault();
    lastTap={};
    title.parentElement.open=true;
    title.parentElement.querySelector('a').click();
  }else lastTap={title,time:e.timeStamp};
}));
// Remember ticked checklist items in this browser only.
document.querySelectorAll('li.task input').forEach((box,i)=>{
  const key=location.pathname+'#task'+i;
  try{box.checked=localStorage.getItem(key)==='1'}catch{}
  box.addEventListener('change',()=>{try{localStorage.setItem(key,box.checked?'1':'0')}catch{}});
});
"""


def rewrite_link(match):
    # A KeyError here means a broken link in the notes.
    return f"]({PAGES[match[1]]}{match[2] or ''})"


def write(name, text):
    (OUT / name).write_text(text, encoding="utf-8", newline="\n")


def build():
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    texts = {n.name: n.read_text(encoding="utf-8") for n in NOTES}
    titles = {k: "Overview" if k.startswith("00") else re.search(r"^# (.+)$", t, re.M)[1] for k, t in texts.items()}

    bodies, outline = {}, {}
    for name, text in texts.items():
        body = md.render(re.sub(r"\]\(<([^>#]+\.md)(#[^>]*)?>\)", rewrite_link, text))
        body = body.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
        body = re.sub(
            r"<li>\[ \] (.*?)</li>",
            r'<li class="task"><label><input type="checkbox"><span>\1</span></label></li>',
            body,
            flags=re.S,
        )

        # Move each section anchor onto its heading, and list the headings in the sidebar.
        sections = []

        def heading(m):
            label = re.sub(r"\s*\(pp?\. [^)]*\)$", "", re.sub(r"<[^>]+>", "", m[2]))
            anchor = m[1] or f"h{len(sections)}"
            sections.append((anchor, label))
            return f'<h2 id="{anchor}">{m[2]}</h2>'

        body = re.sub(r'(?:<p><a id="(s\d+)"></a></p>\s*)?<h2>(.*?)</h2>', heading, body)

        bodies[name], outline[name] = body, sections

    for name, body in bodies.items():
        # Each chapter expands in the menu; only the links inside it move the page.
        items = []
        for other, title in titles.items():
            here = other == name
            page = PAGES[other]
            top = "Start of overview" if other.startswith("00") else "Start of chapter"
            current = ' aria-current="page"' if here else ""
            links = f'<li><a href="{page}#top"{current}>{top}</a></li>'
            links += "".join(f'<li><a href="{page}#{a}">{l}</a></li>' for a, l in outline[other])
            state = "chap here" if here else "chap"
            opened = " open" if here else ""
            items.append(
                f'<li><details class="{state}"{opened}><summary>{html.escape(title, quote=False)}</summary>'
                f"<ul>{links}</ul></details></li>"
            )

        page_title = SITE if name.startswith("00") else f"{titles[name]} | {SITE}"
        write(PAGES[name], f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{html.escape(page_title, quote=False)}</title>
<link rel="stylesheet" href="style.css">
</head>
<body id="top">
<div class="layout">
<nav class="side" aria-label="Chapters"><details class="menu" open><summary>Menu</summary><ul>{"".join(items)}</ul></details></nav>
<main>
{body}</main>
</div>
<script src="site.js"></script>
</body>
</html>
""")

    write("style.css", CSS.lstrip())
    write("site.js", JS.lstrip())
    write(".nojekyll", "")
    print("Built", len(NOTES), "pages")


if __name__ == "__main__":
    build()
