#!/usr/bin/env python3
"""
make_ebook.py
Generates both high-quality EPUB and professional, print-ready PDF files
from a single Markdown source file.
"""

import os
import re
import sys
import argparse
import zipfile
import markdown
from fpdf import FPDF

def clean_pdf_text(text):
    """
    Cleans Unicode characters to standard latin-1 equivalents
    to prevent FPDF core font rendering exceptions.
    """
    replacements = {
        "—": "-",
        "–": "-",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
        "•": "*",
        "©": "(c)",
        "™": "(tm)",
        "®": "(r)",
        "…": "...",
    }
    for orig, repl in replacements.items():
        text = text.replace(orig, repl)
    # Remove any other non-latin1 characters to prevent crashes
    return text.encode('latin-1', 'replace').decode('latin-1')

# Custom styled FPDF class for professional PDF generation
class ProfessionalPDF(FPDF):
    def __init__(self, title="Field Manual", subtitle="", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.doc_title = clean_pdf_text(title)
        self.doc_subtitle = clean_pdf_text(subtitle)
        # Ensure margins are set consistently
        self.set_margins(15, 20, 15)

    def header(self):
        # Header is suppressed on the cover page (page 1)
        if self.page_no() > 1:
            self.set_font('helvetica', 'I', 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8, 'Ozark Prepper Field Manual Series', border=0, align='L')
            self.cell(0, 8, self.doc_title.upper(), border=0, align='R')
            self.ln(10)
            # Thin gray separator rule
            self.set_draw_color(200, 200, 200)
            self.line(15, 25, 195, 25)

    def footer(self):
        # Footer is suppressed on the cover page (page 1)
        if self.page_no() > 1:
            self.set_y(-15)
            # Thin gray separator rule
            self.set_draw_color(200, 200, 200)
            self.line(15, self.get_y() - 2, 195, self.get_y() - 2)
            
            self.set_font('helvetica', 'I', 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8, '(c) Ozark Prepper - Practical Self-Reliance', border=0, align='L')
            self.cell(0, 8, f'Page {self.page_no()}', border=0, align='R')

def generate_pdf(title, subtitle, chapters, output_pdf_path):
    title = clean_pdf_text(title)
    subtitle = clean_pdf_text(subtitle)
    
    pdf = ProfessionalPDF(title=title, subtitle=subtitle)
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # ------------------ COVER PAGE ------------------
    pdf.add_page()
    
    # Border accent
    pdf.set_draw_color(39, 174, 96) # Forest Green
    pdf.set_line_width(1.5)
    pdf.rect(10, 10, 190, 277)
    
    pdf.set_line_width(0.5)
    pdf.set_draw_color(180, 180, 180)
    pdf.rect(13, 13, 184, 271)

    pdf.ln(40)
    # Series Name
    pdf.set_font('helvetica', 'B', 12)
    pdf.set_text_color(39, 174, 96) # Forest Green
    pdf.cell(0, 10, "OZARK PREPPER FIELD MANUAL SERIES", align='C')
    pdf.ln(15)
    
    # Title
    pdf.set_font('helvetica', 'B', 24)
    pdf.set_text_color(33, 33, 33)
    pdf.multi_cell(0, 12, title.upper(), align='C')
    pdf.ln(10)
    
    # Subtitle
    if subtitle:
        pdf.set_font('helvetica', 'I', 14)
        pdf.set_text_color(80, 80, 80)
        pdf.multi_cell(0, 8, subtitle, align='C')
    
    # Graphic/Separator element
    pdf.ln(30)
    pdf.set_draw_color(39, 174, 96)
    pdf.set_line_width(1)
    # Draw a rustic divider
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(10)
    
    # Publisher / Brand Footer
    pdf.set_y(240)
    pdf.set_font('helvetica', 'B', 10)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(0, 8, "PRACTICAL SECURE SOLUTIONS FOR MODERN PREP", align='C')
    pdf.ln(8)
    pdf.set_font('helvetica', '', 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "Ozark Prepper Publications - Homestead Edition", align='C')
    pdf.ln(6)
    pdf.cell(0, 6, "FOSS / Privacy-First Systems", align='C')

    # ------------------ TABLE OF CONTENTS / PREFACE ------------------
    pdf.add_page()
    pdf.ln(10)
    pdf.set_font('helvetica', 'B', 18)
    pdf.set_text_color(39, 174, 96)
    pdf.cell(0, 10, "TABLE OF CONTENTS")
    pdf.ln(15)
    
    pdf.set_font('helvetica', '', 11)
    pdf.set_text_color(50, 50, 50)
    for idx, (ch_title, _) in enumerate(chapters, 1):
        ch_title = clean_pdf_text(ch_title)
        pdf.cell(10, 8, f"{idx}.", align='R')
        pdf.cell(150, 8, ch_title, align='L')
        pdf.cell(20, 8, f"CH {idx}", align='R')
        pdf.ln(10)
        
    # ------------------ CHAPTERS ------------------
    for idx, (ch_title, ch_content) in enumerate(chapters, 1):
        ch_title = clean_pdf_text(ch_title)
        ch_content = clean_pdf_text(ch_content)
        
        pdf.add_page()
        pdf.ln(10)
        # Chapter Marker
        pdf.set_font('helvetica', 'B', 10)
        pdf.set_text_color(39, 174, 96)
        pdf.cell(0, 6, f"CHAPTER {idx}")
        pdf.ln(6)
        
        # Chapter Title
        pdf.set_font('helvetica', 'B', 18)
        pdf.set_text_color(33, 33, 33)
        pdf.cell(0, 10, ch_title.upper())
        pdf.ln(12)
        
        # Generate styled HTML layout for content body
        html_body = markdown.markdown(ch_content)
        # Strip internal hashtag anchor links to prevent FPDFException on missing named destinations
        html_body = re.sub(r'<a href="#[^"]*">(.*?)</a>', r'<b>\1</b>', html_body)
        # Simplify HTML tags to match fpdf2's write_html constraints
        html_body = re.sub(r'<strong>(.*?)</strong>', r'<b>\1</b>', html_body)
        html_body = re.sub(r'<em>(.*?)</em>', r'<i>\1</i>', html_body)
        html_body = re.sub(r'<h3>(.*?)</h3>', r'<br><b>\1</b><br>', html_body)
        html_body = re.sub(r'<h4>(.*?)</h4>', r'<br><b>\1</b><br>', html_body)
        html_body = re.sub(r'<li>(.*?)</li>', r' * \1<br>', html_body)
        html_body = re.sub(r'<ul>', r'', html_body)
        html_body = re.sub(r'</ul>', r'', html_body)
        
        pdf.set_font('helvetica', '', 10)
        pdf.set_text_color(50, 50, 50)
        # Render the HTML body
        pdf.write_html(html_body)
        
    # Output the PDF
    pdf.output(output_pdf_path)
    print(f"PDF generated successfully at: {output_pdf_path}")

def generate_epub(title, subtitle, chapters, output_epub_path):
    # Prepare individual XHTML documents for EPUB layout
    epub_files = {}
    
    # 1. mimetype (MUST be first, and stored with NO compression)
    epub_files['mimetype'] = (b'application/epub+zip', False)
    
    # 2. container.xml
    container_xml = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>"""
    epub_files['META-INF/container.xml'] = (container_xml.encode('utf-8'), True)
    
    # 3. CSS stylesheet
    stylesheet_css = """body {
    font-family: "Georgia", serif;
    margin: 5%;
    line-height: 1.6;
    color: #222222;
}
h1 {
    font-family: "Helvetica", sans-serif;
    color: #1a5c2f;
    text-align: center;
    margin-top: 10%;
    margin-bottom: 5%;
}
h2 {
    font-family: "Helvetica", sans-serif;
    color: #27ae60;
    border-bottom: 1px solid #eeeeee;
    padding-bottom: 5px;
    margin-top: 8%;
}
p {
    margin-bottom: 1.2em;
    text-indent: 1.5em;
}
p.no-indent, li p {
    text-indent: 0;
}
ul, ol {
    margin-bottom: 1.2em;
    padding-left: 1.5em;
}
li {
    margin-bottom: 0.5em;
}
.cover {
    text-align: center;
    margin-top: 15%;
    border: 3px double #27ae60;
    padding: 20px;
}
.cover-title {
    font-size: 2em;
    font-weight: bold;
    color: #1a5c2f;
    margin-bottom: 10px;
}
.cover-subtitle {
    font-size: 1.2em;
    font-style: italic;
    color: #555555;
    margin-bottom: 40px;
}
.cover-footer {
    font-size: 0.9em;
    color: #888888;
    margin-top: 50px;
}
"""
    epub_files['OEBPS/stylesheet.css'] = (stylesheet_css.encode('utf-8'), True)

    # 4. Cover page XHTML
    cover_xhtml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
  <title>Cover</title>
  <link rel="stylesheet" href="stylesheet.css" type="text/css"/>
</head>
<body>
  <div class="cover">
    <div class="cover-title">{title.upper()}</div>
    <div class="cover-subtitle">{subtitle}</div>
    <div style="font-weight: bold; color: #27ae60; margin-top: 20px;">OZARK PREPPER FIELD MANUAL SERIES</div>
    <div class="cover-footer">
      <p class="no-indent">Ozark Prepper Publications</p>
      <p class="no-indent">Homestead Edition</p>
    </div>
  </div>
</body>
</html>"""
    epub_files['OEBPS/cover.xhtml'] = (cover_xhtml.encode('utf-8'), True)

    # 5. Nav page / TOC XHTML (EPUB 3 compliant navigation)
    nav_xhtml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
  <title>Navigation</title>
  <link rel="stylesheet" href="stylesheet.css" type="text/css"/>
</head>
<body>
  <nav epub:type="toc" id="toc">
    <h2>TABLE OF CONTENTS</h2>
    <ol>
      <li><a href="cover.xhtml">Cover</a></li>
"""
    for ch_idx, (ch_title, _) in enumerate(chapters, 1):
        nav_xhtml += f'      <li><a href="chapter_{ch_idx}.xhtml">{ch_title}</a></li>\n'
    nav_xhtml += """    </ol>
  </nav>
</body>
</html>"""
    epub_files['OEBPS/nav.xhtml'] = (nav_xhtml.encode('utf-8'), True)

    # 6. NCX TOC (EPUB 2 backward compatibility)
    ncx_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="urn:uuid:ozark-prepper-{title.lower().replace(' ', '-')}" />
    <meta name="dtb:depth" content="1" />
    <meta name="dtb:totalPageCount" content="0" />
    <meta name="dtb:maxPageNumber" content="0" />
  </head>
  <docTitle>
    <text>{title}</text>
  </docTitle>
  <navMap>
    <navPoint id="navpoint-cover" playOrder="1">
      <navLabel><text>Cover</text></navLabel>
      <content src="cover.xhtml" />
    </navPoint>
"""
    for ch_idx, (ch_title, _) in enumerate(chapters, 1):
        ncx_xml += f"""    <navPoint id="navpoint-{ch_idx}" playOrder="{ch_idx + 1}">
      <navLabel><text>{ch_title}</text></navLabel>
      <content src="chapter_{ch_idx}.xhtml" />
    </navPoint>
"""
    ncx_xml += """  </navMap>
</ncx>"""
    epub_files['OEBPS/toc.ncx'] = (ncx_xml.encode('utf-8'), True)

    # 7. Chapter files
    for ch_idx, (ch_title, ch_content) in enumerate(chapters, 1):
        ch_html = markdown.markdown(ch_content)
        # Ensure we use self-closing tags to satisfy XHTML parsing rules
        ch_html = ch_html.replace("<br>", "<br/>")
        ch_html = ch_html.replace("<hr>", "<hr/>")
        # Ensure paragraphs inside lists don't mess up formatting
        ch_html = re.sub(r'<li>\s*<p>', r'<li>', ch_html)
        ch_html = re.sub(r'</p>\s*</li>', r'</li>', ch_html)
        
        chapter_xhtml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
  <title>{ch_title}</title>
  <link rel="stylesheet" href="stylesheet.css" type="text/css"/>
</head>
<body>
  <h2>{ch_title.upper()}</h2>
  {ch_html}
</body>
</html>"""
        epub_files[f'OEBPS/chapter_{ch_idx}.xhtml'] = (chapter_xhtml.encode('utf-8'), True)

    # 8. OEBPS/content.opf (Manifest and Spine)
    content_opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>{title}</dc:title>
    <dc:creator id="creator">Neil Wilcox (Ozark Prepper)</dc:creator>
    <dc:language>en</dc:language>
    <dc:publisher>Ozark Prepper Publications</dc:publisher>
    <dc:identifier id="bookid">urn:uuid:ozark-prepper-{title.lower().replace(' ', '-')}</dc:identifier>
    <meta property="dcterms:modified">2026-07-18T12:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="stylesheet" href="stylesheet.css" media-type="text/css" />
    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml" />
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav" />
    <item id="cover" href="cover.xhtml" media-type="application/xhtml+xml" />
"""
    for ch_idx in range(1, len(chapters) + 1):
        content_opf += f'    <item id="chapter_{ch_idx}" href="chapter_{ch_idx}.xhtml" media-type="application/xhtml+xml" />\n'
    
    content_opf += """  </manifest>
  <spine toc="ncx">
    <itemref idref="cover" />
    <itemref idref="nav" />
"""
    for ch_idx in range(1, len(chapters) + 1):
        content_opf += f'    <itemref idref="chapter_{ch_idx}" />\n'
        
    content_opf += """  </spine>
</package>"""
    epub_files['OEBPS/content.opf'] = (content_opf.encode('utf-8'), True)

    # Create the zip file with exact EPUB properties
    with zipfile.ZipFile(output_epub_path, 'w') as zip_file:
        # Write mimetype first, completely uncompressed (important for compliance)
        mimetype_data, _ = epub_files['mimetype']
        zip_file.writestr('mimetype', mimetype_data)
        
        # Write all other files with inflation compression
        for filepath, (data, compress) in epub_files.items():
            if filepath == 'mimetype':
                continue
            compress_type = zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED
            zip_file.writestr(filepath, data, compress_type)
            
    print(f"EPUB ebook generated successfully at: {output_epub_path}")

def parse_markdown_to_chapters(md_path):
    """
    Parses a single Markdown file into a list of (chapter_title, chapter_content) tuples.
    Assumes standard chapter delimiters (Headers # or ##).
    """
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    chapters = []
    title = "Ozark Prepper Field Manual"
    subtitle = "Practical Guides to Off-Grid Self-Reliance"
    
    title_match = re.search(r'^#\s+(.*)', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
        content = content.replace(title_match.group(0), "")

    # Look for chapters inside the file
    raw_sections = re.split(r'^##\s+', content, flags=re.MULTILINE)
    
    if raw_sections[0].strip():
        preface_text = raw_sections[0].strip()
        # Clean preface text from frontmatter tags or metadata lines
        preface_text = re.sub(r'^\*Parent Link:.*$', '', preface_text, flags=re.MULTILINE)
        preface_text = re.sub(r'^\*\*Status:\*\*.*$', '', preface_text, flags=re.MULTILINE)
        preface_text = re.sub(r'^\*\*Target Platform:\*\*.*$', '', preface_text, flags=re.MULTILINE)
        preface_text = preface_text.strip()
        if preface_text:
            chapters.append(("Introduction & Overview", preface_text))
        
    for section in raw_sections[1:]:
        if not section.strip():
            continue
        lines = section.split('\n')
        ch_title = lines[0].strip()
        ch_content = '\n'.join(lines[1:]).strip()
        chapters.append((ch_title, ch_content))
        
    return title, subtitle, chapters

def main():
    parser = argparse.ArgumentParser(description="Generate high-quality EPUB & PDF files from a single Markdown manual.")
    parser.add_argument("-i", "--input", required=True, help="Path to input Markdown file")
    parser.add_argument("-o", "--output-dir", required=True, help="Directory to save generated EPUB and PDF")
    parser.add_argument("-b", "--base-name", required=True, help="Base file name (without extension) for output files")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found.")
        sys.exit(1)
        
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 1. Parse Markdown file to clean structured content
    title, subtitle, chapters = parse_markdown_to_chapters(args.input)
    
    # Clean up title
    title = title.replace("Ozark Prepper Field Manual:", "").replace("Ozark Prepper Launch Pack:", "").strip()
    
    # File Paths
    epub_path = os.path.join(args.output_dir, f"{args.base_name}.epub")
    pdf_path = os.path.join(args.output_dir, f"{args.base_name}.pdf")
    
    # 2. Generate EPUB ebook
    generate_epub(title, subtitle, chapters, epub_path)
    
    # 3. Generate PDF print book
    generate_pdf(title, subtitle, chapters, pdf_path)
    
    print("\n🎉 Compiling Complete!")

if __name__ == "__main__":
    main()
