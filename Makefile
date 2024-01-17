CONDA_ENV = new_dl_env
CONDA_SRC = echo ""
MODULE_PURGE = echo ""
CONDA_ACT = echo ""
ifneq ($(wildcard /work/CESBIO/*),)
	MODULE_PURGE:=module purge
	CONDA_SRC:=module load conda/22.11.1
	CONDA_ACT:=conda activate /work/scratch/$(USER)/virtualenv/$(CONDA_ENV)
	CONDA = $(MODULE_PURGE) && $(CONDA_SRC) && $(CONDA_ACT)
else
	CONDA_ACT:=conda activate /home/dumeuri/virtualenv/$(CONDA_ENV)
	CONDA = $(CONDA_ACT)
endif

PYPATH = PYTHONPATH=./src/:${PYTHONPATH}



#####################
# Environment setup #
#####################
.PHONY:
build_conda:
	bash create-conda-env.sh $(CONDA_ENV)
######################
# Testing and linting #
#######################
.PHONY: check
check: test pylint mypy

.PHONY: test
test:
	pytest -vv test/

test_no_slow:
	pytest -vv -m "not slow" test/

test_no_hal:
	pytest -vv -m "not hal" test/

install:
	pip install -e .
flake8:
	flake8 .
pre_commit_all:
	pre-commit run --all-files
