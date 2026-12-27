# Detect OS
UNAME_S := $(shell uname -s)

# Directories (placed inside the OpenSTA root)
ROOT_DIR      := $(abspath .)
STA_SRC_DIR   := $(ROOT_DIR)
STA_BUILD_DIR := $(ROOT_DIR)/build-opensta
CUDD_SRC_DIR  := $(ROOT_DIR)/third_party/cudd
PREFIX_DIR    := $(ROOT_DIR)/install

# OS-specific configuration
ifeq ($(UNAME_S),Darwin)
    JOBS           := $(shell sysctl -n hw.ncpu)
    BREW_PREFIX    := $(shell brew --prefix)
    CUDD_CONF_ARGS :=
    CMAKE_OS_FLAGS := \
        -DCMAKE_PREFIX_PATH="$(BREW_PREFIX);$(BREW_PREFIX)/opt/bison;$(BREW_PREFIX)/opt/tcl-tk@8" \
        -DTCL_INCLUDE_PATH="$(BREW_PREFIX)/opt/tcl-tk@8/include/tcl-tk" \
        -DTCL_LIBRARY="$(BREW_PREFIX)/opt/tcl-tk@8/lib/libtcl8.6.dylib"
    EXE_EXT        :=
else ifneq (,$(findstring MINGW,$(UNAME_S))$(findstring UCRT,$(UNAME_S))$(findstring MSYS,$(UNAME_S)))
    # Windows (MSYS2 UCRT64 / MINGW64)
    JOBS           := $(shell nproc)
    PKG_PREFIX     := $(or $(MINGW_PACKAGE_PREFIX),mingw-w64-ucrt-x86_64)
    SYS_PREFIX     := $(or $(MINGW_PREFIX),/ucrt64)
    CUDD_CONF_ARGS := --build=x86_64-w64-mingw32
    CMAKE_OS_FLAGS := \
        -G "Ninja" \
        -DCMAKE_PREFIX_PATH="$(SYS_PREFIX)" \
        -DTCL_INCLUDE_PATH="$(SYS_PREFIX)/include" \
        -DTCL_LIBRARY="$(SYS_PREFIX)/lib/libtcl86.dll.a"
    EXE_EXT        := .exe
else
    # Linux (Ubuntu 22.04 / 24.04 / 26.04)
    JOBS           := $(shell nproc)
    SUDO           := $(shell [ $$(id -u) -eq 0 ] || echo sudo)
    CUDD_CONF_ARGS :=
    CMAKE_OS_FLAGS :=
    EXE_EXT        :=
endif

.PHONY: all deps cudd build install clean

all: build

# 1. Install system dependencies
deps:
ifeq ($(UNAME_S),Darwin)
	brew update && brew install \
		cmake git autoconf automake libtool \
		tcl-tk@8 swig bison flex eigen zlib fmt
else ifneq (,$(findstring MINGW,$(UNAME_S))$(findstring UCRT,$(UNAME_S))$(findstring MSYS,$(UNAME_S)))
	pacman -Sy --noconfirm --needed \
		git autoconf automake libtool make bison flex \
		$(PKG_PREFIX)-toolchain \
		$(PKG_PREFIX)-cmake \
		$(PKG_PREFIX)-ninja \
		$(PKG_PREFIX)-tcl \
		$(PKG_PREFIX)-swig \
		$(PKG_PREFIX)-eigen3 \
		$(PKG_PREFIX)-zlib \
		$(PKG_PREFIX)-fmt
else
	$(SUDO) apt-get update && DEBIAN_FRONTEND=noninteractive $(SUDO) apt-get install -y --no-install-recommends \
		ca-certificates build-essential cmake git \
		autoconf automake libtool \
		tcl-dev swig bison flex libfl-dev \
		libeigen3-dev zlib1g-dev libfmt-dev
endif

# 2. Clone and build CUDD 3.0.0
cudd: $(PREFIX_DIR)/lib/libcudd.a

$(PREFIX_DIR)/lib/libcudd.a:
	mkdir -p $(dir $(CUDD_SRC_DIR)) $(PREFIX_DIR)
	@if [ ! -d "$(CUDD_SRC_DIR)" ]; then \
		git clone --branch 3.0.0 --depth 1 https://github.com/The-OpenROAD-Project/cudd.git $(CUDD_SRC_DIR); \
	fi
	cd $(CUDD_SRC_DIR) && \
		autoreconf -fi && \
		./configure --prefix=$(PREFIX_DIR) --enable-silent-rules $(CUDD_CONF_ARGS) CFLAGS="-std=gnu17 -O2" CXXFLAGS="-O2" && \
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

# 4. Install the 'sta' binary into $(PREFIX_DIR)/bin/sta$(EXE_EXT)
install: build
	cmake --install $(STA_BUILD_DIR)

clean:
	rm -rf $(STA_BUILD_DIR) $(CUDD_SRC_DIR) $(PREFIX_DIR)
