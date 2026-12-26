#!/usr/bin/env python3
"""Build docs/design-review.html from docs/design-spec.md, docs/rubrics.md, and docs/templates/*."""
import re, html, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "design-review.html"


def inline(text):
    s = html.escape(text)
    code_spans = []

    def stash(m):
        code_spans.append(m.group(1))
        return f"\x00CODE{len(code_spans)-1}\x00"

    s = re.sub(r"`([^`]+)`", stash, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\x00CODE(\d+)\x00", lambda m: f"<code>{code_spans[int(m.group(1))]}</code>", s)
    return s


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    cells, cur, in_code = [], "", False
    for ch in line:
        if ch == "`":
            in_code = not in_code
            cur += ch
        elif ch == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


def slugify(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "section"


def is_table_sep(line):
    return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", line))


def md_to_html(text, prefix=""):
    lines = text.splitlines()
    out = []
    i = 0
    if lines and lines[0].strip() == "---":
        j = 1
        while j < len(lines) and lines[j].strip() != "---":
            j += 1
        if j < len(lines):
            fm = "\n".join(lines[: j + 1])
            out.append(
                '<div class="frontmatter"><div class="fm-label">Frontmatter</div>'
                f"<pre><code>{html.escape(fm)}</code></pre></div>"
            )
            i = j + 1

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append(f'<pre class="code"><code>{html.escape(chr(10).join(buf))}</code></pre>')
            continue

        if not stripped:
            i += 1
            continue

        if re.match(r"^\s*---+\s*$", line):
            out.append("<hr>")
            i += 1
            continue

        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            content = m.group(2)
            anchor = prefix + slugify(content)
            out.append(f'<h{level} id="{anchor}">{inline(content)}</h{level}>')
            i += 1
            continue

        if "|" in line and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            header = split_row(line)
            aligns = []
            for c in split_row(lines[i + 1]):
                c = c.strip()
                if c.startswith(":") and c.endswith(":"):
                    aligns.append("center")
                elif c.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            out.append('<div class="table-wrap"><table>')
            out.append(
                "<thead><tr>"
                + "".join(
                    f'<th style="text-align:{aligns[k] if k < len(aligns) else "left"}">{inline(h)}</th>'
                    for k, h in enumerate(header)
                )
                + "</tr></thead><tbody>"
            )
            for r in rows:
                out.append(
                    "<tr>"
                    + "".join(
                        f'<td style="text-align:{aligns[k] if k < len(aligns) else "left"}">{inline(c)}</td>'
                        for k, c in enumerate(r)
                    )
                    + "</tr>"
                )
            out.append("</tbody></table></div>")
            continue

        if stripped.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{md_to_html(chr(10).join(buf), prefix)}</blockquote>")
            continue

        if re.match(r"^\s*[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                item = re.sub(r"^\s*[-*]\s+", "", lines[i])
                i += 1
                while (
                    i < len(lines)
                    and lines[i].strip()
                    and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i])
                    and not re.match(r"^#{1,6}\s", lines[i].strip())
                    and not lines[i].strip().startswith("```")
                    and "|" not in lines[i]
                ):
                    item += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline(item)}</li>")
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                i += 1
                while (
                    i < len(lines)
                    and lines[i].strip()
                    and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i])
                    and not re.match(r"^#{1,6}\s", lines[i].strip())
                ):
                    item += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline(item)}</li>")
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        buf = [stripped]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip()
            and not re.match(r"^#{1,6}\s", lines[i].strip())
            and not lines[i].strip().startswith("```")
            and not re.match(r"^\s*[-*]\s+", lines[i])
            and not re.match(r"^\s*\d+\.\s+", lines[i])
            and not lines[i].strip().startswith(">")
            and not re.match(r"^\s*---+\s*$", lines[i])
            and not ("|" in lines[i] and i + 1 < len(lines) and is_table_sep(lines[i + 1]))
        ):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)


def collect_headings(md):
    hs = []
    for line in md.splitlines():
        m = re.match(r"^(#{1,3})\s+(.*)$", line.strip())
        if m:
            hs.append((len(m.group(1)), m.group(2)))
    return hs


