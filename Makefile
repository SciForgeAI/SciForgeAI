.PHONY: install dev test lint run

install:
	pip install -e .

dev:
	pip install -e ".[dev,ml,chem]"

test:
	pytest -q

lint:
	ruff check .
	python -m compileall sciforgeai

run:
	uvicorn sciforgeai.app:app --reload
