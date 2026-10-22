mkdir -p docs logs static/img || exit 1
touch logs/app.log || exit 1

printf '%s\n' 'GET routes in main.py:'
if grep -nF '@app.get' main.py; then
    printf '%s\n' 'Search completed.'
else
    result=$?
    if [ "$result" -eq 1]; then
        printf '%s\n' 'No matching routes found.'
    else
        printf '%s\n' 'Could not search main.py.' >&2
        exit "$result"

    fi

fi