# Movie Tracker

Movie Tracker is a small web app for keeping track of the films you want to watch and the ones you have seen. You can search any film on [TMDb](https://www.themoviedb.org/), save it to your list, mark it as watched, rate it out of five with a short review, see statistics about your ratings, and ask OpenAI for five new films based on what you liked. It is built with Python (FastAPI), Jinja2 templates, an SQLite database and plain CSS, and it runs in your web browser on your own computer.

## Install

You need Python 3.11 or newer and git. Open a terminal and download the project:

```
git clone <your GitHub link here>
cd movie-tracker-starter
```

Make a virtual environment: a private copy of Python just for this project, kept in a folder called `.venv`, so the packages it needs do not clash with anything else on your computer.

```
# macOS or Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

Your terminal prompt now starts with `(.venv)`. Install the packages the app needs:

```
pip install -r requirements.txt
```

## API keys

The app needs a free TMDb key to search for films. An OpenAI key is optional.

1. Make your own settings file by copying the example:

   ```
   # macOS or Linux
   cp .env.example .env

   # Windows
   copy .env.example .env
   ```

2. Get a free TMDb API key from https://www.themoviedb.org/settings/api and paste it after `TMDB_API_KEY=` in `.env`.
3. Optional: paste an OpenAI key after `OPENAI_API_KEY=`. Without it, everything works except the Refresh button on the Recommend page, which shows a message instead of new suggestions.
4. Check the TMDb key works:

   ```
   python tmdb_check.py
   ```

   You should see five movie titles. If you see an error, read it: it tells you whether the key is missing or wrong.

`.env` is listed in `.gitignore`, so your keys never end up on GitHub.

## Run

```
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 in your browser. The database file `tracker.db` is created automatically the first time the server starts. To stop the server, press Ctrl + C in the terminal.

Each time you open a new terminal, turn the virtual environment on again (`source .venv/bin/activate`, or `.venv\Scripts\activate` on Windows) before running the app.

## Project structure

| File or folder | What it is |
|----------------|------------|
| `main.py` | The web app: every page and form the browser can reach |
| `db.py` | Every database query: saving, rating, filtering, stats and recommendations |
| `tmdb.py` | Talks to TMDb to search for films and fetch their details |
| `recommend.py` | Talks to OpenAI to get five film recommendations from your ratings |
| `schema.sql` | Creates the five database tables: movies, ratings, genres, movie_genres, recommendations |
| `tmdb_check.py` | A quick script that checks your TMDb key works |
| `backfill_genres.py` | Adds genres to films that were saved before genres were stored |
| `make_icons.py` | Makes the two app icons (run once; needs `pip install pillow`) |
| `templates/` | The HTML pages. `base.html` holds the menu and footer shared by every page |
| `static/style.css` | All colours, layout and spacing |
| `static/manifest.json` | Lets Chrome install the app like a normal program |
| `static/icons/` | The app icons used when it is installed |
| `tests/` | Automatic tests, run with `pytest` |
| `docs/` | Project documents: data dictionary, diagrams, storyboard, API contract, test plan, build log and screenshots |
| `app.log` | Created when the app runs; records any server errors |

## Routes

| Method | Path | What it does |
|--------|------|--------------|
| GET | `/` | Home page with the search box |
| GET | `/search?q=` | Searches TMDb and shows a grid of posters |
| GET | `/movie/{tmdb_id}` | Shows one film: poster, year, runtime, genres and overview, plus your rating if saved |
| POST | `/movie/{tmdb_id}/save` | Save button on a film's page: saves it and returns to that page |
| POST | `/movie/{tmdb_id}/rate` | Rating form on a film's page: saves a 1 to 5 rating and review |
| POST | `/movie/{tmdb_id}/delete` | Delete button on a film's page: removes it after the confirm box is ticked |
| GET | `/my-movies` | Your saved films, with optional filter (`status=watchlist` or `watched`) and sort (`sort=title`, `year`, `rating` or `saved`) |
| POST | `/movies/{tmdb_id}/save` | Saves a film and its genres, then goes to My Movies |
| POST | `/movies/{tmdb_id}/rate` | Saves a 1 to 5 rating and review, then goes to My Movies |
| POST | `/movies/{tmdb_id}/status` | Switches a film between watchlist and watched |
| POST | `/movies/{tmdb_id}/delete` | Removes a film and its rating from My Movies |
| GET | `/stats` | Totals, average rating, top rated films, films by year and films by genre |
| GET | `/recommend` | Shows the last saved recommendations (does not call OpenAI) |
| POST | `/recommend/refresh` | Asks OpenAI for five new recommendations from your ratings and saves them |
| GET | `/api/movies` | Your saved films as JSON, for other programs |
| GET | `/saved-report` | A simple report of every saved film and its rating |

Any other address shows a "Page not found" page.

## Screenshots

![Home page](docs/screenshots/home.png)
![Search results](docs/screenshots/search.png)
![A film's page](docs/screenshots/movie.png)
![My Movies with ratings](docs/screenshots/my_movies.png)
![Stats page](docs/screenshots/stats.png)
![Recommendations](docs/screenshots/recommend.png)

## How the tests work

With the virtual environment on, run:

```
pytest
```

The last line should say **29 passed**.

The tests never use the internet and never touch your real `tracker.db`:

- `tests/conftest.py` gives each test its own empty temporary database.
- `fake_tmdb` replaces TMDb with fixed, made-up replies, so `tmdb.py` is tested without a key or internet.
- `fake_openai` replaces the OpenAI call with a fixed reply, so the recommendation tests cost nothing.

## Accessibility

Lighthouse accessibility scores

| Page | Score |
|------|-------|
| My Movies | 100 |
| A film's page | 100 |
| Stats | 100 |
| Search results | 100 |

## AI-use declaration
This app has used Claude for a variety of its tasks, mainly used for debugging and adding smaller minor details, such as single letter name changes to ensure the code's maintainability. 

| Tool | What I asked it | Files affected |
|------|-----------------|----------------|
| Claude | Explain error messages and tracebacks, and find the bugs causing them | `main.py`, `db.py`, `templates/*.html`, `tests/test_db.py` |
| Claude | Minor routes and database functions change | `main.py`, `db.py` |
| Claude | Minor page templates change | `templates/movie.html`, `templates/my_movies.html`, `templates/404.html`, `templates/stats.html` |
| Claude  | Find why CSS changes were not showing, and fix the star-rating and contrast rules | `static/style.css` |
| Claude  | Find the missing test file and explain why tests were failing | `tests/test_recommend.py` , `tests/test_db.py` |


