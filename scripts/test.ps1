docker compose run --rm --no-deps -T worker python -m pytest -q -p no:cacheprovider test_studio.py
if($LASTEXITCODE){exit 1}
docker compose run --rm --no-deps -T api python -m pytest -qs -p no:cacheprovider test_access.py
exit $LASTEXITCODE
