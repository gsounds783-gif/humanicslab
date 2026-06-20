#!/usr/bin/env python3
"""
Fix dropdown menus in static HTML clones by adding a padding bridge.
Requires: beautifulsoup4 (pip install beautifulsoup4)
Usage: python fix_dropdown_final.py [output_dir]
"""

import sys
from pathlib import Path

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: beautifulsoup4 is required. Install with: pip install beautifulsoup4")
    sys.exit(1)

def add_dropdown_fix(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    changed = False

    # 1. Find all dropdown menus (absolute divs inside relative.group)
    dropdowns = soup.select('.relative.group > .absolute')
    for dropdown in dropdowns:
        # Add padding-top and negative margin-top to bridge the gap
        style = dropdown.get('style', '')
        if 'padding-top' not in style:
            new_style = style.rstrip(';') + '; padding-top: 20px; margin-top: -20px; pointer-events: auto;'
            dropdown['style'] = new_style
            changed = True

    # 2. Inject CSS rule to keep dropdown visible on hover
    css_rule = """
    /* Ensure dropdown stays visible on hover of parent or itself */
    .relative.group:hover > .absolute,
    .relative.group > .absolute:hover {
        opacity: 1 !important;
        visibility: visible !important;
        pointer-events: auto !important;
        transition: none !important;
    }
    """
    if not soup.find('style', id='dropdown-padding-fix'):
        style_tag = soup.new_tag('style', id='dropdown-padding-fix')
        style_tag.string = css_rule
        head = soup.head
        if head:
            head.append(style_tag)
        else:
            # Create head if missing
            if not soup.html:
                html = soup.new_tag('html')
                soup.append(html)
            if not soup.html.head:
                head = soup.new_tag('head')
                soup.html.insert(0, head)
            soup.html.head.append(style_tag)
        changed = True

    return str(soup), changed

def process_html_file(file_path):
    content = file_path.read_text(encoding='utf-8')
    new_content, changed = add_dropdown_fix(content)
    if changed:
        file_path.write_text(new_content, encoding='utf-8')
        print(f"✅ Fixed dropdown in: {file_path.name}")
        return True
    return False

def main():
    if len(sys.argv) > 1:
        output_dir = Path(sys.argv[1]).resolve()
    else:
        output_dir = Path.cwd().resolve()
    if not output_dir.is_dir():
        print(f"Error: {output_dir} is not a valid directory.")
        sys.exit(1)

    print(f"Working in: {output_dir}")
    # Use rglob to find all HTML files, but skip assets folder
    html_files = [f for f in output_dir.rglob('*.html') if 'assets' not in f.parts]
    print(f"Found {len(html_files)} HTML file(s) to process.")

    if not html_files:
        print("No HTML files found. Check your output folder path.")
        return

    count = 0
    for html_file in html_files:
        if process_html_file(html_file):
            count += 1

    print(f"\n✅ Done. Updated {count} HTML file(s).")

if __name__ == '__main__':
    main()