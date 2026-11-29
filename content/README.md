# How to change the website

**Words** live in two files, one line per text:

- `content/bn.txt` : Bangla site
- `content/en.txt` : English site

Open the file on GitHub, press the pencil icon, change the text after the `=`, and commit.
About a minute later the site rebuilds itself (GitHub Actions tab shows progress) and the pages update.

Rules (so nothing breaks):

1. Change only the text after `key = `. Do not rename the key on the left.
2. Keep words in `{curly brackets}` exactly as they are (for example `{launch_months}`). The site fills them with numbers from `settings.json`.
3. FAQ: to add a question, add the next numbered pair, for example `faq.app.7.q = ...` and `faq.app.7.a = ...`. Numbers must run 1, 2, 3 with no gaps.
4. Tab paragraphs: `tabs.1.p1`, `tabs.1.p2`, ... (up to p8).
5. `[[like this]]` shows a yellow note on the page. Remove the brackets text before launch.
6. If a line looks wrong after a rebuild, open the Actions tab: a red mark shows which key is the problem.

**Numbers, prices, links, WhatsApp** are in `content/settings.json` (packages, free allowance, app link).

**Do not edit** `index.html`, `en.html`, `privacy*.html` or `terms*.html` by hand. They are regenerated and your change would be lost.

The design and the drawn app screens are in `_build/` (`site.css`, `site.js`, `frags.json`). Rebuild by hand with `python3 _build/build.py`.

## When you buy the domain
Set `siteUrl` in `settings.json` (for example `"https://yourdomain.com.bd"`, no trailing slash). The next build then adds canonical and language links, the WhatsApp/Facebook share image (`og.png`), `sitemap.xml` and the sitemap line in `robots.txt` by itself. Until then these stay off, because they need the real address.
