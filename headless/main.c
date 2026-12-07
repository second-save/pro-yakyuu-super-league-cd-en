/* gpgx-headless: Genesis Plus GX (Mega CD) with no window/sound, driven by a command script.
 * usage: gpgx-headless [-b bios_dir] disc.cue [script|-]
 * Script commands (one per line, '#' comments):
 *   wait N                 run N frames, no buttons
 *   hold BTN[+BTN..] N     hold buttons N frames (BTN: a b c x y z start mode up down left right)
 *   tap BTN[+BTN..] [N]    hold 8 frames, then release for N frames (default 20)
 *   port 1|2               send following input to this pad
 *   shot file.png          write the current frame
 *   save file / load file  save state (raw GPGX state) / load it
 *   peek SPACE ADDR LEN    hex dump; dump SPACE ADDR LEN file  raw bytes (big-endian order)
 *   poke SPACE ADDR HEX..  write bytes
 *     SPACE: m (main 68k bus) s (sub 68k bus) ram vram cram vsram vreg prg wram (2M) wram0 wram1 (1M banks)
 *   bp CPU TYPE A1 [A2]    breakpoint, CPU m|s, TYPE x r w (v = VRAM write, cpu m); each hit prints PC, registers, stack, 16 bytes at a0
 *   bplimit N / bpclear / regs
 *   reset / quit
 */
#include "shared.h"
#include "cpuhook.h"
#include <zlib.h>

char bios_j[1024] = "./bios_CD_J.bin", bios_u[1024] = "./bios_CD_U.bin";
void (*s68k_cpu_hook)(hook_type_t type, int width, unsigned int address, unsigned int value);

static uint16 pad[2];
static int cur_port;

int headless_input_update(void)
{
  input.pad[0] = pad[0];
  input.pad[4] = pad[1];
  input.pad[1] = pad[1];
  return 1;
}

static uint32 fb[720 * 576];

static void frame(void)
{
  system_frame_scd(0);
  static int16 snd_buf[48000]; audio_update(snd_buf); /* drain sound buffers */
}

static void run(int n) { while (n-- > 0) frame(); }

/* --- PNG writer (RGB8) --- */
static void be32(uint8 *p, uint32 v) { p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; }
static void chunk(FILE *f, const char *t, const uint8 *d, uint32 n)
{
  uint8 h[8]; be32(h, n); memcpy(h + 4, t, 4); fwrite(h, 1, 8, f);
  if (n) fwrite(d, 1, n, f);
  uint32 c = crc32(crc32(0, (const uint8 *)t, 4), d, n); be32(h, c); fwrite(h, 1, 4, f);
}
static void shot(const char *name)
{
  int w = bitmap.viewport.w + 2 * bitmap.viewport.x, h = bitmap.viewport.h + 2 * bitmap.viewport.y;
  uLongf rn = (uLongf)(w * 3 + 1) * h, zn = compressBound(rn);
  uint8 *raw = malloc(rn), *z = malloc(zn), *p = raw;
  for (int y = 0; y < h; y++)
  {
    *p++ = 0;
    for (int x = 0; x < w; x++) { uint32 c = fb[y * 720 + x]; *p++ = c >> 16; *p++ = c >> 8; *p++ = c; }
  }
  compress2(z, &zn, raw, rn, 6);
  FILE *f = fopen(name, "wb");
  if (!f) { fprintf(stderr, "cannot write %s\n", name); exit(1); }
  fwrite("\x89PNG\r\n\x1a\n", 1, 8, f);
  uint8 ih[13]; be32(ih, w); be32(ih + 4, h); ih[8] = 8; ih[9] = 2; ih[10] = ih[11] = ih[12] = 0;
  chunk(f, "IHDR", ih, 13); chunk(f, "IDAT", z, zn); chunk(f, "IEND", NULL, 0);
  fclose(f); free(raw); free(z);
}

