# Data dictionary

## movies

| Variable | Data type | Format | Bytes | Display | Description | Example | Validation |
|----------|-----------|--------|-------|---------|-------------|---------|------------|
| tmdb_id | Integer | NNNNNNN | 4 | 7 | Primary key; TMDb's id for the movie | 18733 | Whole number greater than 0; unique |
| title | String | X(100) | 100 | 100 | The movie's title from TMDb | Happy Flight | Required (NOT NULL); up to 100 characters |
| year | String | NNNN | 4 | 4 | Release year | 2008 | Optional; four digits, or empty if TMDb has no date |
| overview | String | X(1000) | 1000 | 1000 | Short plot summary from TMDb | A variety of aviation professionals… | Optional; up to 1000 characters |
| poster_url | String | X(100) | 100 | 100 | Full web address of the poster image | https://image.tmdb.org/t/p/w342/fWMn….jpg | Optional; empty when TMDb has no poster |
| status | String | XXXXXXXXX | 9 | 9 | Watchlist or watched | watchlist | Required; one of two fixed values: watchlist, watched (default watchlist) |
| saved_at | Date/time | YYYY-MM-DD HH:MM:SS | 4 | 19 | When the movie was saved | 2026-12-01 03:37:01 | Set automatically by the database (CURRENT_TIMESTAMP) |

## ratings

| Variable | Data type | Format | Bytes | Display | Description | Example | Validation |
|----------|-----------|--------|-------|---------|-------------|---------|------------|
| tmdb_id | Integer | NNNNNNN | 4 | 7 | Primary key; the movie this rating is for | 18733 | Must match a tmdb_id in movies; one rating per movie; deleted with the movie (ON DELETE CASCADE) |
| stars | Integer | N | 4 | 1 | The user's rating | 5 | Required; whole number 1 to 5 inclusive (CHECK) |
| review | String | X(500) | 500 | 500 | The user's short written review | Loved it, it explains the life a pilot… | Optional; up to 500 characters |
| rated_at | Date/time | YYYY-MM-DD HH:MM:SS | 4 | 19 | When the rating was saved | 2026-12-01 10:32:31 | Set automatically by the database (CURRENT_TIMESTAMP) |

## genres

| Variable | Data type | Format | Bytes | Display | Description | Example | Validation |
|----------|-----------|--------|-------|---------|-------------|---------|------------|
| id | Integer | NNNNN | 4 | 5 | Primary key; TMDb's id for the genre | 18 | Whole number greater than 0; unique |
| name | String | X(30) | 30 | 30 | The genre's name | Drama | Required (NOT NULL); up to 30 characters |

## movie_genres

| Variable | Data type | Format | Bytes | Display | Description | Example | Validation |
|----------|-----------|--------|-------|---------|-------------|---------|------------|
| tmdb_id | Integer | NNNNNNN | 4 | 7 | The movie in this pair; part of the primary key | 1381071 | Must match a tmdb_id in movies; deleted with the movie (ON DELETE CASCADE) |
| genre_id | Integer | NNNNN | 4 | 5 | The genre in this pair; part of the primary key | 878 | Must match an id in genres; the pair (tmdb_id, genre_id) is unique |

## recommendations

| Variable | Data type | Format | Bytes | Display | Description | Example | Validation |
|----------|-----------|--------|-------|---------|-------------|---------|------------|
| id | Integer | NNNNN | 4 | 5 | Primary key; numbers each saved suggestion | 11 | Created automatically by the database (AUTOINCREMENT); unique |
| title | String | X(100) | 100 | 100 | The suggested movie's title | Airplane! | Required (NOT NULL); up to 100 characters |
| reason | String | X(500) | 500 | 500 | The AI's one-sentence reason for the suggestion | A classic comedy that parodies the aviation genre… | Optional; up to 500 characters |
| tmdb_id | Integer | NNNNNNN | 4 | 7 | TMDb's id for the suggested movie, used for the link and poster | 813 | Optional; whole number greater than 0 when a TMDb match was found |
| poster_url | String | X(100) | 100 | 100 | Web address of the suggested movie's poster | https://image.tmdb.org/t/p/w342/7Q3e….jpg | Optional; empty when no poster was found |
| created_at | Date/time | YYYY-MM-DD HH:MM:SS | 4 | 19 | When this set of suggestions was saved | 2026-12-01 11:04:12 | Set automatically by the database (CURRENT_TIMESTAMP) |