baseline:
	PYTHONPATH=tasks/base-repo/src uv run pytest tasks/base-repo -q --benchmark-disable

hello:
	printf 'def add(a, b):\n    return a - b\n' > toy/calc.py
	uv run --env-file .env python agent/hello.py
	cd toy && uv run pytest -q

image:
	docker build -q -t selfcheck-agent .

# edit tasks/base-repo to plant the bug, then: make bug ID=some-name
bug:
	mkdir -p tasks/$(ID)
	git diff --relative=tasks/base-repo -- tasks/base-repo > tasks/$(ID)/bug.patch
	git checkout -- tasks/base-repo
	@echo "now write tasks/$(ID)/task.json and tasks/$(ID)/test_hidden.py"

check-tasks: image
	uv run python -m evals.check_tasks $(ID)

eval: image
	uv run --env-file .env python -m evals.run $(if $(QUICK),--quick) $(ARGS)

summary:
	uv run python -m evals.summarize $(FILES)

failures:
	uv run python -m evals.show $(FILES) $(ARGS)

site:
	uv run python -m evals.export_site

serve: site
	cd web && python3 -m http.server 8000

deploy: site
	cd web && vercel deploy --prod --yes
