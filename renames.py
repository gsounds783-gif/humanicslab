#!/usr/bin/env python3
"""
Remove prefix "www_humanicslab_com_" from all .html and .json filenames,
and update all <a href="..."> links in HTML files to match the new names.
Leaves src attributes (images, scripts) untouched.

Usage: python rename_and_update_links.py [output_dir]
If no output_dir is given, uses the current directory.
"""

import sys
from pathlib import Path

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: beautifulsoup4 is required. Install with: pip install beautifulsoup4")
    sys.exit(1)

PREFIX = "www_humanicslab_com_"

def rename_files(output_dir):
    """Rename .html and .json files by stripping PREFIX."""
    renamed = []
    # Process .html and .json files in the root of output_dir (not inside assets)
    for ext in ['*.html', '*.json']:
        for file_path in output_dir.glob(ext):
            if file_path.name.startswith(PREFIX):
                new_name = file_path.name[len(PREFIX):]
                new_path = file_path.with_name(new_name)
                file_path.rename(new_path)
                renamed.append((file_path.name, new_name))
    return renamed

def update_links_in_html(output_dir):
    """Update <a href> links in all HTML files."""
    updated_files = []
    for html_file in output_dir.rglob('*.html'):
        # Skip files inside assets/ – they are not pages
        if 'assets' in html_file.parts:
            continue
        content = html_file.read_text(encoding='utf-8')
        soup = BeautifulSoup(content, 'html.parser')
        changed = False

        # Find all <a> tags with href
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            # If href contains the prefix, replace it (only in the link part)
            if PREFIX in href:
                new_href = href.replace(PREFIX, '')
                if new_href != href:
                    a_tag['href'] = new_href
                    changed = True

        if changed:
            html_file.write_text(str(soup), encoding='utf-8')
            updated_files.append(html_file.name)

    return updated_files

def main():
    if len(sys.argv) > 1:
        output_dir = Path(sys.argv[1]).resolve()
    else:
        output_dir = Path.cwd().resolve()

    if not output_dir.is_dir():
        print(f"Error: {output_dir} is not a valid directory.")
        sys.exit(1)

    print(f"Working in: {output_dir}")

    # 1. Rename files
    renamed = rename_files(output_dir)
    if renamed:
        print(f"Renamed {len(renamed)} files:")
        for old, new in renamed:
            print(f"  {old} → {new}")
    else:
        print("No files matched the prefix. Skipping rename.")

    # 2. Update links
    print("\nUpdating <a href> links in HTML files...")
    updated = update_links_in_html(output_dir)
    if updated:
        print(f"Updated links in {len(updated)} file(s):")
        for f in updated:
            print(f"  {f}")
    else:
        print("No links updated.")

    print("\n✅ Done.")

if __name__ == '__main__':
    main()