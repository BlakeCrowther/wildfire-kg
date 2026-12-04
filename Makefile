.PHONY: bootstrap format lint typecheck test verify

bootstrap:
	uv sync --locked

format:
	uv run ruff check --select I --fix
	uv run ruff format

lint:
	uv run ruff check
	uv run ruff format --check
	tools/check-doc-frontmatter

typecheck:
	uv run pyright

test:
	uv run pytest

verify: lint typecheck test