def toc_html(md, prefix):
    items = []
    for level, text in collect_headings(md):
        if level > 3:
            continue
        anchor = prefix + slugify(text)
        label = re.sub(r"[`*]", "", text)
        items.append(f'<a class="toc-l{level}" href="#{anchor}">{html.escape(label)}</a>')
    return "".join(items)


def main():
    spec_md = (ROOT / "docs/design-spec.md").read_text()
    rubrics_md = (ROOT / "docs/rubrics.md").read_text()
    research_path = ROOT / "docs/research-persona-workflows.md"
    research_md = research_path.read_text() if research_path.exists() else ""
    acceptance_path = ROOT / "docs/skill-acceptance-criteria.md"
    acceptance_md = acceptance_path.read_text() if acceptance_path.exists() else ""
    templates = sorted((ROOT / "docs/templates").glob("*"))

    spec_html = md_to_html(spec_md, "spec-")
    rubrics_html = md_to_html(rubrics_md, "rub-")
    research_html = md_to_html(research_md, "research-") if research_md else ""
    acceptance_html = md_to_html(acceptance_md, "accept-") if acceptance_md else ""

    tpl_sections = []
    for t in templates:
        content = t.read_text()
        tpl_sections.append(
            f"""
    <section class="template" id="tpl-{t.name}">
      <h3>{t.name}</h3>
      <div class="filepath">docs/templates/{t.name}</div>
      <pre class="code template-code"><code>{html.escape(content)}</code></pre>
    </section>"""
        )

    generated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SDLC Harness — Design Review</title>
