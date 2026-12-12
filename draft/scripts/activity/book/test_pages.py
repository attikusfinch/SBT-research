"""Attach the original browser checks to copies of generated HTML, without embedding data in Git."""
from pathlib import Path
book = Path(__file__).resolve().parent
for name, stem in [('atlas', 'Atlas'), ('map', 'Network')]:
    page = book.parent / 'results' / f'TON-SBT-{stem}.html'
    if not page.exists():
        continue
    html = page.read_text(encoding='utf8')
    js = (book / f'{name}_test.js').read_text(encoding='utf8')
    target = book / f'{name}_test.html'
    target.write_text(html.replace('</html>', '<script>\n' + js + '\n</script></html>'), encoding='utf8')
    print('Open locally and check the console:', target.name)