/* --- memory spaces; 68k-side memories are stored word-swapped (LSB_FIRST) --- */
static int bus_rd(m68ki_cpu_core *c, uint32 a)
{
  cpu_memory_map *m = &c->memory_map[(a >> 16) & 0xff];
  if (m->base) return m->base[(a & 0xffff) ^ 1];
  return m->read8 ? m->read8(a) & 0xff : 0xff;
}
static void bus_wr(m68ki_cpu_core *c, uint32 a, int v)
{
  cpu_memory_map *m = &c->memory_map[(a >> 16) & 0xff];
  if (m->base) m->base[(a & 0xffff) ^ 1] = v;
  else if (m->write8) m->write8(a, v);
}
static uint8 *space(const char *s, uint32 *size, int *bus)
{
  *bus = 0;
  if (!strcmp(s, "m")) { *bus = 1; return NULL; }
  if (!strcmp(s, "s")) { *bus = 2; return NULL; }
  if (!strcmp(s, "ram")) { *size = sizeof(work_ram); return work_ram; }
  if (!strcmp(s, "vram")) { *size = sizeof(vram); return vram; }
  if (!strcmp(s, "cram")) { *size = sizeof(cram); return cram; }
  if (!strcmp(s, "vreg")) { *size = 0x20; return reg; } /* VDP registers, byte array */
  if (!strcmp(s, "vsram")) { *size = sizeof(vsram); return vsram; }
  if (!strcmp(s, "prg")) { *size = sizeof(scd.prg_ram); return scd.prg_ram; }
  if (!strcmp(s, "wram")) { *size = sizeof(scd.word_ram_2M); return scd.word_ram_2M; }
  if (!strcmp(s, "wram0")) { *size = sizeof(scd.word_ram[0]); return scd.word_ram[0]; }
  if (!strcmp(s, "wram1")) { *size = sizeof(scd.word_ram[1]); return scd.word_ram[1]; }
  fprintf(stderr, "unknown space %s\n", s); exit(1);
}
static int rd(const char *s, uint32 a)
{
  uint32 n; int bus; uint8 *p = space(s, &n, &bus);
  if (bus) return bus_rd(bus == 1 ? &m68k : &s68k, a);
  if (p == reg) return a < n ? p[a] : 0;
  return a < n ? p[a ^ 1] : 0; /* cram/vsram are also u16 arrays */
}
static void wr(const char *s, uint32 a, int v)
{
  uint32 n; int bus; uint8 *p = space(s, &n, &bus);
  if (bus) bus_wr(bus == 1 ? &m68k : &s68k, a, v);
  else if (a < n) p[a ^ 1] = v;
}

/* --- breakpoints --- */
typedef struct { int cpu, type; uint32 lo, hi; } bp_t;
static bp_t bps[64];
static int nbp, bp_left = 50;

static void regs(const char *name, m68ki_cpu_core *c)
{
  printf("%s PC=%06x", name, c->pc);
  for (int i = 0; i < 8; i++) printf(" d%d=%x", i, c->dar[i]);
  for (int i = 0; i < 8; i++) printf(" a%d=%x", i, c->dar[8 + i]);
  printf("\n");
}
static void hook(int cpu, hook_type_t type, int width, unsigned int addr, unsigned int value)
{
  int t = type == HOOK_M68K_E ? 'x' : type == HOOK_M68K_R ? 'r' : type == HOOK_M68K_W ? 'w' : type == HOOK_VRAM_W ? 'v' : 0;
  if (!t || bp_left <= 0) return;
  addr &= 0xffffff;
  for (int i = 0; i < nbp; i++)
    if (bps[i].cpu == cpu && bps[i].type == t && addr >= bps[i].lo && addr <= bps[i].hi)
    {
      m68ki_cpu_core *c = cpu == 'm' ? &m68k : &s68k;
      bp_left--;
      printf("hit %c%c addr=%06x val=%x w=%d PC=%06x", cpu, t, addr, value, width, c->pc);
      for (int r = 0; r < 8; r++) printf(" d%d=%x", r, c->dar[r]);
      for (int r = 0; r < 8; r++) printf(" a%d=%x", r, c->dar[8 + r]);
      printf(" stack:");
      for (int r = 0; r < 24; r++) printf("%s%02x", r % 4 ? "" : " ", bus_rd(c, c->dar[15] + r));
      printf(" (a0):");
      for (int r = 0; r < 16; r++) printf("%02x", bus_rd(c, c->dar[8] + r));
      printf("\n");
      return;
    }
}
static void mhook(hook_type_t t, int w, unsigned int a, unsigned int v) { hook('m', t, w, a, v); }
static void shook(hook_type_t t, int w, unsigned int a, unsigned int v) { hook('s', t, w, a, v); }
static void bp_update(void)
{
  int m = 0, s = 0;
  for (int i = 0; i < nbp; i++) { if (bps[i].cpu == 'm') m = 1; else s = 1; }
  cpu_hook = m ? mhook : NULL;
  s68k_cpu_hook = s ? shook : NULL;
}

