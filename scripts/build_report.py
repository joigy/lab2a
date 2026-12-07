#!/usr/bin/env python3
"""把 Markdown 报告渲染为 A4 PDF（Chrome 无头打印，支持中文字体）。"""
import os
import subprocess

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = r"""
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
body {
  font-family: "Songti SC", "STSong", "PingFang SC", serif;
  font-size: 10.8pt;
  line-height: 1.72;
  color: #1f2328;
  margin: 0;
}
h1, h2, h3, h4 { font-family: "PingFang SC", "Heiti SC", sans-serif; color: #0b3d91; }
h1 {
  font-size: 19pt;
  margin: 0 0 14px 0;
  padding-bottom: 6px;
  border-bottom: 2px solid #0b3d91;
  page-break-before: always;
}
h1:first-of-type { page-break-before: auto; }
h2 { font-size: 14pt; margin: 18px 0 8px; page-break-after: avoid; }
h3 { font-size: 12pt; margin: 14px 0 6px; page-break-after: avoid; }
p { margin: 6px 0; text-align: justify; }
ul, ol { margin: 6px 0 6px 1.4em; padding: 0; }
li { margin: 3px 0; }
code {
  font-family: Menlo, "SFMono-Regular", Consolas, monospace;
  font-size: 8.8pt;
  background: #f3f4f6;
  padding: 1px 4px;
  border-radius: 3px;
  color: #b31d28;
}
pre {
  font-family: Menlo, "SFMono-Regular", Consolas, monospace;
  font-size: 8.3pt;
  line-height: 1.5;
  background: #f6f8fa;
  border: 1px solid #d0d7de;
  border-left: 3px solid #2f81f7;
  border-radius: 4px;
  padding: 8px 10px;
  margin: 8px 0;
  white-space: pre-wrap;
  word-break: break-word;
  page-break-inside: avoid;
}
pre code { background: none; padding: 0; color: #24292f; font-size: 8.3pt; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0;
  font-size: 9.2pt;
  page-break-inside: avoid;
}
th, td { border: 1px solid #c9d1d9; padding: 5px 7px; vertical-align: top; }
th { background: #eef2f7; font-family: "PingFang SC", sans-serif; }
blockquote {
  border-left: 4px solid #d0d7de;
  color: #57606a;
  margin: 8px 0;
  padding: 2px 12px;
  background: #fafbfc;
}
img.fig {
  display: block;
  width: 100%;
  max-width: 100%;
  margin: 8px auto 2px;
  border: 1px solid #d0d7de;
  border-radius: 4px;
  page-break-inside: avoid;
}
p.caption {
  text-align: center;
  font-size: 9pt;
  color: #57606a;
  margin: 2px 0 12px;
  font-family: "PingFang SC", sans-serif;
}
.cover {
  height: 245mm;
  display: flex;
  flex-direction: column;
  justify-content: center;
  page-break-after: always;
}
.cover-course { font-size: 16pt; color: #57606a; text-align: center; font-family: "PingFang SC", sans-serif; }
.cover-title { font-size: 32pt; font-weight: bold; color: #0b3d91; text-align: center; margin: 18px 0 8px; font-family: "PingFang SC", sans-serif; }
.cover-sub { font-size: 15pt; color: #24292f; text-align: center; margin-bottom: 42px; font-family: "PingFang SC", sans-serif; }
.cover-info { width: 78% !important; margin: 0 auto; font-size: 11pt; }
.cover-info td { border: none; padding: 7px 10px; }
.cover-info td:first-child { width: 28%; color: #57606a; text-align: right; padding-right: 16px; }
.toc { page-break-after: always; }
.toc h2 { font-size: 19pt; border-bottom: 2px solid #0b3d91; padding-bottom: 6px; page-break-before: auto; }
.toc ul { font-size: 11pt; line-height: 2.0; list-style: none; margin-left: 0; }
"""

TEMPLATE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>{title}</title>
<style>{css}</style></head>
<body>
{body}
</body></html>
"""


def build(name, title):
    md_path = os.path.join(DOCS, name + ".md")
    html_path = os.path.join(DOCS, name + ".html")
    pdf_path = os.path.join(DOCS, name + ".pdf")
    text = open(md_path, encoding="utf-8").read()
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "md_in_html", "sane_lists"],
    )
    html = TEMPLATE.format(title=title, css=CSS, body=body)
    open(html_path, "w", encoding="utf-8").write(html)
    subprocess.run(
        [
            CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
            "--print-to-pdf=" + pdf_path, "file://" + html_path,
        ],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print("built", pdf_path, os.path.getsize(pdf_path), "bytes")


if __name__ == "__main__":
    build("report_2A", "实验2A 基于栈溢出的ROP利用")
    build("report_2B", "实验2B 堆内存溢出的利用")
