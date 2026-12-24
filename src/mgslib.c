#include <sys/types.h>
#include <libgte.h>
#include <libgpu.h>
/* Three small functions of Sony's libraries that tools/objc.py cannot translate */
extern short rsin_tbl[]; extern unsigned short *_spu_RXX, _spu_RQ[]; extern int _spu_env;
int sin_1(int a) { return a <= 2048 ? a <= 1024 ? rsin_tbl[a] : rsin_tbl[2048 - a] : a <= 3072 ? -rsin_tbl[a - 2048] : -rsin_tbl[4096 - a]; }
int rsin(int a) { return a < 0 ? -sin_1(-a & 4095) : sin_1(a & 4095); }
int rcos(int a) { if (a < 0) a = -a; a &= 4095; return a <= 2048 ? a <= 1024 ? rsin_tbl[1024 - a] : -rsin_tbl[a - 1024] : a <= 3072 ? -rsin_tbl[3072 - a] : rsin_tbl[a - 3072]; }
unsigned _SpuSetAnyVoice(int on, unsigned bits, int lo, int hi) { unsigned short *r = _spu_RXX; unsigned a = bits & 0xffff, b = bits >> 16 & 255;
	if (on == 0) { r[lo] &= ~a; r[hi] &= ~b; } else if (on == 1) { r[lo] |= a; r[hi] |= b; } else if (on == 8) { r[lo] = a; r[hi] = (r[hi] & 0xff00) | b; } return r[lo] | (r[hi] & 255) << 16; }
void hle_log(const char *f, ...); void hle_quit(void);
void _96_init(void) {} void _96_remove(void) {} int SetGraphDebug(int v) { return 0; } void SetMem(int v) {} u32 *BreakDraw(void) { return (u32 *)-1; } int GetSp(void) { return 0; }
int LoadExec(const char *n, unsigned a, unsigned b) { hle_log("another program asked for: %s\n", n); hle_quit(); return 0; }
int SafetyCheck(int m, int s, int f) { return 0; }                    /* the drive's state after a change of discs: a disc image is always in */
/* no PocketStation */
static int s_mcx; int McxStartCom(void) { return 1; } int McxStopCom(void) { return 1; } int McxCardType(int p) { s_mcx = 1; return 1; } int McxGetSerial(int p, unsigned *v) { return s_mcx = 1; } int McxHideTrans(int p) { return s_mcx = 1; } int McxShowTrans(int p, int a, int b) { return s_mcx = 1; }
int McxSync(int m, int *cmd, int *res) { *cmd = 0; *res = 1; return s_mcx ? s_mcx = 0, 1 : -1; }
DRAWENV *SetDefDrawEnv(DRAWENV *e, int x, int y, int w, int h) { e->clip.x = x; e->clip.y = y; e->clip.w = w; e->clip.h = h; e->tw.x = e->tw.y = e->tw.w = e->tw.h = 0; e->r0 = e->g0 = e->b0 = 0; e->dtd = 1; e->dfe = h <= 256; e->ofs[0] = x; e->ofs[1] = y; e->tpage = 10; e->isbg = 0; return e; }
/* commands of the drawing chip as packets */
static int cl(int v, int m) { return v < 0 ? 0 : v > m ? m : v; }
#define LEN(p, n) (*(unsigned *)(p) = (*(unsigned *)(p) & 0xffffff) | (unsigned)(n) << 24)
void SetDrawEnv(DR_ENV *d, DRAWENV *e) { unsigned *c = (unsigned *)d + 1; int x = e->clip.x, y = e->clip.y, w = e->clip.w, h = e->clip.h, n = 6;
	c[0] = 0xe3000000u | cl(x, 1023) | cl(y, 511) << 10; c[1] = 0xe4000000u | cl(x + w - 1, 1023) | cl(y + h - 1, 511) << 10; c[2] = 0xe5000000u | (e->ofs[0] & 0x7ff) | (e->ofs[1] & 0x7ff) << 11;
	c[3] = 0xe1000000u | (e->dtd ? 0x200 : 0) | (e->dfe ? 0x400 : 0) | (e->tpage & 0x9ff); c[4] = 0xe2000000u | (e->tw.y >> 3 & 31) << 15 | (e->tw.x >> 3 & 31) << 10 | (-e->tw.h & 255) >> 3 << 5 | (-e->tw.w & 255) >> 3; c[5] = 0xe6000000u;
	if (e->isbg) { w = cl(w, 1023); h = cl(h, 511); c[6] = e->r0 | e->g0 << 8 | e->b0 << 16; if (x & 63 || w & 63) { c[6] |= 0x60000000; x -= e->ofs[0]; y -= e->ofs[1]; } else c[6] |= 0x02000000; c[7] = (x & 0xffff) | y << 16; c[8] = w | h << 16; n = 9; } LEN(d, n); }
void SetDrawArea(DR_AREA *d, RECT *r) { unsigned *c = (unsigned *)d + 1; c[0] = 0xe3000000u | cl(r->x, 1023) | cl(r->y, 511) << 10; c[1] = 0xe4000000u | cl(r->x + r->w - 1, 1023) | cl(r->y + r->h - 1, 511) << 10; LEN(d, 2); }
