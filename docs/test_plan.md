# Test plan

| Id | Type | Input | Expected | Test that checks it | Actual |
|----|------|-------|----------|---------------------|--------|
| B1 | boundary | rate with stars 1, then 5 | both accepted |test_rate_boundaries|pass |
| B2 | boundary | rate with stars 0, then 6 | both rejected with the message |test_rate_boundaries|Pass|
| A1 | abnormal | rate with stars "abc", then nothing | rejected, 400, page re-shown |test_rating_validation |Pass|
| P1 | path | save the same movie twice | one row in movies |test_save_twice_does_not duplicate | Pass|
| P2 | path | search with a blank query | form shown, no request sent |test_search_blank_shows_form | Pass|
| P3 | path | delete a rated movie | movie and its rating both gone |test_status_delete_and_my_movies| Pass|
| A2 | abnormal | GET /movie/999999 | 404 page, not a stack trace |test_unkown_movie_404| Pass|
| A3 | abnormal | search with the wrong TMDb key | message on the page, status 200 |test_missing_key_raises| Pass|