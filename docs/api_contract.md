# API contract

| Method | Path | Inputs | What comes back | Errors |
|--------|------|--------|-----------------|--------|
| GET | `/` | none | 200, `index.html`: welcome text and search box | none |
| GET | `/search` | `q` in the query string, optional | 200, `search.html` with a grid of posters | Blank `q`: 200, the form alone with "Type a title". No matches: 200, "No results". TMDb fails: 200 with the message on the page. |
| GET | `/movie/{tmdb_id}` | `tmdb_id` in the path, a whole number | 200, `movie.html`: title, year, poster, runtime, genres, overview, plus rating and status if saved | Unknown id: 404, the Not found page. TMDb fails: 200, the search page with the message. Not a number: 422. |
| GET | `/my-movies` | `status` (`watchlist` or `watched`) and `sort` (`title`, `year`, `rating` or `saved`) in the query string, both optional | 200, `my_movies.html`: the saved list with ratings | Unknown `status`: shows all movies. Unknown `sort`: sorts by title. |
| POST | `/movies/{tmdb_id}/save` | `tmdb_id` in the path | 303 redirect to `/my-movies`. Saves the movie and its genres. | Saving twice: no duplicate. Unknown id or TMDb fails: 500 page. |
| POST | `/movies/{tmdb_id}/rate` | `tmdb_id` in the path; form fields `stars` and `review` (optional). The movie must be saved first. | 303 redirect to `/my-movies` | `stars` not a whole number from 1 to 5: 400, the movie page with the message. Movie not saved: 500 page. |
| POST | `/movies/{tmdb_id}/status` | `tmdb_id` in the path; form field `status`, either `watchlist` or `watched` | 303 redirect to `/my-movies` | Any other status: 500 page. |
| POST | `/movies/{tmdb_id}/delete` | `tmdb_id` in the path | 303 redirect to `/my-movies`. Deletes the movie, its rating and its genre links. | Movie not saved: nothing changes, still 303. |
| GET | `/stats` | none | 200, `stats.html`: saved, watched and rated counts, average stars, top rated, by year, by genre | Nothing saved: 200, zeros and "Save some movies first". |
| GET | `/recommend` | none | 200, `recommend.html` with the cached recommendations. Never calls OpenAI. | Nothing cached: 200, "No recommendations yet". |
| POST | `/recommend/refresh` | none. At least one movie must be rated. | 303 redirect to `/recommend` with five new recommendations | No ratings: 200, "Rate a few movies first". No OpenAI key, OpenAI fails, or the reply is not valid JSON: 200, the message on the page and the old recommendations kept. |
| GET | `/api/movies` | none | 200, JSON: a list of objects with `tmdb_id`, `title`, `year`, `overview`, `poster_url`, `status`, `saved_at`, `stars`, `review` | `stars` and `review` are null for an unrated movie. Nothing saved: `[]`. |