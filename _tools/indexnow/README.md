# IndexNow ping

Tells IndexNow search engines (Bing, Naver, Yandex and others that share api.indexnow.org) which pages
changed, right after GitHub Pages publishes a push to `main`. Google does not use IndexNow; use
Search Console for Google.

- Key: `config.json`. The key file `/<key>.txt` sits at the site root and holds only the key.
- Workflow: `.github/workflows/indexnow.yml`. Runs on pushes that change `.html` files or `sitemap.xml`.
- What is sent: changed or deleted pages that are (or were) in `sitemap.xml`, plus sitemap entries
  that were added, removed or got a new `<lastmod>`. Never the whole site. Pages outside the sitemap
  are never sent. Batches are capped at 10,000 addresses, the IndexNow limit.
- Manual resend: Actions > IndexNow ping > Run workflow, and paste the addresses.
- Not covered: the daily news-box commits, because GitHub does not start other workflows from a
  workflow's own push. Those only change small link boxes on hub pages.
- To change the key: make a new key file, update `config.json`, delete the old key file.
- Check: Bing Webmaster Tools > IndexNow shows the addresses it received.

Test: `python3 -I _tools/indexnow/test_submit.py`. Dry run:
`python3 -I _tools/indexnow/submit.py . --before HEAD~1 --after HEAD --dry-run`
