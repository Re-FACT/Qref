# Detect OS
UNAME_S := $(shell uname -s)

# Directories (placed inside the OpenSTA root)
ROOT_DIR      := $(abspath .)
STA_SRC_DIR   := $(ROOT_DIR)
STA_BUILD_DIR := $(ROOT_DIR)/build-opensta
CUDD_SRC_DIR  := $(ROOT_DIR)/third_party/cudd
PREFIX_DIR    := $(ROOT_DIR)/install

# OS-specific parallelism, privilege, and CMake flags
ifeq ($(UNAME_S),Darwin)
    JOBS        := $(shell sysctl -n hw.ncpu)
    BREW_PREFIX := $(shell brew --prefix)
    CMAKE_OS_FLAGS := \
        -DCMAKE_PREFIX_PATH="$(BREW_PREFIX);$(BREW_PREFIX)/opt/bison;$(BREW_PREFIX)/opt/tcl-tk@8" \
        -DTCL_INCLUDE_PATH="$(BREW_PREFIX)/opt/tcl-tk@8/include/tcl-tk" \
        -DTCL_LIBRARY="$(BREW_PREFIX)/opt/tcl-tk@8/lib/libtcl8.6.dylib"
else
    JOBS        := $(shell nproc)
    SUDO        := $(shell [ $$(id -u) -eq 0 ] || echo sudo)
    CMAKE_OS_FLAGS :=
endif

.PHONY: all deps cudd build install clean

all: build

# 1. Install system dependencies (Ubuntu 22.04/24.04/26.04 or macOS Homebrew)
deps:
ifeq ($(UNAME_S),Darwin)
	brew update && brew install \
		cmake git autoconf automake libtool \
		tcl-tk@8 swig bison flex eigen zlib fmt
else
	$(SUDO) apt-get update && DEBIAN_FRONTEND=noninteractive $(SUDO) apt-get install -y --no-install-recommends \
		ca-certificates build-essential cmake git \
		autoconf automake libtool \
		tcl-dev swig bison flex \
		libeigen3-dev zlib1g-dev libfmt-dev
endif

# 2. Clone and build CUDD 3.0.0
cudd: $(PREFIX_DIR)/lib/libcudd.a

$(PREFIX_DIR)/lib/libcudd.a:
	mkdir -p $(dir $(CUDD_SRC_DIR)) $(PREFIX_DIR)
	@if [ ! -d "$(CUDD_SRC_DIR)" ]; then \
		git clone --branch 3.0.0 --depth 1 https://github.com $(CUDD_SRC_DIR); \
	fi
	cd $(CUDD_SRC_DIR) && \
		autoreconf -fi && \
		./configure --prefix=$(PREFIX_DIR) --enable-silent-rules CFLAGS="-std=gnu17 -O2" CXXFLAGS="-O2" && \
		make -j$(JOBS) && \
		make install

# 3. Configure and compile OpenSTA via CMake
build: cudd
	cmake -S $(STA_SRC_DIR) -B $(STA_BUILD_DIR) \
		-DCMAKE_BUILD_TYPE=Release \
		-DCMAKE_INSTALL_PREFIX=$(PREFIX_DIR) \
		-DCUDD_DIR=$(PREFIX_DIR) \
		-DUSE_TCL_READLINE=OFF \
		$(CMAKE_OS_FLAGS)
	cmake --build $(STA_BUILD_DIR) --parallel $(JOBS)

# 4. Install the 'sta' binary into $(PREFIX_DIR)/bin/sta
install: build
	cmake --install $(STA_BUILD_DIR)

clean:
	rm -rf $(STA_BUILD_DIR) $(CUDD_SRC_DIR) $(PREFIX_DIR)

