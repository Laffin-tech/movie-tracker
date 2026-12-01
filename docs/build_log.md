# Build log

| Date | What I did | Problems and fixes |
|------|------------|--------------------|
| 2026-10-17 | Starter app running | |
| 2026-10-17 | TMDb search helper | |
| 2026-10-23 | Clarify home page heading | |
| 2026-11-19 | Improve shared layout and rating presentation | My_movies template crashed: the quote in `{%extends"base.html" %}` was in the wrong place, the loop said `for movies in movies` so titles were blank, and `<p> class=` printed as text, Fixed all three somehow |
| 2026-11-19 | Tmdb database Fix | Search showed no results even with a valid key. Also `tmdb` was never imported and the code caught a `CatalogueUnavailable` error that did not exist, so I changed it to `tmdb.TmdbError`. The saved report crashed because the JOIN in `list_with_ratings` was missing spaces between string pieces, fixed the SQL and a `rating_summmary` typo |
| 2026-12-01 | Search Page | The test expected a wrong TMDb key to show the message with status 200, but my route returned 503. Removed the 503 so the error shows on a normal page. |
| 2026-12-01 | Movie detail page and 404 | Clicking a movie showed "Detail not found" because there was no `/movie/{tmdb_id}` route yet, added the route and `movie.html`, the route had `saved=None`, so saved movies never showed their rating, the 404 test needed the exact words "Page not found" |
| 2026-12-01 | Database and Save | Rating crashed with `module 'db' has no attribute 'get_saved'`, the function had been renamed `get_saved_movie`, movie page showed two Save buttons a second save block had been pasted in,  Removed the duplicate |
| 2026-12-01 | layout | My Movies crashed after change the stars to coins, one coin symbol had no quotes in the template, colours did not change after editing `style.css`, the browser was caching the old file, my new `--colour-button` variable was never used, and an old `display: none` line overrode the fix below it. |
| 2026-12-01 | Stats | |
| 2026-12-01 | watchlist | My Movies gave a TemplateSyntaxError ("unknown tag endfor"), which removed an `endif` and half of the watched form, rebuilt the section with the status and delete forms inside `row-actions`. |
| 2026-12-01 | genres | Movies saved before genres existed had none, wrote `backfill_genres.py` and save them |
| 2026-12-01 | recommendations | pytest showed 25 passed instead of 29: `tests/test_recommend.py` was missing Copied it from the class files |
| 2026-12-01 | JSON route, manifest and 500 page | The 500 handler crashed with `NameError: log`configured logging but never created a logger, added `log = logging.getLogger("tracker")` |
| 2026-12-01 | accessibility and pwa | Screen readers would read the coin symbols by name, hid them with `aria-hidden="true"` and added "4 out of 5 stars" in a `visually-hidden` span on My Movies |
| 2026-12-01 | tests | A test failed with `KeyError: 'tmdb_id'` because the test data said `tmdb.id`, fixed the typo in the test, `test_rate_rejects_7` failed because the route sent error as `message`, the template shows either, the server kept restarting because a second `.venv-1` folder inside project|