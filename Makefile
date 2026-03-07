PYTHON = python3
PIP = $(PYTHON) -m pip
NAME = a_maze_ing.py
CONFIG = config.txt
SRC_DIR = mazegen

all: run

install:
	$(PIP) install flake8 mypy build wheel pip

run:
	@$(PYTHON) $(NAME) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(NAME) $(CONFIG)

lint:
	$(PYTHON) -m flake8 $(SRC_DIR) $(NAME)
	$(PYTHON) -m mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs $(SRC_DIR) $(NAME)

clean:
	rm -rf .mypy_cache build dist *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} +
	@echo "Cleanup done!"

package:
	$(PYTHON) -m build
	@cp dist/*.whl .
	@echo "Package .whl created in root directory."

.PHONY: all install run debug lint clean package