static uint16 buttons(const char *s)
{
  static const struct { const char *n; uint16 v; } B[] = {
    {"a", INPUT_A}, {"b", INPUT_B}, {"c", INPUT_C}, {"x", INPUT_X}, {"y", INPUT_Y}, {"z", INPUT_Z},
    {"start", INPUT_START}, {"mode", INPUT_MODE}, {"up", INPUT_UP}, {"down", INPUT_DOWN},
    {"left", INPUT_LEFT}, {"right", INPUT_RIGHT}};
  uint16 m = 0; char buf[128]; strncpy(buf, s, sizeof buf - 1); buf[sizeof buf - 1] = 0;
  for (char *t = strtok(buf, "+"); t; t = strtok(NULL, "+"))
  {
    unsigned i;
    for (i = 0; i < sizeof B / sizeof *B && strcmp(t, B[i].n); i++);
    if (i == sizeof B / sizeof *B) { fprintf(stderr, "unknown button %s\n", t); exit(1); }
    m |= B[i].v;
  }
  return m;
}

static uint8 state_buf[STATE_SIZE];

static int command(char *line)
{
  char *hash = strchr(line, '#'); if (hash) *hash = 0;
  char *argv[64]; int argc = 0;
  for (char *t = strtok(line, " \t\r\n"); t && argc < 64; t = strtok(NULL, " \t\r\n")) argv[argc++] = t;
  if (!argc) return 1;
  const char *c = argv[0];
#define NEED(n) if (argc < (n)) { fprintf(stderr, "%s: missing argument\n", c); exit(1); }
  if (!strcmp(c, "wait")) { NEED(2); pad[cur_port] = 0; run(atoi(argv[1])); }
  else if (!strcmp(c, "hold")) { NEED(3); pad[cur_port] = buttons(argv[1]); run(atoi(argv[2])); pad[cur_port] = 0; }
  else if (!strcmp(c, "tap")) { NEED(2); pad[cur_port] = buttons(argv[1]); run(8); pad[cur_port] = 0; run(argc > 2 ? atoi(argv[2]) : 20); }
  else if (!strcmp(c, "port")) { NEED(2); cur_port = atoi(argv[1]) == 2; }
  else if (!strcmp(c, "shot")) { NEED(2); shot(argv[1]); }
  else if (!strcmp(c, "save"))
  {
    NEED(2); int n = state_save(state_buf); FILE *f = fopen(argv[1], "wb");
    if (!f) { fprintf(stderr, "cannot write %s\n", argv[1]); exit(1); }
    fwrite(state_buf, 1, n, f); fclose(f);
  }
  else if (!strcmp(c, "load"))
  {
    NEED(2); FILE *f = fopen(argv[1], "rb");
    if (!f) { fprintf(stderr, "cannot read %s\n", argv[1]); exit(1); }
    fread(state_buf, 1, sizeof state_buf, f); fclose(f);
    if (!state_load(state_buf)) { fprintf(stderr, "bad state %s\n", argv[1]); exit(1); }
  }
  else if (!strcmp(c, "peek"))
  {
    NEED(4); uint32 a = strtoul(argv[2], 0, 16), n = strtoul(argv[3], 0, 16);
    for (uint32 i = 0; i < n; i++)
    {
      if (i % 16 == 0) printf("%s%06x:", i ? "\n" : "", a + i);
      printf(" %02x", rd(argv[1], a + i));
    }
    printf("\n");
  }
  else if (!strcmp(c, "dump"))
  {
    NEED(5); uint32 a = strtoul(argv[2], 0, 16), n = strtoul(argv[3], 0, 16);
    FILE *f = fopen(argv[4], "wb");
    if (!f) { fprintf(stderr, "cannot write %s\n", argv[4]); exit(1); }
    for (uint32 i = 0; i < n; i++) fputc(rd(argv[1], a + i), f);
    fclose(f);
  }
  else if (!strcmp(c, "poke"))
  {
    NEED(4); uint32 a = strtoul(argv[2], 0, 16);
    for (int i = 3; i < argc; i++)
      for (char *h = argv[i]; h[0] && h[1]; h += 2) { char b[3] = {h[0], h[1], 0}; wr(argv[1], a++, strtoul(b, 0, 16)); }
  }
  else if (!strcmp(c, "bp"))
  {
    NEED(4); if (nbp == 64) { fprintf(stderr, "too many breakpoints\n"); exit(1); }
    bp_t *b = &bps[nbp++]; b->cpu = argv[1][0]; b->type = argv[2][0];
    b->lo = strtoul(argv[3], 0, 16); b->hi = argc > 4 ? strtoul(argv[4], 0, 16) : b->lo;
    bp_update();
  }
  else if (!strcmp(c, "bplimit")) { NEED(2); bp_left = atoi(argv[1]); }
  else if (!strcmp(c, "bpclear")) { nbp = 0; bp_update(); }
  else if (!strcmp(c, "regs")) { regs("main", &m68k); regs("sub ", &s68k); }
  else if (!strcmp(c, "reset")) system_reset();
  else if (!strcmp(c, "quit")) return 0;
  else { fprintf(stderr, "unknown command %s\n", c); exit(1); }
  fflush(stdout);
  return 1;
}

