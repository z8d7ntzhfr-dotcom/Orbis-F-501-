.PHONY: all eboot host package clean prepare prepare-package pkg-only pkg-validate verify

TARGET := eboot.bin
BUILD_DIR := build
DIST_DIR := dist
APP_NAME := Orbis-F-501
PACKAGE_DIR := $(DIST_DIR)/$(APP_NAME)
TITLE_ID := ORBF00501
CONTENT_ID := EP9000-ORBF00501_00-ORBISF5010000000

OO_PS4_TOOLCHAIN ?= $(OPENORBIS_TOOLCHAIN)
CC := clang
LD := ld.lld
HOST_CC := cc
TOOLCHAIN_BIN := $(OO_PS4_TOOLCHAIN)/bin/linux
CREATE_FSELF := $(TOOLCHAIN_BIN)/create-fself
CREATE_GP4 := $(TOOLCHAIN_BIN)/create-gp4
PKG_TOOL := $(TOOLCHAIN_BIN)/PkgTool.Core

CFLAGS := --target=x86_64-pc-freebsd12-elf -fPIC -funwind-tables -O2 -Wall -Wextra
CFLAGS += -isysroot $(OO_PS4_TOOLCHAIN) -isystem $(OO_PS4_TOOLCHAIN)/include
PS4_CPPFLAGS := -DORBIS_BUILD=1
PS4_LDFLAGS := -m elf_x86_64 -pie --script $(OO_PS4_TOOLCHAIN)/link.x
PS4_LDFLAGS += --eh-frame-hdr -L$(OO_PS4_TOOLCHAIN)/lib -lc -lkernel -lSceSystemService
PS4_LDFLAGS += $(OO_PS4_TOOLCHAIN)/lib/crt1.o

all: eboot

eboot: prepare
	@if [ -z "$(strip $(OO_PS4_TOOLCHAIN))" ]; then \
		echo "ERROR: OO_PS4_TOOLCHAIN or OPENORBIS_TOOLCHAIN is required for PS4 builds."; \
		exit 2; \
	fi
	@mkdir -p $(BUILD_DIR)
	$(CC) $(PS4_CPPFLAGS) $(CFLAGS) -c src/main.c -o $(BUILD_DIR)/main.o
	$(LD) $(BUILD_DIR)/main.o -o $(BUILD_DIR)/$(APP_NAME).elf $(PS4_LDFLAGS)
	$(CREATE_FSELF) -in=$(BUILD_DIR)/$(APP_NAME).elf -out=$(BUILD_DIR)/$(APP_NAME).oelf --eboot "$(TARGET)" --paid 0x3800000000000011
	python3 scripts/validate_eboot.py $(TARGET)

host: prepare
	$(HOST_CC) -DHOST_BUILD=1 -Wall -Wextra -Werror src/main.c -o $(BUILD_DIR)/orbisshell-host

prepare:
	@mkdir -p $(BUILD_DIR) $(DIST_DIR) $(PACKAGE_DIR)/sce_sys
	@python3 scripts/generate_icon.py --output sce_sys/icon0.png
	@python3 scripts/create_param_sfo.py --output sce_sys/param.sfo

prepare-package: eboot verify
	python3 scripts/validate_eboot.py $(TARGET)
	@rm -rf $(PACKAGE_DIR)
	@mkdir -p $(PACKAGE_DIR)/sce_sys/about $(PACKAGE_DIR)/sce_module $(PACKAGE_DIR)/app0
	@mkdir -p $(PACKAGE_DIR)/assets/audio $(PACKAGE_DIR)/assets/fonts $(PACKAGE_DIR)/assets/images $(PACKAGE_DIR)/assets/misc $(PACKAGE_DIR)/assets/videos
	@cp $(TARGET) $(PACKAGE_DIR)/eboot.bin
	@cp sce_sys/param.sfo $(PACKAGE_DIR)/sce_sys/param.sfo
	@cp sce_sys/icon0.png $(PACKAGE_DIR)/sce_sys/icon0.png
	@cp assets/launch.html $(PACKAGE_DIR)/app0/index.html
	cd $(PACKAGE_DIR) && $(CREATE_GP4) -out $(APP_NAME).gp4 --content-id=$(CONTENT_ID) --files "eboot.bin sce_sys/param.sfo sce_sys/icon0.png app0/index.html"
	python3 scripts/ensure_gp4_dirs.py --gp4 $(PACKAGE_DIR)/$(APP_NAME).gp4 --package-root $(PACKAGE_DIR) --content-id $(CONTENT_ID)
	python3 scripts/validate_assets.py --sfo $(PACKAGE_DIR)/sce_sys/param.sfo --icon $(PACKAGE_DIR)/sce_sys/icon0.png

pkg-only:
	@test -f $(PACKAGE_DIR)/$(APP_NAME).gp4 || { echo "ERROR: validated GP4 is missing."; exit 2; }
	@test -x "$(PKG_TOOL)" || { echo "ERROR: OpenOrbis PkgTool.Core is unavailable."; exit 2; }
	@rm -f $(DIST_DIR)/$(CONTENT_ID).pkg
	cd $(PACKAGE_DIR) && $(PKG_TOOL) pkg_build $(APP_NAME).gp4 ..

pkg-validate:
	@test -f $(DIST_DIR)/$(CONTENT_ID).pkg || { echo "ERROR: PKG was not produced."; exit 2; }
	$(PKG_TOOL) pkg_validate $(DIST_DIR)/$(CONTENT_ID).pkg

package: prepare-package
	python3 scripts/validate_eboot.py $(TARGET)
	python3 scripts/validate_assets.py --sfo $(PACKAGE_DIR)/sce_sys/param.sfo --icon $(PACKAGE_DIR)/sce_sys/icon0.png
	$(MAKE) pkg-only
	$(MAKE) pkg-validate

verify:
	@python3 scripts/validate_assets.py

clean:
	@rm -rf $(BUILD_DIR) $(DIST_DIR) $(TARGET)
