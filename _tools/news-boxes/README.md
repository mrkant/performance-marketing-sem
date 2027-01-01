# News boxes on the hub pages

A GitHub Actions job (`.github/workflows/news-boxes.yml`) runs every day at 06:15 Japan time.
It reads the official feeds listed in `feeds.json` and rewrites the "Latest official updates"
box on each hub page:

| Box | Page |
| --- | --- |
| paid-search | `/paid-search-japan/` |
| seo | `/seo-japan/` |
| ai-search | `/ai-search/` |
| ai-shopping | `/ai-shopping-assistants/` |

Each box shows up to 6 posts from the last 180 days (365 if fewer than 3), at most 3 from one source:
the title, the date, the source name and a link to the official post. Nothing else from a feed is
published or stored. Links must be https on the host the feed belongs to. A page is committed only
when its list changes, and a box is never emptied if feeds fail. `cache.json` keeps recent posts so
a feed that is down for a day does not make its posts drop out.

## Add a source

1. Check that the company itself publishes a real RSS or Atom feed (not a third-party copy).
2. Add it under `feeds` with its name, URL and the hosts its post links use.
3. Add it to one or more `topics` with an optional `include`/`exclude` regular expression.
   Keywords are matched against the post title and the words in its link.
4. Open a pull request: the job checks every feed and runs the tests before anything goes live.

## Run by hand

    python3 -I _tools/news-boxes/update_news.py . --check   # show what each box would list
    python3 -I _tools/news-boxes/update_news.py .           # update the pages
    python3 -I _tools/news-boxes/test_update_news.py        # offline tests

Sources left out for now because they have no official feed: Anthropic news, xAI news.