<style>
  :root {{
    --bg: #f6f7f9; --panel: #ffffff; --ink: #1c2430; --muted: #5c6b7f;
    --accent: #2f5fd0; --accent-soft: #eaf0ff; --border: #dfe4ea;
    --code-bg: #0f172a; --code-ink: #e6edf7;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
         background: var(--bg); color: var(--ink); line-height: 1.6; }}
  .layout {{ display: grid; grid-template-columns: 290px minmax(0, 1fr); min-height: 100vh; }}
  nav {{ position: sticky; top: 0; align-self: start; height: 100vh; overflow-y: auto; background: var(--panel);
         border-right: 1px solid var(--border); padding: 22px 18px; }}
  nav h2 {{ font-size: 13px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin: 0 0 10px; }}
  nav .nav-title {{ font-size: 18px; font-weight: 700; margin: 0 0 18px; }}
  nav a {{ display: block; padding: 4px 8px; border-radius: 6px; color: var(--ink); text-decoration: none; font-size: 13.5px; }}
  nav a:hover {{ background: var(--accent-soft); color: var(--accent); }}
  nav a.toc-l1 {{ font-weight: 700; margin-top: 12px; }}
  nav a.toc-l2 {{ padding-left: 16px; color: var(--muted); }}
  nav a.toc-l3 {{ padding-left: 28px; color: var(--muted); font-size: 12.5px; }}
  nav .group-sep {{ height: 1px; background: var(--border); margin: 14px 0; }}
  main {{ padding: 34px 46px 80px; max-width: 1120px; }}
  header.hero {{ background: linear-gradient(135deg, #1e3a8a, #2f5fd0); color: #fff; border-radius: 14px;
                 padding: 28px 32px; margin-bottom: 28px; }}
  header.hero h1 {{ margin: 0 0 6px; font-size: 28px; }}
  header.hero p {{ margin: 0; opacity: .92; }}
  header.hero .meta {{ margin-top: 14px; font-size: 13px; opacity: .85; }}
  section.block {{ background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
                   padding: 30px 38px; margin-bottom: 26px; }}
  section.block > h1 {{ margin-top: 0; font-size: 26px; border-bottom: 2px solid var(--accent-soft); padding-bottom: 10px; }}
  h2 {{ font-size: 21px; margin-top: 30px; }}
  h3 {{ font-size: 17px; margin-top: 24px; }}
  p, li {{ font-size: 15px; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 87%;
          background: #eef1f5; padding: 2px 6px; border-radius: 5px; }}
  pre.code {{ background: var(--code-bg); color: var(--code-ink); padding: 16px 18px; border-radius: 10px;
              overflow-x: auto; line-height: 1.45; }}
  pre.code code {{ background: transparent; padding: 0; color: inherit; font-size: 13px; }}
  pre.template-code {{ max-height: 520px; }}
  .table-wrap {{ overflow-x: auto; margin: 14px 0; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 14px; }}
  th, td {{ border: 1px solid var(--border); padding: 8px 10px; vertical-align: top; }}
  th {{ background: #f0f3f8; font-weight: 600; }}
  tbody tr:nth-child(even) {{ background: #fafbfc; }}
  blockquote {{ border-left: 4px solid var(--accent); margin: 12px 0; padding: 6px 16px; background: var(--accent-soft); border-radius: 0 8px 8px 0; }}
  .frontmatter {{ background: #f8fafc; border: 1px dashed var(--border); border-radius: 10px; padding: 10px 14px; margin: 12px 0 18px; }}
  .fm-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin-bottom: 4px; }}
  .frontmatter pre {{ margin: 0; white-space: pre-wrap; }}
  .frontmatter code {{ background: transparent; padding: 0; }}
  .filepath {{ font-family: ui-monospace, Menlo, monospace; font-size: 12.5px; color: var(--muted); margin-bottom: 8px; }}
  .note {{ background: #fff8e6; border: 1px solid #f0dca4; border-radius: 10px; padding: 12px 16px; margin-bottom: 22px; font-size: 14px; }}
  a {{ color: var(--accent); }}
  @media (max-width: 900px) {{ .layout {{ grid-template-columns: 1fr; }} nav {{ position: static; height: auto; }} main {{ padding: 20px; }} }}
</style>
</head>
<body>
<div class="layout">
  <nav>
    <div class="nav-title">SDLC Harness</div>
    <h2>Design Review</h2>
    <a class="toc-l1" href="#design-spec">Design Spec</a>
    {toc_html(spec_md, "spec-")}
    <div class="group-sep"></div>
    <a class="toc-l1" href="#rubrics">Rubrics &amp; Interrogation</a>
    {toc_html(rubrics_md, "rub-")}
    <div class="group-sep"></div>
    <a class="toc-l1" href="#acceptance">Acceptance Criteria</a>
    {toc_html(acceptance_md, "accept-") if acceptance_md else ''}
    <div class="group-sep"></div>
    <a class="toc-l1" href="#research">Research</a>
    {toc_html(research_md, "research-") if research_md else ''}
    <div class="group-sep"></div>
    <a class="toc-l1" href="#templates">Templates</a>
    {''.join(f'<a class="toc-l2" href="#tpl-{t.name}">{t.name}</a>' for t in templates)}
  </nav>
  <main>
    <header class="hero">
      <h1>SDLC Harness — Design Review (v0.5)</h1>
      <p>PO → UX → Architecture → Development (QA + Security embedded) → PR Reviewer (separate worktree, risk-rated PR approval) → Delivery, with HITL / Autonomous modes and evidence-bound gates.</p>
      <div class="meta">Generated {generated} · Sources: docs/design-spec.md · docs/rubrics.md · docs/templates/*</div>
    </header>
    <div class="note">
      <strong>Status:</strong> all design decisions O1–O13 are recorded in Design Spec §12 (default mode <code>autonomous</code>; artifact root <code>./docs/artifacts</code>). Next step: build the reusable skill package.
    </div>
    <section class="block" id="design-spec">
      {spec_html}
    </section>
    <section class="block" id="rubrics">
      {rubrics_html}
    </section>
    {f'<section class="block" id="acceptance">{acceptance_html}</section>' if acceptance_md else ''}
    {f'<section class="block" id="research">{research_html}</section>' if research_md else ''}
    <section class="block" id="templates">
      <h1>Templates</h1>
      <p>Artifact and state templates used by the workflow.</p>
      {''.join(tpl_sections)}
    </section>
  </main>
</div>
</body>
</html>
"""

    OUT.write_text(page)
    print(f"Wrote {OUT} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
