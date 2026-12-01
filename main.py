"""
main.py: the FastAPI app. Routes only.

Each route does three things: read the request, call one or two helper
functions (db.py, tmdb.py, recommend.py), and return a page. Anything
more complicated belongs in a helper, not here.

Run with:  uvicorn main:app --reload
"""

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

import logging
import db
import tmdb
import recommend
from tmdb import TmdbError

# Load .env before anything reads TMDB_API_KEY or OPENAI_API_KEY.
load_dotenv()

logging.basicConfig(filename="app.log", level=logging.WARNING,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("tracker")

BASE_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@asynccontextmanager
async def lifespan(app):
    """Create the database tables once, when the server starts."""
    db.init_db()
    yield


app = FastAPI(title="Movie Tracker", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


def render(request, name, status_code=200, **context):
    """Shortcut so every route does not repeat the TemplateResponse call."""
    return templates.TemplateResponse(request, name, context, status_code=status_code)

def load_movie(tmdb_id):
    """Get a movie from our database if saved, otherwise from TMDb."""
    return db.get_saved_movie(tmdb_id) or tmdb.get_movie(tmdb_id)


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    """Show a styled HTML page for unknown addresses instead of raw JSON."""
    if exc.status_code == 404:
        return render(request, "404.html", status_code=404,
                      message="There is no page at that address.")
    return render(request, "404.html", status_code=exc.status_code,
                  message="Something went wrong with that request.")


@app.get("/")
def index(request: Request):
    """Home page: welcome text and the search form."""
    return render(request, "index.html")


@app.get("/search")
def search(request: Request, q: str = ""):
    """Search TMDb. A TMDb problem is shown on the page, not as a crash."""
    query = q.strip()
    if not query:
        return render(request, "search.html", query="", results=[], error=None)
    try:
        results = tmdb.search_movies(query)
    except tmdb.TmdbError as exc:
        return render(request, "search.html",
                      query=query, results=[], error=str(exc))
    return render(request, "search.html", query=query, results=results, error=None)


def detail_page(request, tmdb_id, status_code=200, error=None):
    """Render the movie page: TMDb details plus our saved rating, if any."""
    try:
        movie = tmdb.get_movie(tmdb_id)
    except tmdb.TmdbError as exc:
        if exc.status == 404:
            return render(request, "404.html", status_code=404,
                          message="TMDb has no movie with that id.")
        return render(request, "movie.html", status_code=503,
                      movie=None, saved=None, error=str(exc))
    return render(request, "movie.html", status_code=status_code,
                  movie=movie, saved=db.get_saved(tmdb_id), error=error)


@app.get("/movie/{tmdb_id}")
def movie_detail(request: Request, tmdb_id: int):
    """Detail page for one movie. A wrong id gives the 404 page."""
    try:
        movie = tmdb.get_movie(tmdb_id)
    except TmdbError as exc:
        if exc.status == 404:
            return render(request, "404.html", status_code=404)
        return render(request, "search.html", query="", results=[], error=str(exc))
    saved = db.get_saved_movie(tmdb_id)
    return render(request, "movie.html", movie=movie, saved=saved, message=None)

@app.post("/movie/{tmdb_id}/save")
def save(request: Request, tmdb_id: int):
    """Save a movie. Details come from TMDb, not from the form, so a user
    cannot submit a fake title."""
    try:
        movie = tmdb.get_movie(tmdb_id)
    except tmdb.TmdbError:
        return detail_page(request, tmdb_id)
    db.save_movie(movie)
    # 303 tells the browser to GET the page, so a refresh won't resubmit.
    return RedirectResponse(f"/movie/{tmdb_id}", status_code=303)


@app.post("/movie/{tmdb_id}/rate")
def rate(request: Request, tmdb_id: int,
         stars: str = Form(""), review: str = Form("")):
    """Rate a saved movie. The server checks the value, not just the form."""
    if db.get_saved_movie(tmdb_id) is None:
        return detail_page(request, tmdb_id, status_code=400,
                           error="Save the movie before rating it.")
    try:
        db.rate_movie(tmdb_id, int(stars), review)
    except ValueError:
        # int("abc") and rate_movie(..., 7) both raise ValueError.
        return detail_page(request, tmdb_id, status_code=400,
                           error="Rating must be a whole number from 1 to 5.")
    return RedirectResponse(f"/movie/{tmdb_id}", status_code=303)


@app.post("/movie/{tmdb_id}/delete")
def delete(request: Request, tmdb_id: int, confirm: str = Form("")):
    """Delete a saved movie, but only if the confirm box was ticked."""
    if confirm != "yes":
        return detail_page(request, tmdb_id, status_code=400,
                           error="Tick the box to confirm deleting this movie.")
    db.delete_movie(tmdb_id)
    return RedirectResponse("/my-movies", status_code=303)


@app.get("/my-movies")
def my_movies(request: Request, status: str = "", sort: str = "title"):
    """The saved list, with optional status filter and sort order."""
    movies = db.get_saved_movies(status=status or None, sort=sort)
    return render(request, "my_movies.html", movies=movies, status=status, sort=sort)


@app.get("/saved-report")
def saved_report(request: Request):
    return render(
        request, "saved_report.html",
        movies=db.list_with_ratings(),
        summary=db.rating_summary(),
    )

@app.exception_handler(404)
def not_found(request: Request, exc):
    """Friendly page for unknown URLs."""
    return render(request, "404.html", status_code=404)

@app.get("/my-movies")
def my_movies(request: Request):
    """The saved list."""
    return render(request, "my_movies.html", movies=db.get_saved_movies())


@app.post("/movies/{tmdb_id}/save")
def save(tmdb_id: int):
    """Save a movie (and its genres) then go to My Movies."""
    movie = tmdb.get_movie(tmdb_id)
    db.save_movie(movie)
    db.save_genres(tmdb_id, movie["genres"])
    return RedirectResponse("/my-movies", status_code=303)

@app.post("/movies/{tmdb_id}/rate")
def rate(request: Request, tmdb_id: int, stars: str = Form(""), review: str = Form("")):
    """Rate a movie 1 to 5. Bad input re-shows the detail page with a message."""
    movie = load_movie(tmdb_id)
    try:
        db.set_rating(tmdb_id, stars, review)
    except ValueError as exc:
        return render(
            request,
            "movie.html",
            status_code=400,
            movie=movie,
            saved=db.get_saved_movie(tmdb_id),
            message=str(exc),
        )
    return RedirectResponse("/my-movies", status_code=303)


@app.post("/movies/{tmdb_id}/delete")
def delete(tmdb_id: int):
    """Remove a movie from the list."""
    db.delete_movie(tmdb_id)
    return RedirectResponse("/my-movies", status_code=303)

@app.get("/stats")
def stats(request: Request):
    """Summary numbers plus three breakdown tables."""
    return render(
        request,
        "stats.html",
        summary=db.stats_summary(),
        by_year=db.stats_by_year(), top=db.top_rated(),
        by_genre=db.stats_by_genre() 
    )

@app.post("/movies/{tmdb_id}/status")
def set_status(tmdb_id: int, status: str = Form("")):
    """Switch between watchlist and watched."""
    db.set_status(tmdb_id, status)
    return RedirectResponse("/my-movies", status_code=303)

@app.get("/recommend")
def recommend_page(request: Request):
    """Show the cached recommendations (empty until Refresh is pressed)."""
    return render(
        request, "recommend.html", recs=db.get_cached_recommendations(), error=None
    )


def add_poster(rec):
    """Look a recommended title up on TMDb so we can show its poster."""
    rec.setdefault("tmdb_id", None)
    rec.setdefault("poster_url", None)
    try:
        matches = tmdb.search_movies(rec["title"])
    except TmdbError:
        return rec  # No poster is fine; the recommendation still shows.
    if matches:
        rec["tmdb_id"] = matches[0]["tmdb_id"]
        rec["poster_url"] = matches[0]["poster_url"]
    return rec


@app.post("/recommend/refresh")
def recommend_refresh(request: Request):
    """Ask OpenAI for new recommendations and cache them."""
    rated = db.get_rated_movies()
    if not rated:
        return render(
            request,
            "recommend.html",
            recs=[],
            error="Rate a few movies first so we know what you like.",
        )
    try:
        recs = recommend.get_recommendations(rated)
    except recommend.RecommendError as exc:
        return render(
            request,
            "recommend.html",
            recs=db.get_cached_recommendations(),
            error=str(exc),
        )
    db.cache_recommendations([add_poster(rec) for rec in recs])
    return RedirectResponse("/recommend", status_code=303)

@app.get("/api/movies")
def api_movies():
    """JSON version of the saved list, for other programs (and for testing)."""
    return db.get_saved_movies()

@app.exception_handler(500)
def server_error(request: Request, exc):
    """Friendly page when something in our code breaks. The detail goes to app.log."""
    log.error("500 on %s: %r", request.url.path, exc)
    return render(request, "500.html", status_code=500)
