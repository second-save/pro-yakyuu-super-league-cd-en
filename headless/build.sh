#!/bin/sh
# Build gpgx-headless from ext/gpgx (Genesis Plus GX) using its SDL2 makefile minus SDL, plus CPU hooks.
set -e
H=$(cd "$(dirname "$0")" && pwd); G=$H/../ext/gpgx
R=../../../headless  # make cannot handle the spaces in the project path: refer to headless/ relative to ext/gpgx/sdl
[ -d "$G" ] || git clone --depth 1 https://github.com/ekeeke/Genesis-Plus-GX "$G"
# upstream has no execution hook in the sub-CPU loop: add one (idempotent)
grep -q 'headless exec hook' "$G/core/m68k/s68kcpu.c" || sed -i '' 's#^    REG_IR = m68ki_read_imm_16();#    if (cpu_hook) cpu_hook(HOOK_M68K_E, 0, REG_PC, 0); /* headless exec hook */\
&#' "$G/core/m68k/s68kcpu.c"
# cdd.c: CDLOG=1 prints every data sector read (idempotent)
grep -q 'headless CDLOG' "$G/core/cd_hw/cdd.c" || git -C "$G" apply "$H/cdlog.patch"
sed -e 's#`sdl2-config --cflags`##' -e 's#`sdl2-config --libs`##' -e 's#-march=native -O6#-O2#' \
    -e 's#-DUSE_16BPP_RENDERING#-DUSE_32BPP_RENDERING -DHOOK_CPU#' \
    -e 's#-I$(SRCDIR)/../sdl -I$(SRCDIR)/../sdl/sdl2#-I'"$R"' -I$(SRCDIR)/../sdl -I$(SRCDIR)/debug#' \
    -e 's#^NAME.*#NAME = '"$R"'/gpgx-headless#' -e 's#^OBJDIR.*#OBJDIR = '"$R"'/obj#' \
    -e 's#\$(OBJDIR)/main.o#$(OBJDIR)/main.o $(OBJDIR)/cpuhook.o#' \
    -e 's#-std=c99 -pedantic-errors#-std=gnu99 -fcommon -Wno-unused-result#' \
    "$G/sdl/Makefile.sdl2" > "$H/Makefile.gen"
cat >> "$H/Makefile.gen" <<'M'
$(OBJDIR)/main.o : HEADLESS/main.c
	$(CC) -c $(CFLAGS) $(INCLUDES) $(DEFINES) $< -o $@
$(OBJDIR)/cpuhook.o : $(SRCDIR)/debug/cpuhook.c
	$(CC) -c $(CFLAGS) $(INCLUDES) $(DEFINES) $< -o $@
# the sub-CPU core gets its own hook pointer
$(OBJDIR)/s68kcpu.o : $(SRCDIR)/m68k/s68kcpu.c
	$(CC) -c $(CFLAGS) $(INCLUDES) $(DEFINES) -Dcpu_hook=s68k_cpu_hook $< -o $@
M
sed -i '' "s#HEADLESS#$R#" "$H/Makefile.gen"
cd "$G/sdl" && make -f "$H/Makefile.gen" -j8 "$@"
