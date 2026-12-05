baseline:
	PYTHONPATH=tasks/base-repo/src uv run pytest tasks/base-repo -q --benchmark-disable

hello:
	printf 'def add(a, b):\n    return a - b\n' > toy/calc.py
	uv run --env-file .env python agent/hello.py
	cd toy && uv run pytest -q
