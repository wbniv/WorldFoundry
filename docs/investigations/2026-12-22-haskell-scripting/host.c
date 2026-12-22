// Linux footprint probe. Standalone mailbox test double, no game dependencies.
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

static volatile float raw, input;
float read_mailbox(int i) { assert(i == 1909); return raw; }
void write_mailbox(int i, float v) { assert(i == 3024); input = v; }

#ifdef FORTH
#include "zforth.h"
#include "prelude.h"
static zf_ctx ctx;

zf_cell zf_host_parse_num(zf_ctx *c, const char *s) {
    char *end;
    float v = strtof(s, &end);
    if (*end) zf_abort(c, ZF_ABORT_NOT_A_WORD);
    return v;
}
zf_input_state zf_host_sys(zf_ctx *c, zf_syscall_id id, const char *word) {
    int index = (int)zf_pop(c);
    if (id == 128) zf_push(c, read_mailbox(index));
    else if (id == 129) write_mailbox(index, zf_pop(c));
    else abort();
    return ZF_INPUT_INTERPRET;
}
static int here(void) {
    zf_cell v;
    assert(zf_uservar_get(&ctx, ZF_USERVAR_HERE, &v) == ZF_OK);
    return (int)v;
}
static float player(void) {
    assert(zf_eval(&ctx, "_wfs0") == ZF_OK);
    zf_cell depth;
    assert(zf_uservar_get(&ctx, ZF_USERVAR_DSP, &depth) == ZF_OK);
    assert(depth == 0);
    return 0;
}
#elif defined(HASKELL)
#include "Rts.h"
#include "Player_stub.h"
#else
static float player(void) {
    write_mailbox(3024, read_mailbox(1909));
    return 0;
}
#endif

static void checkpoint(void) {
    puts("sample");
    fflush(stdout);
    if (getchar() != '\n') abort();
}

int main(int argc, char **argv) {
#ifdef FORTH
    zf_init(&ctx, 0);
    zf_bootstrap(&ctx);
    assert(zf_eval(&ctx, prelude) == ZF_OK);
    int before = here();
    assert(zf_eval(&ctx, ": _wfs0 INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox INDEXOF_INPUT write-mailbox\n;\n") == ZF_OK);
    printf("context=%zu prelude_here=%d player_here=%d\n", sizeof(ctx), before, here());
#elif defined(HASKELL)
    RtsConfig config = defaultRtsConfig;
    if (argc == 2) config.rts_opts = "-A256k";
    hs_init_ghc(&argc, &argv, config);
#endif
    checkpoint();
    for (int tick = 1; tick <= 1000000; ++tick) {
        raw = (float)(tick % 32768);
        input = -1;
        assert(player() == 0 && input == raw);
        if (tick == 1 || tick == 10000 || tick == 1000000) checkpoint();
    }
#ifdef HASKELL
    hs_exit();
#endif
}