int main(int argc, char **argv)
{
  int ai = 1;
  if (argc > 2 && !strcmp(argv[1], "-b"))
  {
    snprintf(bios_j, sizeof bios_j, "%s/bios_CD_J.bin", argv[2]);
    snprintf(bios_u, sizeof bios_u, "%s/bios_CD_U.bin", argv[2]);
    ai = 3;
  }
  if (argc <= ai) { fprintf(stderr, "usage: %s [-b bios_dir] disc.cue [script|-]\n", argv[0]); return 1; }

  error_init();
  set_config_defaults();
  system_bios = 0;
  memset(boot_rom, 0xff, sizeof(boot_rom));

  memset(&bitmap, 0, sizeof(t_bitmap));
  bitmap.width = 720; bitmap.height = 576; bitmap.pitch = 720 * 4;
  bitmap.data = (uint8 *)fb;
  bitmap.viewport.changed = 3;

  if (!load_rom(argv[ai])) { fprintf(stderr, "cannot load %s\n", argv[ai]); return 1; }
  if (system_hw != SYSTEM_MCD) fprintf(stderr, "warning: not running as Mega CD (BIOS missing?)\n");
  audio_init(44100, 0);
  system_init();
  if (system_hw == SYSTEM_MCD)
  {
    /* fresh formatted internal backup RAM every run (same format block as the SDL frontend) */
    static const uint8 fmt[0x40] = {
      0x5f,0x5f,0x5f,0x5f,0x5f,0x5f,0x5f,0x5f,0x5f,0x5f,0x5f,0x00,0x00,0x00,0x00,0x40,
      0x00,0x7d,0x00,0x7d,0x00,0x7d,0x00,0x7d,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
      0x53,0x45,0x47,0x41,0x5f,0x43,0x44,0x5f,0x52,0x4f,0x4d,0x00,0x01,0x00,0x00,0x00,
      0x52,0x41,0x4d,0x5f,0x43,0x41,0x52,0x54,0x52,0x49,0x44,0x47,0x45,0x5f,0x5f,0x5f};
    memset(scd.bram, 0, sizeof(scd.bram));
    memcpy(scd.bram + sizeof(scd.bram) - 0x40, fmt, 0x40);
  }
  system_reset();

  FILE *in = argc > ai + 1 && strcmp(argv[ai + 1], "-") ? fopen(argv[ai + 1], "r") : stdin;
  if (!in) { fprintf(stderr, "cannot read script\n"); return 1; }
  char line[4096];
  while (fgets(line, sizeof line, in) && command(line));
  audio_shutdown();
  error_shutdown();
  return 0;
}
