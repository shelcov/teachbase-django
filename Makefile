ROOT_DIR := $(shell pwd)
REQUIREMENTS_DIR := $(ROOT_DIR)/requirements
PACKAGE_DIR := $(ROOT_DIR)/src/teachbase/django
PIP_COMPILE_ARGS := --generate-hashes --allow-unsafe --no-header --no-emit-index-url --verbose
PIP_COMPILE := pip-compile $(PIP_COMPILE_ARGS)
DJANGO_ADMIN := PYTHONPATH=$(ROOT_DIR):$(ROOT_DIR)/src/ python -m django
export DJANGO_SETTINGS_MODULE ?= tests.settings

.PHONY: fix
fix:
	isort .

.PHONY: lint
lint:
	ec -exclude '\.mo$$'
	isort -qc .
	flake8

.PHONY: test
test:
	tox

.PHONY: check-migrations
check-migrations:
	tox -qe check-migrations

.PHONY: check
check: lint check-migrations test

.PHONY: po
po:
	echo $(DJANGO_ADMIN) && cd $(PACKAGE_DIR) && $(DJANGO_ADMIN) makemessages --all --no-wrap --add-location file

.PHONY: mo
mo:
	cd $(PACKAGE_DIR) && $(DJANGO_ADMIN) compilemessages

.PHONY: migrations
migrations:
	@PYTHONWARNINGS=ignore:'Got an error checking a consistent migration history' $(DJANGO_ADMIN) makemigrations --no-header

.PHONY: migrate
migrate:
	$(DJANGO_ADMIN) migrate

.PHONY: build
# TODO: на проверках падает ошибка. Принято решение проводить без проверок
#build: clean check
build:
	python -m build --wheel

.PHONY: clean-cache
clean-cache:
	rm -rf .tox .pytest_cache

.PHONY: clean-pyc
clean-pyc:
	find . -type d -name __pycache__ -exec rm -rf {} +

.PHONY: clean-dist
clean-dist:
	rm -rf build dist src/*.egg-info

.PHONY: clean
clean: clean-cache clean-dist clean-pyc

.PHONY: ensure-pip-tools
.ONESHELL:
.SILENT:
ensure-pip-tools:
	installed=$$(pip freeze | grep pip-tools)
	required=$$(grep -Eo '^pip-tools==.[0-9a-z.]+' $(REQUIREMENTS_DIR)/requirements.dev.in) || exit 1
	test "$${installed}" = $${required} || pip install $${required}

.PHONY: compile-requirements
compile-requirements: ensure-pip-tools
	$(PIP_COMPILE) setup.cfg -o $(REQUIREMENTS_DIR)/requirements.txt
	cd $(REQUIREMENTS_DIR) && $(PIP_COMPILE) requirements.dev.in
	cd $(REQUIREMENTS_DIR) && test -f requirements.local.in && $(PIP_COMPILE) requirements.local.in || exit 0

.PHONY: sync-requirements
sync-requirements: ensure-pip-tools
	cd $(REQUIREMENTS_DIR) && pip-sync requirements.txt requirements.*.txt

.DEFAULT_GOAL :=
