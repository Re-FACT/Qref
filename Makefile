# 
# Top Makefile
# ------------
#

# Define executables
PYTHON_EXEC ?= python3
VERSION_FILE = VERSION.md
TAGGED_COMMIT_FILE = .TAGGED_COMMIT
VERSION_BUMP_TYPE = minor
FORCE_COMMIT_VERSION_UPDATE = off
CLANG_FORMAT_EXEC ?= clang-format-10
XML_FORMAT_EXEC ?= xmllint
PYTHON_FORMAT_EXEC ?= black
SUBMODULE=
NUM_JOBS=2

# Do not show details command lines called when each make target is run
.SILENT:

# Put it first so that "make" without argument is like "make help".
export COMMENT_EXTRACT

# Put it first so that "make" without argument is like "make help".
help:
	@${PYTHON_EXEC} -c "$$COMMENT_EXTRACT"

.PHONY: help

checkout: 
# Checkout all the submodules
	git submodule init ${SUBMODULE}
	git submodule update --init --recursive ${SUBMODULE}

checkout_gitlab:
# This command is to checkout all the git submodules in this directory (ONLY for gitlab users!!!)
	${PYTHON_EXEC} ${INFRA_ROOT}/scripts/git_submodule_checkout_bot.py --root_dir . --link_map ${INFRA_ROOT}/constants/github2gitlab_link_map.yaml --verbose

update_version:
# Update the patch count in the version number
	echo "======== Bump up patch count in the version number ========"; \
	${PYTHON_EXEC} ${INFRA_ROOT}/scripts/version_updater.py --version_file ${VERSION_FILE} --tagged_commit ${TAGGED_COMMIT_FILE} --force_commit ${FORCE_COMMIT_VERSION_UPDATE}	

release_version:
# Update the patch count in the version number
	echo "======== Bump up release in the version number ========"; \
	${PYTHON_EXEC} ${INFRA_ROOT}/scripts/version_updater.py --version_file ${VERSION_FILE} --tagged_commit ${TAGGED_COMMIT_FILE} --release --bump_type ${VERSION_BUMP_TYPE}	

generate_initial_tagged_commit:
# Create the first version of tagged commit file, used for version update
	git rev-list --max-parents=0 --abbrev-commit HEAD > ${TAGGED_COMMIT_FILE}

quick_test:
# Run quick tests (only file generate, no ptpx run)
	${PYTHON_EXEC} tests/scripts/run_reg_test.py --config tests/common/test_config.yaml --task tests/common/quick_test_task_list.yaml --root ${PWD} --j ${NUM_JOBS}

reg_test:
# Run regression tests (full flow run using ptpx)
	${PYTHON_EXEC} tests/scripts/run_reg_test.py --config tests/common/test_config.yaml --task tests/common/reg_test_task_list.yaml --root ${PWD} --j ${NUM_JOBS}

format-xml:
# Format all the XML files under this project, excluding submodules
	for f in `find tests -type f -iname *.xml`; \
	do \
	XMLLINT_INDENT="  " && ${XML_FORMAT_EXEC} --format $${f} --output $${f} || exit 1; \
	done

format-py:
# Format all the python scripts under this project, excluding submodule and symbolic links
	for f in `find scripts -type f -iname *.py`; \
	do \
	${PYTHON_FORMAT_EXEC} $${f} --line-length 100 || exit 1; \
	done

format-all: format-xml format-py
# Format all the XML and Python codes

upgrade_conf_from_v0p4px_to_v0p5px:
# Upgrade configuration YAML file of v0.4.x version or below to be compatible with v0.5.x or later
	for f in `find tests/tasks/*timing*/config -type f -iname *.yaml`; \
	do \
	sed -ri 's/current_design: ("\w+")/current_design: [\1]/' $${f} || exit 1; \
	done

clean:
# Remove regression test results
	rm -rf tests/*/_*

# Functions to extract comments from Makefiles
define COMMENT_EXTRACT
import re
with open ('Makefile', 'r' ) as f:
    matches = re.finditer('^([0-9a-zA-Z-_]*):.*\n#(.*)', f.read(), flags=re.M)
    for _, match in enumerate(matches, start=1):
        header, content = match[1], match[2]
        print(f"  {header:10} {content}")
endef
