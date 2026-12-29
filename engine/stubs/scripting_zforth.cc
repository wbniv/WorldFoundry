#include <game/plant_settings.h>
// scripting_zforth.cc — zForth backend for forth_engine namespace.
//
// Compiled in when WF_FORTH_ENGINE_ZFORTH is defined (CMakeLists.txt).
// Sigil: `\` — handled by ScriptRouter before dispatch here; RunScript
// strips the `\ wf` opener line before passing to zf_eval.
//
// Cell type: float (see wf_zfconf.h). Mailbox indices and values flow
// through as floats on PC dev; on the real fixed-point target integer
// values are exact in float representation for typical mailbox indices.
//
// Bridge words (eval'd at Init):
//   : read-mailbox  128 sys ;   \ ZF_SYSCALL_USER+0: ( idx -- val )
//   : write-mailbox 129 sys ;   \ ZF_SYSCALL_USER+1: ( val idx -- )
//   : write-actor-mailbox 130 sys ;   \ ZF_SYSCALL_USER+2: ( val idx actor_idx -- )
//   : read-actor-mailbox 152 sys ;    \ custom 24 (3-23 taken): ( idx actor_idx -- val )
//   : random            153 sys ;    \ custom 25: ( -- nonnegative 24-bit integer )
//   : seed-random       154 sys ;    \ custom 26: ( seed -- )
//
// Control flow (zForth uses `fi` not `then`):
//   if ... fi        ( flag -- )
//   if ... else ... fi
//   begin ... until  ( flag -- )
//   begin ... again
//   limit start do ... loop
//
// Constants are loaded at AddConstantArray time:
//   3024 constant INDEXOF_INPUT
//   1009 constant INDEXOF_HARDWARE_JOYSTICK1_RAW
//   ...

#ifdef WF_FORTH_ENGINE_ZFORTH

#include "scripting_forth.hp"
#include "forth_source.hp"
#include "forth_math_zforth.hpp"
#include "lava_pairs.hpp"         // lava-pairs: the lava lamp's blob-pair pass (F3)

extern "C" {
#include <zforth.h>
}

#ifdef WF_NEURAL_FORTH
#include "neural_forth.h"
#endif

#include <scripting/scriptinterpreter.hp>
#include <mailbox/mailbox.hp>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdarg>
#include <string>
#include <unordered_map>
#include <vector>
#include <algorithm>  // std::sort — Filelight orders sibling segments biggest-first
#include <cctype>     // tolower — treemap file-extension classify
#include <dirent.h>
#include <sys/stat.h>
#include <cmath>      // atan2/cos/sin/sqrt for the FSN connector orientation
#include <ctime>      // time() for FSN file color-by-age
#include <chrono>     // the opt-in script profiler (--script-profile)
#include <cstdint>    // uint32_t for the small script random generator

#include <game/runtime_profile.hp>
#include <renderassets/rendacto.hp>
#include "level.hp"   // theLevel global (extern Level* theLevel); pulls in Actor/PhysicalAttributes
#include <game/doom_fire.hp>
#include <game/ui_font.hp>   // wfui::aimDial
#include <math/euler.hp>     // Euler — connector orientation
#include <math/angle.hp>

// ---------------------------------------------------------------------------
// Module state

static zf_ctx              g_ctx;
static MailboxesManager*   g_mgr     = nullptr;
static int                 g_curObj  = 0;
static uint32_t            g_randomState = 1;

// zForth cells are floats. Limit the result to 24 bits so every integer,
// including the low bits used by `random 3 &`, survives the round trip exactly.
static uint32_t ScriptRandom()
{
    uint32_t x = g_randomState;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    g_randomState = x;
    return x >> 8;
}

static void SeedScriptRandom(uint32_t seed)
{
    g_randomState = seed ? seed : 1;
}

// ---- Opt-in script profiler -------------------------------------------------
// `--script-profile` (or WF_SCRIPT_PROFILE=1) times every RunScript call per actor and prints, every
// 5 s, the five actors that took the most time: calls, mean and worst milliseconds per call. Off by
// default: one untaken branch per script call. Used to cost a level's Forth on the real device
// (docs/plans/2026-10-01-swarming-poster.md, Phase E step 1). Plain C++11, so it builds everywhere.
static bool g_profOn = false;
struct ProfAcc { double totalMs = 0, maxMs = 0; long calls = 0; };
static std::unordered_map<int, ProfAcc> g_profAcc;
static std::chrono::steady_clock::time_point g_profLast;
static long   g_profMbCalls = 0;         // read-mailbox / write-mailbox calls, and the time spent inside them
static double g_profMbMs    = 0;
extern "C" bool WFScriptProfileEnabled() { return g_profOn; }
extern "C" void WFScriptProfileEnable() { if(g_profOn)return; g_profAcc.clear(); g_profMbCalls=0; g_profMbMs=0; g_profOn = true; g_profLast = std::chrono::steady_clock::now(); }
static void ProfNote(int actor, double ms)
{
    ProfAcc& a = g_profAcc[actor];
    a.totalMs += ms; a.calls++; if (ms > a.maxMs) a.maxMs = ms;
    const auto now = std::chrono::steady_clock::now();
    if (std::chrono::duration<double>(now - g_profLast).count() < 5.0) return;
    std::vector<std::pair<int, ProfAcc>> v(g_profAcc.begin(), g_profAcc.end());
    std::sort(v.begin(), v.end(), [](const std::pair<int, ProfAcc>& x, const std::pair<int, ProfAcc>& y) { return x.second.totalMs > y.second.totalMs; });
    for (size_t i = 0; i < v.size() && i < 5; ++i)
        fprintf(stderr, "script-profile: actor %d: %ld calls, mean %.3f ms, worst %.3f ms\n", v[i].first, v[i].second.calls,
                v[i].second.totalMs / (double)v[i].second.calls, v[i].second.maxMs);
    if (g_profMbCalls)
        fprintf(stderr, "script-profile: mailbox bridge: %ld calls, mean %.3f us each (%.3f ms in 5 s)\n", g_profMbCalls,
                g_profMbMs * 1000.0 / (double)g_profMbCalls, g_profMbMs);
    g_profMbCalls = 0; g_profMbMs = 0;
    g_profAcc.clear(); g_profLast = now;
}

// FSN filesystem syscalls (custom 3-7 / sys 131-135)
struct CwdEntry { std::string name; bool is_dir; int64_t size; };
static std::vector<CwdEntry> g_cwd_entries;

// ---------------------------------------------------------------------------
// FSN Phase 2 — recursive tree builder (custom 8-10 / sys 136-138).
// The whole scan → radial layout → spawn (towers, files-on-tops, connector
// wires) lives here in C++ because zForth has no float trig/sqrt and only a
// 32-deep return stack (no deep recursion, no locals). The Director Forth
// script just calls fsn-config / fsn-build / fsn-navigate.
// See docs/plans/2026-06-12-filesys-browser-level.md.

struct FsnTower { int actorIdx; std::string path; float x, y, topZ; };
static std::vector<FsnTower> g_fsn_towers;    // dir towers in the CURRENT view (descend targets)
static std::vector<int>      g_fsn_spawned;   // every actor spawned this view (despawn on rebuild)
static std::string           g_fsn_root, g_fsn_start;   // current view root; start dir (ascend floor)
static int g_fsn_dirT = 0, g_fsn_fileT = 0, g_fsn_connT = 0;
static int g_fsn_maxDepth = 2, g_fsn_maxNodes = 120, g_fsn_playerIdx = 0;
static bool g_fsn_enterLatch = false, g_fsn_backLatch = false;
static bool g_fsn_pendingBuild = false;   // navigation despawns one frame, respawns the next

static const float FSN_PI = 3.14159265358979f;

// ---------------------------------------------------------------------------
// Filelight — 3D radial disk-usage sunburst (custom 12-21 / sys 140-149).
//
// The §6 split (docs/investigations/2026-06-13-zforth-recursion-stack-extension.md):
// C walks the tree, computes recursive byte sizes, and subdivides the [0,1)
// revolution circle proportionally — emitting a FLAT NUMERIC TABLE of segments.
// The Director .fth iterates the table and applies the render *policy* (size→
// height, hue, wedge tiling) by spawning + rotating + scaling + colouring. No
// string ever crosses to Forth; angles are revolutions (the engine-native Euler
// unit). See docs/plans/2026-06-13-filesystem-viz-on-a-flat-table-forth-policy-core-f.md.
struct FlSeg {
    int         depth;    // 0 = centre disk (cwd); 1.. = ring bands outward
    float       a0, a1;   // arc start/end, REVOLUTIONS ∈ [0,1)
    int64_t     sizeKB;   // recursive subtree size, KiB  (Forth: size→height)
    int         branchId; // depth-1 ancestor index       (Forth: branch→hue)
    std::string path;     // navigation re-root target (never crosses to Forth)
};
static std::vector<FlSeg> g_fl_segments;
static std::string  g_fl_root, g_fl_start;
static int   g_fl_maxDepth    = 3;
static int   g_fl_playerIdx   = 0;
static int   g_fl_branchCount = 0;
static bool  g_fl_pendingBuild = false;
static bool  g_fl_enterLatch = false, g_fl_backLatch = false;
static const float FL_MIN_REV    = 0.012f;  // cull arcs below ~4.3° (and stop recursing)
static const float FL_RING_WIDTH = 9.0f;    // world units per ring band (matches Blender)

// ---------------------------------------------------------------------------
// FSN Phase 3 — retrofit the tree builder to the same flat-table + Forth-policy
// split as Filelight. fsn-scan walks the tree in C (BFS + the fan/connector trig)
// and EMITS a flat numeric table; the filesys Director .fth renders it (tower
// height curve, file age→colour, wire spawn+rotate+scale). Structure (positions,
// angles — the trig) stays C; the *look* moves to Forth (hot-reloadable).
enum { FSN_KIND_TOWER = 0, FSN_KIND_FILE = 1, FSN_KIND_CONN = 2 };
struct FsnNode {
    int   kind;     // tower / file / connector
    float x, y, z;  // spawn position
    float p1;       // tower: child-count (Forth isqrt→height); file: sizeKB; conn: heading rev
    float p2;       // tower: depth; file: age-days (Forth → warm→cool); conn: length L
};
static std::vector<FsnNode> g_fsn_nodes;

static bool fsn_emit(int kind, float x, float y, float z, float p1, float p2) {
    if ((int)g_fsn_nodes.size() >= g_fsn_maxNodes) return false;
    g_fsn_nodes.push_back(FsnNode{ kind, x, y, z, p1, p2 });
    return true;
}

static float fsn_age_days(long mtime) {
    long now = (long)time(nullptr);
    long age = now - mtime; if (age < 0) age = 0;
    return (float)age / 86400.0f;
}

static int fsn_isqrt(int n) { int s = 0; while ((s + 1) * (s + 1) <= n) s++; return s; }

static int fsn_budget_left() { return g_fsn_maxNodes - (int)g_fsn_spawned.size(); }

// Room bbox guard (matches blender_filesys.py ROOM_LOCAL_BBOX, minus a margin):
// SafelyConstructTemplateObject asserts (level.cc:1692) on a spawn outside every
// room, so never hand it an out-of-room position — skip instead.
static const float FSN_X_LIM = 48.0f, FSN_Y_MAX = 53.0f, FSN_Y_MIN = -70.0f;

// Spawn template `tmpl` at (x,y,z); record it; return actor index (0 on failure).
static int fsn_spawn(int tmpl, float x, float y, float z) {
    if (!theLevel || fsn_budget_left() <= 0) return 0;
    if (x < -FSN_X_LIM || x > FSN_X_LIM || y < FSN_Y_MIN || y > FSN_Y_MAX) {
        static int warned = 0;
        if (warned++ < 3) fprintf(stderr, "FSN: skip out-of-room spawn (%.1f,%.1f)\n", x, y);
        return 0;
    }
    Vector3 pos(Scalar::FromFloat(x), Scalar::FromFloat(y), Scalar::FromFloat(z));
    Actor* a = theLevel->ConstructTemplateObject(tmpl, g_curObj, pos, Vector3::zero);
    if (!a) return 0;
    theLevel->AddObject(a, pos);
    int idx = a->GetActorIndex();
    g_fsn_spawned.push_back(idx);
    return idx;
}

// Per-axis scale via the qbert scale mailboxes (3040-3042) — same path as set-z-scale.
static void fsn_set_scale(int idx, float sx, float sy, float sz) {
    if (!g_mgr || !idx) return;
    Mailboxes& mb = g_mgr->LookupMailboxes(idx);
    mb.WriteMailbox(3040, Scalar::FromFloat(sx));
    mb.WriteMailbox(3041, Scalar::FromFloat(sy));
    mb.WriteMailbox(3042, Scalar::FromFloat(sz));
}

// Override an actor's material colour on all three faces (mailboxes 3037-3039,
// packed 0xRRGGBB) — the qbert per-cube colour path.
static void fsn_set_color(int idx, int r, int g, int b) {
    if (!g_mgr || !idx) return;
    float packed = (float)(((r & 0xFF) << 16) | ((g & 0xFF) << 8) | (b & 0xFF));
    Mailboxes& mb = g_mgr->LookupMailboxes(idx);
    mb.WriteMailbox(3037, Scalar::FromFloat(packed));   // FACE_COLOR_TOP
    mb.WriteMailbox(3038, Scalar::FromFloat(packed));   // FACE_COLOR_LIT
    mb.WriteMailbox(3039, Scalar::FromFloat(packed));   // FACE_COLOR_SHADOW
}

// Camera fly-down: ease the CamShot from the high establishing pose to the play
// pose over FSN_FLY_SECS, given the level clock t (seconds). The bungee camera
// follows the camshot. Poses must match blender_filesys.py (CAM_OFFSET high start).
static void fsn_flydown(int camIdx, float t) {
    if (!g_mgr || !camIdx) return;
    const float SECS = 2.5f;
    const float HY = -100.0f, HZ = 90.0f, PY = -70.0f, PZ = 41.0f;   // high → play
    float f = t / SECS; if (f < 0.0f) f = 0.0f; if (f > 1.0f) f = 1.0f;
    Mailboxes& mb = g_mgr->LookupMailboxes(camIdx);
    mb.WriteMailbox(3010, Scalar::FromFloat(HY + (PY - HY) * f));   // EMAILBOX_Y_POS
    mb.WriteMailbox(3011, Scalar::FromFloat(HZ + (PZ - HZ) * f));   // EMAILBOX_Z_POS
}

// FSN file colour-by-age: warm (new) → cool (old) over ~a year of mtime.
static void fsn_color_by_age(int idx, long mtime) {
    long now = (long)time(nullptr);
    long age = now - mtime; if (age < 0) age = 0;
    float t = (float)age / (365.0f * 86400.0f);   // 0 = brand new … 1 = a year+ old
    if (t > 1.0f) t = 1.0f;
    int r = (int)(255.0f * (1.0f - t) +  40.0f * t);   // 255 → 40
    int g = (int)( 90.0f * (1.0f - t) + 130.0f * t);   //  90 → 130
    int b = (int)( 40.0f * (1.0f - t) + 255.0f * t);   //  40 → 255
    fsn_set_color(idx, r, g, b);
}

// FSN connector wire: a base-pivot unit beam (local +X ∈ [0,1]) spawned at p1,
// rotated so +X aims at p2 (flat: heading only), and X-scaled to the distance.
static void fsn_spawn_connector(float x1, float y1, float z1, float x2, float y2) {
    float dx = x2 - x1, dy = y2 - y1;
    float L = std::sqrt(dx * dx + dy * dy);
    if (L < 0.01f) return;
    int idx = fsn_spawn(g_fsn_connT, x1, y1, z1);
    if (!idx) return;
    float headingRev = std::atan2(dy, dx) / (2.0f * FSN_PI);   // WF Euler C is in revolutions
    Actor* a = theLevel->getActor(idx);
    if (a) {
        a->GetWritablePhysicalAttributes().SetRotation(
            Euler(Angle::Revolution(Scalar::zero),
                  Angle::Revolution(Scalar::zero),
                  Angle::Revolution(Scalar::FromFloat(headingRev))));
    }
    fsn_set_scale(idx, L, 1.0f, 1.0f);   // stretch local +X to span the gap
}

// Recursively scan `dir` (skip hidden; lstat → never follow symlinks → loop-safe).
struct FsnEntry { std::string name, path; bool is_dir; int64_t size; long mtime; };
static void fsn_scan(const std::string& dir, std::vector<FsnEntry>& out) {
    out.clear();
    DIR* d = opendir(dir.c_str());
    if (!d) return;
    struct dirent* ent;
    while ((ent = readdir(d)) != nullptr) {
        if (ent->d_name[0] == '.') continue;                  // hidden, '.' and '..'
        std::string full = dir + "/" + ent->d_name;
        struct stat st;
        if (lstat(full.c_str(), &st) != 0) continue;          // skip on stat failure
        if (S_ISLNK(st.st_mode)) continue;                    // never follow symlinks
        FsnEntry e;
        e.name = ent->d_name; e.path = full;
        e.is_dir = S_ISDIR(st.st_mode);
        e.size   = e.is_dir ? 0 : (int64_t)st.st_size;
        e.mtime  = (long)st.st_mtime;
        out.push_back(e);
    }
    closedir(d);
}

// Files are secondary to the tree, so cap how many a node shows (the rest are
// implied) — otherwise a file-heavy dir eats the whole actor budget and the
// tower tree starves.
static const int FSN_MAX_FILES_PER_NODE = 6;

// Ring up to N of a node's files on its tower top (z=topZ), scaled by √size.
static void fsn_place_files(const std::vector<FsnEntry>& entries, float x, float y, float topZ) {
    int nf = 0; for (auto& e : entries) if (!e.is_dir) nf++;
    if (nf > FSN_MAX_FILES_PER_NODE) nf = FSN_MAX_FILES_PER_NODE;
    int fi = 0;
    for (auto& e : entries) {
        if (e.is_dir) continue;
        if (fi >= nf || fsn_budget_left() <= 0) break;
        float ang = (nf > 1) ? (2.0f * FSN_PI * (float)fi / (float)nf) : 0.0f;
        float fr  = (nf > 1) ? 0.6f : 0.0f;
        float fx = x + fr * std::cos(ang), fy = y + fr * std::sin(ang);
        int fh = fsn_isqrt((int)(e.size / 1000)); if (fh < 1) fh = 1; if (fh > 4) fh = 4;
        int file = fsn_spawn(g_fsn_fileT, fx, fy, topZ);
        if (file) { fsn_set_scale(file, 1.0f, 1.0f, (float)fh); fsn_color_by_age(file, e.mtime); }
        ++fi;
    }
}

// A queued tree node: render its tower when dequeued, wire it to its parent.
struct FsnJob { std::string path; float x, y, px, py; int depth; };

// Mark the current view's actors for removal (freed at end of frame).
static void fsn_despawn() {
    if (theLevel) {
        for (int idx : g_fsn_spawned) {
            BaseObject* o = theLevel->GetObject(idx);
            if (o) theLevel->SetPendingRemove(o);
        }
    }
    g_fsn_spawned.clear();
    g_fsn_towers.clear();
}

// Spawn the tree for g_fsn_root, BREADTH-FIRST (assumes the previous view was
// already despawned). The ROOT (CWD) gets NO tower — the player stands there;
// its files ring the standpoint and its child dirs fan across the +Y half-field
// in front of the player (camera looks from -Y). BFS spreads the node budget
// across breadth before depth, so siblings appear instead of one subtree clumping.
static int fsn_spawn_tree() {
    std::vector<FsnEntry> entries;
    fsn_scan(g_fsn_root, entries);

    // Root files: a low ring of slabs around the standpoint (radius 6), capped.
    int nf = 0; for (auto& e : entries) if (!e.is_dir) nf++;
    if (nf > 10) nf = 10;
    int fi = 0;
    for (auto& e : entries) {
        if (e.is_dir) continue;
        if (fi >= nf) break;
        float ang = (nf > 1) ? (2.0f * FSN_PI * (float)fi / (float)nf) : 0.0f;
        float fx = 6.0f * std::cos(ang), fy = 6.0f * std::sin(ang);
        int fh = fsn_isqrt((int)(e.size / 1000)); if (fh < 1) fh = 1; if (fh > 4) fh = 4;
        int file = fsn_spawn(g_fsn_fileT, fx, fy, 0.0f);
        if (file) { fsn_set_scale(file, 1.0f, 1.0f, (float)fh); fsn_color_by_age(file, e.mtime); }
        ++fi;
    }

    // Seed the BFS queue with the root's child dirs, fanned wide across +Y (15°..165°).
    std::vector<FsnJob> q;
    int nd = 0; for (auto& e : entries) if (e.is_dir) nd++;
    int ci = 0;
    for (auto& e : entries) {
        if (!e.is_dir) continue;
        float t = (nd > 1) ? ((float)ci / (float)(nd - 1)) : 0.5f;
        float a = (15.0f + 150.0f * t) * (FSN_PI / 180.0f);
        q.push_back(FsnJob{ e.path, 30.0f * std::cos(a), 30.0f * std::sin(a), 0.0f, 0.0f, 1 });
        ++ci;
    }

    // Process breadth-first: each job spawns its wire-to-parent + tower + files,
    // then enqueues its own child dirs fanned on a cone pointing away from centre.
    for (size_t qi = 0; qi < q.size(); ++qi) {
        if (fsn_budget_left() <= 1) break;             // 1 for the connector + 1 for the tower
        FsnJob job = q[qi];
        fsn_spawn_connector(job.px, job.py, 0.3f, job.x, job.y);

        std::vector<FsnEntry> sub;
        fsn_scan(job.path, sub);
        int h = fsn_isqrt((int)sub.size()); if (h < 1) h = 1; if (h > 6) h = 6;
        int tower = fsn_spawn(g_fsn_dirT, job.x, job.y, 0.0f);
        if (!tower) continue;
        fsn_set_scale(tower, 1.0f, 1.0f, (float)h);
        float topZ = 2.0f * (float)h;
        g_fsn_towers.push_back(FsnTower{ tower, job.path, job.x, job.y, topZ });
        fsn_place_files(sub, job.x, job.y, topZ);

        if (job.depth < g_fsn_maxDepth) {
            int snd = 0; for (auto& e : sub) if (e.is_dir) snd++;
            float R = (job.depth == 1) ? 16.0f : 10.0f;
            float outward = std::atan2(job.y, job.x);  // fan away from the field centre
            int si = 0;
            for (auto& e : sub) {
                if (!e.is_dir) continue;
                float frac = (snd > 1) ? ((float)si / (float)(snd - 1) - 0.5f) : 0.0f;
                float ang  = outward + (FSN_PI * 0.78f) * frac;   // ±70° cone
                q.push_back(FsnJob{ e.path, job.x + R * std::cos(ang),
                                    job.y + R * std::sin(ang), job.x, job.y, job.depth + 1 });
                ++si;
            }
        }
    }
    return (int)g_fsn_spawned.size();
}

// Initial / full rebuild in one call (used by fsn-build at startup, where nothing
// is spawned yet so there is no 2× pool peak). Navigation instead despawns one
// frame and respawns the next (fsn_navigate), so the freed slots are reusable.
static int fsn_build() {
    fsn_despawn();
    return fsn_spawn_tree();
}

// ---------------------------------------------------------------------------
// FSN Phase 3 — EMIT versions: same walk + trig as fsn_spawn_tree/place_files,
// but push flat rows instead of spawning. The filesys Director renders the rows.
// Budget is capped on the row count (nothing is spawned yet during the emit).
// Note: topZ (file-on-top Z) uses the default isqrt height so file slabs sit on
// the tower tops; the Director's tower-height word matches it by construction.
static void fsn_emit_place_files(const std::vector<FsnEntry>& entries, float x, float y, float topZ) {
    int nf = 0; for (auto& e : entries) if (!e.is_dir) nf++;
    if (nf > FSN_MAX_FILES_PER_NODE) nf = FSN_MAX_FILES_PER_NODE;
    int fi = 0;
    for (auto& e : entries) {
        if (e.is_dir) continue;
        if (fi >= nf) break;
        float ang = (nf > 1) ? (2.0f * FSN_PI * (float)fi / (float)nf) : 0.0f;
        float fr  = (nf > 1) ? 0.6f : 0.0f;
        float fx = x + fr * std::cos(ang), fy = y + fr * std::sin(ang);
        if (!fsn_emit(FSN_KIND_FILE, fx, fy, topZ, (float)(e.size / 1000), fsn_age_days(e.mtime))) break;
        ++fi;
    }
}

static int fsn_emit_tree() {
    g_fsn_nodes.clear();
    g_fsn_towers.clear();
    std::vector<FsnEntry> entries;
    fsn_scan(g_fsn_root, entries);

    // Root files: a low ring of slabs around the standpoint (radius 6), capped.
    int nf = 0; for (auto& e : entries) if (!e.is_dir) nf++;
    if (nf > 10) nf = 10;
    int fi = 0;
    for (auto& e : entries) {
        if (e.is_dir) continue;
        if (fi >= nf) break;
        float ang = (nf > 1) ? (2.0f * FSN_PI * (float)fi / (float)nf) : 0.0f;
        float fx = 6.0f * std::cos(ang), fy = 6.0f * std::sin(ang);
        fsn_emit(FSN_KIND_FILE, fx, fy, 0.0f, (float)(e.size / 1000), fsn_age_days(e.mtime));
        ++fi;
    }

    // Seed the BFS queue with the root's child dirs, fanned wide across +Y (15°..165°).
    std::vector<FsnJob> q;
    int nd = 0; for (auto& e : entries) if (e.is_dir) nd++;
    int ci = 0;
    for (auto& e : entries) {
        if (!e.is_dir) continue;
        float t = (nd > 1) ? ((float)ci / (float)(nd - 1)) : 0.5f;
        float a = (15.0f + 150.0f * t) * (FSN_PI / 180.0f);
        q.push_back(FsnJob{ e.path, 30.0f * std::cos(a), 30.0f * std::sin(a), 0.0f, 0.0f, 1 });
        ++ci;
    }

    for (size_t qi = 0; qi < q.size(); ++qi) {
        if ((int)g_fsn_nodes.size() >= g_fsn_maxNodes - 1) break;   // room for connector + tower
        FsnJob job = q[qi];

        // connector wire: base-to-base, heading + length computed in C (the trig).
        float dx = job.x - job.px, dy = job.y - job.py;
        float L = std::sqrt(dx * dx + dy * dy);
        if (L >= 0.01f) {
            float hRev = std::atan2(dy, dx) / (2.0f * FSN_PI);
            fsn_emit(FSN_KIND_CONN, job.px, job.py, 0.3f, hRev, L);
        }

        std::vector<FsnEntry> sub;
        fsn_scan(job.path, sub);
        int h = fsn_isqrt((int)sub.size()); if (h < 1) h = 1; if (h > 6) h = 6;   // topZ placement
        if (!fsn_emit(FSN_KIND_TOWER, job.x, job.y, 0.0f, (float)sub.size(), (float)job.depth)) continue;
        float topZ = 2.0f * (float)h;
        g_fsn_towers.push_back(FsnTower{ 0, job.path, job.x, job.y, topZ });
        fsn_emit_place_files(sub, job.x, job.y, topZ);

        if (job.depth < g_fsn_maxDepth) {
            int snd = 0; for (auto& e : sub) if (e.is_dir) snd++;
            float R = (job.depth == 1) ? 16.0f : 10.0f;
            float outward = std::atan2(job.y, job.x);   // fan away from the field centre
            int si = 0;
            for (auto& e : sub) {
                if (!e.is_dir) continue;
                float frac = (snd > 1) ? ((float)si / (float)(snd - 1) - 0.5f) : 0.0f;
                float ang  = outward + (FSN_PI * 0.78f) * frac;   // ±70° cone
                q.push_back(FsnJob{ e.path, job.x + R * std::cos(ang),
                                    job.y + R * std::sin(ang), job.x, job.y, job.depth + 1 });
                ++si;
            }
        }
    }
    return (int)g_fsn_nodes.size();
}

// Warp the player back to the standpoint (origin, just above the floor) — the
// centre of the freshly-built view after a descend/ascend.
static void fsn_reset_player() {
    if (!g_mgr || !g_fsn_playerIdx) return;
    Mailboxes& mb = g_mgr->LookupMailboxes(g_fsn_playerIdx);
    mb.WriteMailbox(3009, Scalar::FromFloat(0.0f));   // X_POS
    mb.WriteMailbox(3010, Scalar::FromFloat(0.0f));   // Y_POS
    mb.WriteMailbox(3011, Scalar::FromFloat(1.0f));   // Z_POS
}

// Per-frame navigation + play-area bounds (custom 10 / sys 138). Called by the
// Director every frame. Button B (bit 2) descends into the nearest dir tower
// within reach; button C (bit 4) ascends to the parent (floored at the start
// dir). The rebuild is deferred one frame to avoid a 2× actor-pool peak.
static int fsn_navigate() {
    if (!theLevel || !g_mgr || !g_fsn_playerIdx) return 0;

    // Deferred rebuild: the frame after a navigate despawn, the old actors have
    // been freed (removePendingObjects). The render lives in Forth now, so just
    // warp the player home and signal the Director to re-scan + re-render.
    if (g_fsn_pendingBuild) {
        g_fsn_pendingBuild = false;
        fsn_reset_player();
        return 1;
    }

    Actor* player = theLevel->getActor(g_fsn_playerIdx);
    if (!ValidPtr(player)) return 0;
    Vector3 p = player->currentPos();
    float px = p.X().AsFloat(), py = p.Y().AsFloat(), pz = p.Z().AsFloat();

    // Play-area bounds: clamp the player onto the floor so it can't walk off into
    // the void (which falls out of the room and trips the bungee-cam assert).
    {
        const float BX = 44.0f, BY0 = -36.0f, BY1 = 48.0f;
        bool clamp = false;
        if (px < -BX)  { px = -BX;  clamp = true; }
        if (px >  BX)  { px =  BX;  clamp = true; }
        if (py <  BY0) { py =  BY0; clamp = true; }
        if (py >  BY1) { py =  BY1; clamp = true; }
        if (pz <  0.0f){ pz =  0.5f;clamp = true; }
        if (clamp) {
            Mailboxes& mb = g_mgr->LookupMailboxes(g_fsn_playerIdx);
            mb.WriteMailbox(3009, Scalar::FromFloat(px));
            mb.WriteMailbox(3010, Scalar::FromFloat(py));
            mb.WriteMailbox(3011, Scalar::FromFloat(pz));
        }
    }

    int buttons = (int)g_mgr->LookupMailboxes(g_curObj).ReadMailbox(1909).AsFloat();  // raw joystick
    bool enterDown = (buttons & 2) != 0;   // button B
    bool backDown  = (buttons & 4) != 0;   // button C

    // Descend: on the rising edge of B, re-root into the nearest tower in reach.
    if (enterDown && !g_fsn_enterLatch) {
        g_fsn_enterLatch = true;
        int best = -1; float bestD2 = 1e18f;
        for (size_t i = 0; i < g_fsn_towers.size(); ++i) {
            float dx = g_fsn_towers[i].x - px, dy = g_fsn_towers[i].y - py;
            float d2 = dx * dx + dy * dy;
            if (d2 < bestD2) { bestD2 = d2; best = (int)i; }
        }
        const float ENTER_R2 = 8.0f * 8.0f;
        if (best >= 0 && bestD2 < ENTER_R2) {
            g_fsn_root = g_fsn_towers[best].path;
            fsn_despawn();
            g_fsn_pendingBuild = true;
        }
    }
    if (!enterDown) g_fsn_enterLatch = false;

    // Ascend: on the rising edge of C, re-root to the parent dir (not above start).
    if (backDown && !g_fsn_backLatch) {
        g_fsn_backLatch = true;
        if (g_fsn_root != g_fsn_start) {
            size_t slash = g_fsn_root.find_last_of('/');
            g_fsn_root = (slash == std::string::npos || slash == 0)
                         ? g_fsn_start : g_fsn_root.substr(0, slash);
            fsn_despawn();
            g_fsn_pendingBuild = true;
        }
    }
    if (!backDown) g_fsn_backLatch = false;
    return 0;
}

// ---------------------------------------------------------------------------
// Filelight helpers — structure only (the C side of the §6 split).

// One walk sizes the whole tree; the arcs are then laid out from memory.
// Directories down to g_fl_maxDepth become FlNodes; anything deeper only adds
// its bytes to its ancestor. statBudget caps total stat() calls so a huge tree
// can't stall a frame. When it runs out the walk stops, and what was already
// sized still lays out. (Before 2026-11-28 the root's own size walk spent the
// whole budget and every child then measured 0 bytes, so a large tree drew only
// the centre disk; the layout also re-walked each subtree at every depth.)
// Recursive byte sum under `dir`, capped at statBudget stat() calls. The
// treemap sizes each child with it (a fresh budget per directory).
static int64_t fl_subtree_bytes(const std::string& dir, int& statBudget) {
    if (statBudget <= 0) return 0;
    int64_t total = 0;
    std::vector<FsnEntry> entries;
    fsn_scan(dir, entries);                 // skips hidden / '.' '..'; lstat; no symlinks
    for (const FsnEntry& e : entries) {
        if (--statBudget <= 0) break;
        if (e.is_dir) total += fl_subtree_bytes(e.path, statBudget);
        else          total += e.size;
    }
    return total;
}

struct FlNode {
    std::string         path;
    int64_t             bytes = 0;
    std::vector<FlNode> kids;            // directories only; files fold into bytes
};

static bool g_fl_budgetHit = false;

static int64_t fl_walk(FlNode& node, int depth, int& statBudget) {
    std::vector<FsnEntry> entries;
    fsn_scan(node.path, entries);           // skips hidden / '.' '..'; lstat; no symlinks
    int64_t total = 0;
    for (const FsnEntry& e : entries) {
        if (statBudget <= 0) { g_fl_budgetHit = true; break; }
        --statBudget;
        if (!e.is_dir) { total += e.size; continue; }
        if (depth < g_fl_maxDepth) {
            node.kids.push_back(FlNode{ e.path, 0, {} });
            FlNode& kid = node.kids.back();
            kid.bytes = fl_walk(kid, depth + 1, statBudget);
            total += kid.bytes;
        } else {
            FlNode deep{ e.path, 0, {} };   // below the drawn depth: bytes only
            total += fl_walk(deep, depth + 1, statBudget);
        }
    }
    node.bytes = total;
    return total;
}

// Push the node's own row, then split its arc ∝ child subtree-bytes and recurse.
// Depth 0 = the centre disk (full [0,1) turn). Loose files fold into the node's
// size (the Filelight default: dirs fan, files don't get their own wedge).
static void fl_subdivide(FlNode& node, int depth, float a0, float a1, int branchId) {
    g_fl_segments.push_back(FlSeg{ depth, a0, a1, node.bytes / 1024, branchId, node.path });
    if (depth >= g_fl_maxDepth || (a1 - a0) < FL_MIN_REV) return;

    int64_t total = 0;
    for (const FlNode& k : node.kids) total += k.bytes;
    if (total <= 0) return;
    std::sort(node.kids.begin(), node.kids.end(),
              [](const FlNode& a, const FlNode& b) { return a.bytes > b.bytes; });  // biggest first

    float a = a0;
    for (FlNode& k : node.kids) {
        float span = (a1 - a0) * (float)((double)k.bytes / (double)total);
        if (span < FL_MIN_REV) break;       // cull the small tail (keeps the actor budget sane)
        fl_subdivide(k, depth + 1, a, a + span, depth == 0 ? g_fl_branchCount++ : branchId);
        a += span;
    }
}

// Rebuild the segment table for the current root. Returns the row count.
// WF_FL_STAT_BUDGET overrides the stat() cap (tests use a small one).
static int fl_scan() {
    g_fl_segments.clear();
    g_fl_branchCount = 0;
    g_fl_budgetHit = false;
    int statBudget = 200000;
    if (const char* env = getenv("WF_FL_STAT_BUDGET")) statBudget = atoi(env);
    FlNode root{ g_fl_root, 0, {} };
    fl_walk(root, 0, statBudget);
    fl_subdivide(root, 0, 0.0f, 1.0f, 0);
    return (int)g_fl_segments.size();
}

// Camera fly-down for the centred sunburst: high overhead → angled play pose.
static void fl_flydown(int camIdx, float t) {
    if (!g_mgr || !camIdx) return;
    const float SECS = 2.5f;
    const float HY = -55.0f, HZ = 96.0f, PY = -30.0f, PZ = 88.0f;   // high → steep top-down
    float f = t / SECS; if (f < 0.0f) f = 0.0f; if (f > 1.0f) f = 1.0f;
    Mailboxes& mb = g_mgr->LookupMailboxes(camIdx);
    mb.WriteMailbox(3010, Scalar::FromFloat(HY + (PY - HY) * f));   // EMAILBOX_Y_POS
    mb.WriteMailbox(3011, Scalar::FromFloat(HZ + (PZ - HZ) * f));   // EMAILBOX_Z_POS
}

// Per-frame navigation. The render lives in Forth, so we only flag a rebuild:
// returns 1 on the frame the Director should (re)render, else 0. Re-root despawn
// happens here in C (frame N); the deferred frame (N+1) returns 1 so Forth
// re-runs fl-scan + its tile loop into the freed slots.
static int fl_navigate() {
    if (!theLevel || !g_mgr || !g_fl_playerIdx) return 0;

    if (g_fl_pendingBuild) {                 // deferred frame: old actors freed → render now
        g_fl_pendingBuild = false;
        Mailboxes& mb = g_mgr->LookupMailboxes(g_fl_playerIdx);
        mb.WriteMailbox(3009, Scalar::FromFloat(0.0f));   // warp player back to centre
        mb.WriteMailbox(3010, Scalar::FromFloat(0.0f));
        mb.WriteMailbox(3011, Scalar::FromFloat(1.0f));
        return 1;
    }

    // Headless regression hook: WF_FL_TEST_DESCEND=1 drives a descend (~3 s, into
    // the largest depth-1 segment) then an ascend (~6 s) with no input device, so
    // the despawn→re-scan→re-render path can be smoke-tested. No effect unset.
    if (getenv("WF_FL_TEST_DESCEND")) {
        static int s_n = 0;
        ++s_n;
        if (s_n == 8) {                      // descend into the largest depth-1 segment
            for (const FlSeg& s : g_fl_segments)
                if (s.depth == 1) { g_fl_root = s.path; fsn_despawn(); g_fl_pendingBuild = true; break; }
            fprintf(stderr, "FL-TEST: descend(frame %d) → '%s'\n", s_n, g_fl_root.c_str());
            return 0;
        }
        if (s_n == 20) {                      // ascend back to the parent
            if (g_fl_root != g_fl_start) {
                size_t slash = g_fl_root.find_last_of('/');
                g_fl_root = (slash == std::string::npos || slash == 0)
                            ? g_fl_start : g_fl_root.substr(0, slash);
                fsn_despawn(); g_fl_pendingBuild = true;
            }
            fprintf(stderr, "FL-TEST: ascend(frame %d) → '%s'\n", s_n, g_fl_root.c_str());
            return 0;
        }
    }

    Actor* player = theLevel->getActor(g_fl_playerIdx);
    if (!ValidPtr(player)) return 0;
    Vector3 p = player->currentPos();
    float px = p.X().AsFloat(), py = p.Y().AsFloat(), pz = p.Z().AsFloat();

    // Disk play-bounds: clamp r ≤ outer ring radius so the astronaut stays on the relief.
    float r = std::sqrt(px * px + py * py);
    float rMax = (float)(g_fl_maxDepth + 1) * FL_RING_WIDTH - 1.0f;
    bool clamp = false;
    if (r > rMax)   { float s = rMax / r; px *= s; py *= s; clamp = true; }
    if (pz < 0.0f)  { pz = 0.5f; clamp = true; }
    if (clamp) {
        Mailboxes& mb = g_mgr->LookupMailboxes(g_fl_playerIdx);
        mb.WriteMailbox(3009, Scalar::FromFloat(px));
        mb.WriteMailbox(3010, Scalar::FromFloat(py));
        mb.WriteMailbox(3011, Scalar::FromFloat(pz));
    }

    int buttons = (int)g_mgr->LookupMailboxes(g_curObj).ReadMailbox(1909).AsFloat();
    bool enterDown = (buttons & 2) != 0;   // button B — zoom into the wedge under foot
    bool backDown  = (buttons & 4) != 0;   // button C — ascend

    // Descend: must be standing out on the rings (r ≥ one band), then the polar
    // angle picks the depth-1 segment to re-root into.
    if (enterDown && !g_fl_enterLatch) {
        g_fl_enterLatch = true;
        if (r >= FL_RING_WIDTH) {
            float th = std::atan2(py, px) / (2.0f * FSN_PI);   // revolutions
            if (th < 0.0f) th += 1.0f;
            for (const FlSeg& s : g_fl_segments) {
                if (s.depth != 1) continue;
                if (th >= s.a0 && th < s.a1) {
                    g_fl_root = s.path;
                    fsn_despawn();
                    g_fl_pendingBuild = true;
                    break;
                }
            }
        }
    }
    if (!enterDown) g_fl_enterLatch = false;

    // Ascend: re-root to the parent dir (not above the start dir).
    if (backDown && !g_fl_backLatch) {
        g_fl_backLatch = true;
        if (g_fl_root != g_fl_start) {
            size_t slash = g_fl_root.find_last_of('/');
            g_fl_root = (slash == std::string::npos || slash == 0)
                        ? g_fl_start : g_fl_root.substr(0, slash);
            fsn_despawn();
            g_fl_pendingBuild = true;
        }
    }
    if (!backDown) g_fl_backLatch = false;
    return 0;
}

// ---------------------------------------------------------------------------
// KDirStat treemap — flat squarified disk-usage map (custom 32-40 / sys 160-168).
//
// Pure arithmetic, NO trig: C runs the squarified-treemap layout (Bruls et al.)
// and classifies file extensions into type ids, EMITTING a flat table of
// axis-aligned cells `{x,y,w,h,type,depth}`. The Director .fth spawns a unit box
// per cell scaled (w,h,slab) and coloured by type (the policy). Strings stay in
// C — only the numeric type id crosses to Forth.
struct TmCell { float x, y, w, h; int type, depth; };
struct TmItem { std::string path; int64_t size; bool is_dir; int type; };
static std::vector<TmCell> g_tm_cells;
static std::string g_tm_root;
static int   g_tm_maxDepth = 5;
static const float TM_X0 = -34.0f, TM_Y0 = -34.0f, TM_X1 = 34.0f, TM_Y1 = 34.0f;
// The root rect is ~4624 sq units; the cull thresholds bound the cell count so
// the whole rect fills within the spawn budget (DEPTH-FIRST layout would
// otherwise let the first huge subtree eat it all). ~4624/3.5 ≈ 1320 cells.
static const float TM_MIN_AREA  = 1.5f;   // stop recursing into dirs below this (aggregate)
static const float TM_MIN_LEAF  = 0.4f;   // skip leaf cells below this (invisible slivers)
static const float TM_INSET     = 0.14f;  // dir-region inset per nesting level → gridline gaps

// extension → type id (Director maps id → colour): 0 dir/other, 1 source,
// 2 image, 3 video, 4 audio, 5 archive, 6 docs/data, 7 binary.
static int tm_classify(const std::string& name, bool is_dir) {
    if (is_dir) return 0;
    size_t dot = name.find_last_of('.');
    if (dot == std::string::npos || dot == 0 || dot + 1 >= name.size()) return 7;
    std::string e = name.substr(dot + 1);
    for (char& c : e) c = (char)tolower((unsigned char)c);
    auto in = [&](std::initializer_list<const char*> xs) {
        for (const char* x : xs) if (e == x) return true;
        return false;
    };
    if (in({"c","cc","cpp","cxx","h","hpp","hp","hpi","py","rs","js","ts","java",
            "go","sh","lua","fth","pl","rb","oas","mac","lc","s","scm"})) return 1;
    if (in({"png","jpg","jpeg","gif","bmp","tga","svg","webp","ico","ppm"}))  return 2;
    if (in({"mp4","mov","avi","mkv","webm","m4v"}))                            return 3;
    if (in({"mp3","wav","ogg","flac","aac","m4a"}))                           return 4;
    if (in({"zip","tar","gz","bz2","xz","7z","rar","tgz","zst"}))             return 5;
    if (in({"md","txt","json","html","htm","xml","yaml","yml","toml","pdf",
            "csv","cfg","ini","def","log"}))                                  return 6;
    if (in({"o","so","a","exe","bin","iff","lvl","lev","obj","dll","dylib","wasm"})) return 7;
    return 0;
}

static void tm_emit_leaf(float x, float y, float w, float h, int type, int depth) {
    const float g = 0.08f;                        // per-leaf gap (file gridlines)
    float ix = x + g, iy = y + g, iw = w - 2.0f * g, ih = h - 2.0f * g;
    if (iw <= 0.05f || ih <= 0.05f) return;
    if (iw * ih < TM_MIN_LEAF) return;            // skip invisible slivers (KDirStat hides tiny files)
    if ((int)g_tm_cells.size() >= g_fsn_maxNodes) return;
    g_tm_cells.push_back(TmCell{ ix, iy, iw, ih, type, depth });
}

static void tm_layout(const std::string& path, float x, float y, float w, float h, int depth);

// Place one item into its sub-rect: recurse into a (big enough) dir, else leaf.
static void tm_place_item(const TmItem& it, float x, float y, float w, float h, int depth) {
    const float m = TM_INSET;
    bool canRecurse = it.is_dir && depth < g_tm_maxDepth && (w * h) >= TM_MIN_AREA
                      && (w - 2.0f * m) > 1.0f && (h - 2.0f * m) > 1.0f;
    if (canRecurse)
        tm_layout(it.path, x + m, y + m, w - 2.0f * m, h - 2.0f * m, depth + 1);
    else
        tm_emit_leaf(x, y, w, h, it.type, depth);
}

// Worst aspect ratio of a row (Bruls closed form): areas rowMax/rowMin, sum, side.
static float tm_worst(float rowSum, float rowMax, float rowMin, float side) {
    if (rowSum <= 0.0f || side <= 0.0f) return 1e18f;
    float s2 = rowSum * rowSum, w2 = side * side;
    float a = (w2 * rowMax) / s2;
    float b = s2 / (w2 * rowMin);
    return a > b ? a : b;
}

// Squarified layout of `items` (sorted desc) into rect (x,y,w,h); total = Σ sizes.
static void tm_squarify(const std::vector<TmItem>& items, int64_t total,
                        float x, float y, float w, float h, int depth) {
    if (items.empty() || total <= 0) return;
    double areaScale = (double)w * (double)h / (double)total;   // bytes → sq units
    std::vector<float> area(items.size());
    for (size_t k = 0; k < items.size(); ++k)
        area[k] = (float)((double)items[k].size * areaScale);

    float rx = x, ry = y, rw = w, rh = h;       // remaining rect
    size_t i = 0;
    while (i < items.size()) {
        if ((int)g_tm_cells.size() >= g_fsn_maxNodes) break;
        float side = (rw < rh) ? rw : rh;
        // grow a row [i..j) while the worst aspect ratio keeps improving
        float rowSum = 0.0f, rowMax = 0.0f, rowMin = 1e18f, best = 1e18f;
        size_t j = i;
        while (j < items.size()) {
            float a = area[j];
            float nSum = rowSum + a;
            float nMax = a > rowMax ? a : rowMax;
            float nMin = a < rowMin ? a : rowMin;
            float wst  = tm_worst(nSum, nMax, nMin, side);
            if (j > i && wst > best) break;     // adding j worsens → close the row
            rowSum = nSum; rowMax = nMax; rowMin = nMin; best = wst; ++j;
        }
        float thick = (side > 0.0f) ? rowSum / side : 0.0f;
        if (rw < rh) {                          // horizontal band along the bottom
            float cx = rx;
            for (size_t k = i; k < j; ++k) {
                float cw = (thick > 0.0f) ? area[k] / thick : 0.0f;
                tm_place_item(items[k], cx, ry, cw, thick, depth);
                cx += cw;
            }
            ry += thick; rh -= thick;
        } else {                                // vertical band along the left
            float cy = ry;
            for (size_t k = i; k < j; ++k) {
                float ch = (thick > 0.0f) ? area[k] / thick : 0.0f;
                tm_place_item(items[k], rx, cy, thick, ch, depth);
                cy += ch;
            }
            rx += thick; rw -= thick;
        }
        i = j;
    }
}

// Lay out a directory's children into its rect (recursively via tm_place_item).
static void tm_layout(const std::string& path, float x, float y, float w, float h, int depth) {
    if ((int)g_tm_cells.size() >= g_fsn_maxNodes) return;
    std::vector<FsnEntry> entries;
    fsn_scan(path, entries);
    std::vector<TmItem> items;
    int64_t total = 0;
    int statBudget = 200000;
    for (const FsnEntry& e : entries) {
        int64_t sz = e.is_dir ? fl_subtree_bytes(e.path, statBudget) : e.size;
        if (sz <= 0) sz = 1;                    // give empties a sliver so they can appear
        items.push_back(TmItem{ e.path, sz, e.is_dir, tm_classify(e.name, e.is_dir) });
        total += sz;
    }
    if (items.empty() || total <= 0) {          // empty dir → one grey leaf cell
        tm_emit_leaf(x, y, w, h, 0, depth);
        return;
    }
    std::sort(items.begin(), items.end(),
              [](const TmItem& a, const TmItem& b) { return a.size > b.size; });
    tm_squarify(items, total, x, y, w, h, depth);
}

static int tm_scan() {
    g_tm_cells.clear();
    tm_layout(g_tm_root, TM_X0, TM_Y0, TM_X1 - TM_X0, TM_Y1 - TM_Y0, 0);
    return (int)g_tm_cells.size();
}

// Cache: src pointer → compiled word name.
// Scripts are compiled once on first call; subsequent calls just invoke the word.
static std::unordered_map<const char*, std::string> g_scriptCache;

// Debug-bridge per-actor script overrides: actor_idx → compiled word name.
// Populated by ReloadActorScript; consulted by RunScript before the
// src-pointer cache. zForth's dict is append-only, so reloads accumulate
// orphaned definitions in the global dict — restart the engine after
// ~100 reloads (ZF_DICT_SIZE = 128 KB).
static std::unordered_map<int, std::string> g_actorOverride;
static int g_reloadCounter = 0;

// Map zForth result codes to printable strings for error replies.
static const char* zf_result_str(zf_result r)
{
    switch (r) {
        case ZF_OK:                       return "ok";
        case ZF_ABORT_INTERNAL_ERROR:     return "internal_error";
        case ZF_ABORT_OUTSIDE_MEM:        return "outside_mem";
        case ZF_ABORT_DSTACK_UNDERRUN:    return "dstack_underrun";
        case ZF_ABORT_DSTACK_OVERRUN:     return "dstack_overrun";
        case ZF_ABORT_RSTACK_UNDERRUN:    return "rstack_underrun";
        case ZF_ABORT_RSTACK_OVERRUN:     return "rstack_overrun";
        case ZF_ABORT_NOT_A_WORD:         return "not_a_word";
        case ZF_ABORT_COMPILE_ONLY_WORD:  return "compile_only_word";
        case ZF_ABORT_INVALID_SIZE:       return "invalid_size";
        case ZF_ABORT_DIVISION_BY_ZERO:   return "division_by_zero";
        case ZF_ABORT_INVALID_USERVAR:    return "invalid_uservar";
        case ZF_ABORT_EXTERNAL:           return "external";
        default:                          return "unknown";
    }
}

// ---------------------------------------------------------------------------
// Required zForth host callbacks

// System call dispatcher.
// Standard syscalls (EMIT, PRINT, TELL) route to stderr.
// WF custom syscalls (ZF_SYSCALL_USER+0/+1) implement the mailbox bridge.
zf_input_state zf_host_sys(zf_ctx* ctx, zf_syscall_id id, const char* /*last_word*/)
{
    switch (id) {
        case ZF_SYSCALL_EMIT: {
            char c = (char)zf_pop(ctx);
            fputc(c, stderr);
            break;
        }
        case ZF_SYSCALL_PRINT: {
            zf_cell v = zf_pop(ctx);
            fprintf(stderr, ZF_CELL_FMT " ", v);
            break;
        }
        case ZF_SYSCALL_TELL: {
            // TELL: ( addr len -- ) print string from dict
            zf_cell len  = zf_pop(ctx);
            zf_cell addr = zf_pop(ctx);
            // Access dict memory via dump to avoid internal struct coupling.
            // For WF builds this is only used by Forth's own I/O words, not
            // by game scripts, so a simple fprintf is fine.
            (void)len; (void)addr;
            break;
        }
        default: {
            // Custom WF syscalls
            int custom = (int)id - (int)ZF_SYSCALL_USER;
            if (custom == 0) {
                // read-mailbox ( idx -- val )
                const auto t0 = g_profOn ? std::chrono::steady_clock::now() : std::chrono::steady_clock::time_point();
                int idx = (int)zf_pop(ctx);
                if (g_mgr) {
                    Mailboxes& mb = g_mgr->LookupMailboxes(g_curObj);
                    float v = mb.ReadMailbox(idx).AsFloat();
                    zf_push(ctx, (zf_cell)v);
                } else {
                    zf_push(ctx, (zf_cell)0.0f);
                }
                if (g_profOn) { g_profMbCalls++; g_profMbMs += std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count(); }
            } else if (custom == 1) {
                // write-mailbox ( val idx -- )
                const auto t0 = g_profOn ? std::chrono::steady_clock::now() : std::chrono::steady_clock::time_point();
                int   idx = (int)zf_pop(ctx);
                float val = (float)zf_pop(ctx);
                if (g_mgr) {
                    Mailboxes& mb = g_mgr->LookupMailboxes(g_curObj);
                    mb.WriteMailbox(idx, Scalar::FromFloat(val));
                }
                if (g_profOn) { g_profMbCalls++; g_profMbMs += std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count(); }
            } else if (custom == 2) {
                // write-actor-mailbox ( val idx actor_idx -- )
                wf_profile::count(4);
                // Writes mailbox `idx` on the actor identified by `actor_idx`,
                // not the currently-running actor. Needed for the qbert
                // director to set per-cube material color overrides
                // (LOCAL_SYSTEM mailboxes 3037..3039) — a normal write-mailbox
                // would target the director's own override, not the cube's.
                int   actorIdx = (int)zf_pop(ctx);
                int   idx      = (int)zf_pop(ctx);
                float val      = (float)zf_pop(ctx);
                if (g_mgr) {
                    Mailboxes& mb = g_mgr->LookupMailboxes(actorIdx);
                    mb.WriteMailbox(idx, Scalar::FromFloat(val));
                }
            } else if (custom == 24) {
                // read-actor-mailbox ( idx actor_idx -- val )
                // Symmetric partner of write-actor-mailbox (custom 2): read
                // mailbox `idx` on the actor identified by `actor_idx`, not the
                // running actor — cross-actor observation (e.g. a Director
                // reading another actor's X_POS without the push-to-global hack).
                // id is 24 because custom 3-23 are already claimed (FSN, etc.).
                int   actorIdx = (int)zf_pop(ctx);
                int   idx      = (int)zf_pop(ctx);
                float v = 0.0f;
                if (g_mgr) {
                    Mailboxes& mb = g_mgr->LookupMailboxes(actorIdx);
                    v = mb.ReadMailbox(idx).AsFloat();
                }
                zf_push(ctx, (zf_cell)v);
            } else if (custom == 25) {
                // random ( -- n ); clock-seeded on Init, deterministic after
                // an explicit seed-random call for reproducible level tests.
                zf_push(ctx, (zf_cell)ScriptRandom());
            } else if (custom == 26) {
                // seed-random ( seed -- )
                SeedScriptRandom((uint32_t)zf_pop(ctx));
            } else if (custom == 3) {
                // cwd-scan ( -- n )
                // Scan CWD, populate g_cwd_entries (skipping . and ..), push count.
                g_cwd_entries.clear();
                DIR* d = opendir(".");
                if (d) {
                    struct dirent* ent;
                    while ((ent = readdir(d)) != nullptr) {
                        if (ent->d_name[0] == '.') continue;
                        struct stat st;
                        if (stat(ent->d_name, &st) != 0) continue;
                        CwdEntry ce;
                        ce.name   = ent->d_name;
                        ce.is_dir = S_ISDIR(st.st_mode);
                        ce.size   = ce.is_dir ? 0 : (int64_t)st.st_size;
                        g_cwd_entries.push_back(ce);
                    }
                    closedir(d);
                }
                zf_push(ctx, (zf_cell)(float)g_cwd_entries.size());
            } else if (custom == 4) {
                // cwd-is-dir ( i -- bool )
                int i = (int)zf_pop(ctx);
                bool is_dir = (i >= 0 && i < (int)g_cwd_entries.size())
                              ? g_cwd_entries[i].is_dir : false;
                zf_push(ctx, (zf_cell)(is_dir ? 1.0f : 0.0f));
            } else if (custom == 5) {
                // cwd-file-size ( i -- bytes )
                int i = (int)zf_pop(ctx);
                float sz = (i >= 0 && i < (int)g_cwd_entries.size())
                           ? (float)g_cwd_entries[i].size : 0.0f;
                zf_push(ctx, (zf_cell)sz);
            } else if (custom == 6) {
                // cwd-dir-count ( i -- n )
                // Count non-hidden entries in subdir g_cwd_entries[i].name.
                int i = (int)zf_pop(ctx);
                int count = 0;
                if (i >= 0 && i < (int)g_cwd_entries.size() && g_cwd_entries[i].is_dir) {
                    DIR* d = opendir(g_cwd_entries[i].name.c_str());
                    if (d) {
                        struct dirent* ent;
                        while ((ent = readdir(d)) != nullptr)
                            if (ent->d_name[0] != '.') ++count;
                        closedir(d);
                    }
                }
                zf_push(ctx, (zf_cell)(float)count);
            } else if (custom == 7) {
                // spawn-template ( x y z tmpl -- actor )
                // Pop tmpl index and position; spawn via Level::ConstructTemplateObject;
                // push the new actor's index.
                int   tmpl = (int)zf_pop(ctx);
                float z    = (float)zf_pop(ctx);
                float y    = (float)zf_pop(ctx);
                float x    = (float)zf_pop(ctx);
                int   idx  = 0;
                if (theLevel) {
                    Vector3 pos(Scalar::FromFloat(x), Scalar::FromFloat(y), Scalar::FromFloat(z));
                    Actor* a = theLevel->ConstructTemplateObject(tmpl, g_curObj, pos, Vector3::zero);
                    if (a) {
                        theLevel->AddObject(a, pos);
                        idx = a->GetActorIndex();
                    }
                }
                zf_push(ctx, (zf_cell)(float)idx);
            } else if (custom == 8) {
                // fsn-config ( dirT fileT connT maxDepth maxNodes playerIdx -- )
                g_fsn_playerIdx = (int)zf_pop(ctx);
                g_fsn_maxNodes  = (int)zf_pop(ctx);
                g_fsn_maxDepth  = (int)zf_pop(ctx);
                g_fsn_connT     = (int)zf_pop(ctx);
                g_fsn_fileT     = (int)zf_pop(ctx);
                g_fsn_dirT      = (int)zf_pop(ctx);
                g_fsn_root = g_fsn_start = ".";
                g_fsn_enterLatch = g_fsn_backLatch = false;
            } else if (custom == 9) {
                // fsn-build ( -- nodeCount )
                int n = fsn_build();
                fprintf(stderr, "FSN: built '%s' — %d actors (%d towers)\n",
                        g_fsn_root.c_str(), n, (int)g_fsn_towers.size());
                zf_push(ctx, (zf_cell)(float)n);
            } else if (custom == 10) {
                // fsn-navigate ( -- rebuild? ) — play-area bounds + proximity descend / ascend.
                zf_push(ctx, (zf_cell)(float)fsn_navigate());
            } else if (custom == 11) {
                // fsn-flydown ( t camIdx -- ) — ease the camshot high→play over the clock t.
                int camIdx = (int)zf_pop(ctx);
                float t    = (float)zf_pop(ctx);
                fsn_flydown(camIdx, t);
            } else if (custom == 12) {
                // fl-config ( maxDepth maxNodes playerIdx -- )
                g_fl_playerIdx = (int)zf_pop(ctx);
                g_fsn_maxNodes = (int)zf_pop(ctx);   // shared spawn budget (fsn_spawn/fsn_budget_left)
                g_fl_maxDepth  = (int)zf_pop(ctx);
                g_fl_root = g_fl_start = ".";
                g_fl_branchCount = 0;
                g_fl_pendingBuild = false;
                g_fl_enterLatch = g_fl_backLatch = false;
            } else if (custom == 13) {
                // fl-scan ( -- nSegments ) — rebuild the flat segment table for the root.
                int n = fl_scan();
                fprintf(stderr, "FL: scanned '%s' — %d segments%s\n", g_fl_root.c_str(), n,
                        g_fl_budgetHit ? " (stat budget spent: partial)" : "");
                zf_push(ctx, (zf_cell)(float)n);
            } else if (custom == 14) {
                // seg-depth ( i -- d )
                int i = (int)zf_pop(ctx);
                zf_push(ctx, (zf_cell)(float)((i >= 0 && i < (int)g_fl_segments.size())
                                              ? g_fl_segments[i].depth : 0));
            } else if (custom == 15) {
                // seg-a0 ( i -- rev )
                int i = (int)zf_pop(ctx);
                zf_push(ctx, (zf_cell)((i >= 0 && i < (int)g_fl_segments.size())
                                       ? g_fl_segments[i].a0 : 0.0f));
            } else if (custom == 16) {
                // seg-a1 ( i -- rev )
                int i = (int)zf_pop(ctx);
                zf_push(ctx, (zf_cell)((i >= 0 && i < (int)g_fl_segments.size())
                                       ? g_fl_segments[i].a1 : 0.0f));
            } else if (custom == 17) {
                // seg-size ( i -- kb )
                int i = (int)zf_pop(ctx);
                zf_push(ctx, (zf_cell)(float)((i >= 0 && i < (int)g_fl_segments.size())
                                              ? g_fl_segments[i].sizeKB : 0));
            } else if (custom == 18) {
                // seg-branch ( i -- branchId )
                int i = (int)zf_pop(ctx);
                zf_push(ctx, (zf_cell)(float)((i >= 0 && i < (int)g_fl_segments.size())
                                              ? g_fl_segments[i].branchId : 0));
            } else if (custom == 19) {
                // set-rotation ( actor revs -- ) — Euler heading about Z (revolutions).
                float rev = (float)zf_pop(ctx);
                int   idx = (int)zf_pop(ctx);
                if (theLevel) {
                    Actor* a = theLevel->getActor(idx);
                    if (a) a->GetWritablePhysicalAttributes().SetRotation(
                        Euler(Angle::Revolution(Scalar::zero),
                              Angle::Revolution(Scalar::zero),
                              Angle::Revolution(Scalar::FromFloat(rev))));
                }
            } else if (custom == 20) {
                // fl-navigate ( -- rebuild? )
                zf_push(ctx, (zf_cell)(float)fl_navigate());
            } else if (custom == 21) {
                // fl-flydown ( t camIdx -- )
                int camIdx = (int)zf_pop(ctx);
                float t    = (float)zf_pop(ctx);
                fl_flydown(camIdx, t);
            } else if (custom == 22) {
                // hsv>rgb ( h s v -- 0xRRGGBB ) — math primitive (like isqrt); the
                // *which* hue/sat/val is the Director's colour policy. h,s,v ∈ [0,1].
                float v = (float)zf_pop(ctx);
                float s = (float)zf_pop(ctx);
                float h = (float)zf_pop(ctx);
                if (s < 0.0f) s = 0.0f; if (s > 1.0f) s = 1.0f;
                if (v < 0.0f) v = 0.0f; if (v > 1.0f) v = 1.0f;
                h -= std::floor(h); if (h < 0.0f) h += 1.0f;
                float hh = h * 6.0f;
                int   i  = (int)hh;
                float f  = hh - (float)i;
                float p  = v * (1.0f - s);
                float q  = v * (1.0f - s * f);
                float tt = v * (1.0f - s * (1.0f - f));
                float r, g, b;
                switch (i % 6) {
                    case 0:  r=v;  g=tt; b=p;  break;
                    case 1:  r=q;  g=v;  b=p;  break;
                    case 2:  r=p;  g=v;  b=tt; break;
                    case 3:  r=p;  g=q;  b=v;  break;
                    case 4:  r=tt; g=p;  b=v;  break;
                    default: r=v;  g=p;  b=q;  break;
                }
                int ri = (int)(r * 255.0f + 0.5f);
                int gi = (int)(g * 255.0f + 0.5f);
                int bi = (int)(b * 255.0f + 0.5f);
                int packed = ((ri & 0xFF) << 16) | ((gi & 0xFF) << 8) | (bi & 0xFF);
                zf_push(ctx, (zf_cell)(float)packed);
            } else if (custom == 23) {
                // fsn-scan ( -- nNodes ) — rebuild the FSN tree's flat render table.
                int n = fsn_emit_tree();
                fprintf(stderr, "FSN: emitted '%s' — %d nodes (%d towers)\n",
                        g_fsn_root.c_str(), n, (int)g_fsn_towers.size());
                zf_push(ctx, (zf_cell)(float)n);
            } else if (custom >= 57 && custom <= 62) {
                // node-kind/x/y/z/p1/p2 ( i -- v ) — index accessors into the table.
                // Custom 57-62: they were 24-29 until 2026-11-27, but read-actor-mailbox (24,
                // 484b035fa) and random / seed-random (25/26, ef45ca330) took those ids and,
                // tested first above, shadowed node-kind/x/y (filesys drew no towers).
                int i = (int)zf_pop(ctx);
                float v = 0.0f;
                if (i >= 0 && i < (int)g_fsn_nodes.size()) {
                    const FsnNode& nd = g_fsn_nodes[i];
                    switch (custom) {
                        case 57: v = (float)nd.kind; break;
                        case 58: v = nd.x;  break;
                        case 59: v = nd.y;  break;
                        case 60: v = nd.z;  break;
                        case 61: v = nd.p1; break;
                        default: v = nd.p2; break;   // 62
                    }
                }
                zf_push(ctx, (zf_cell)v);
            } else if (custom == 30) {
                // node-count ( -- n )
                zf_push(ctx, (zf_cell)(float)(int)g_fsn_nodes.size());
            } else if (custom == 31) {
                // pack-rgb ( r g b -- 0xRRGGBB ) — floor+clamp 3 channels, pack. The
                // colour *ramp* (which r,g,b) is the Director's policy; this is the prim.
                int b = (int)zf_pop(ctx); if (b < 0) b = 0; if (b > 255) b = 255;
                int g = (int)zf_pop(ctx); if (g < 0) g = 0; if (g > 255) g = 255;
                int r = (int)zf_pop(ctx); if (r < 0) r = 0; if (r > 255) r = 255;
                zf_push(ctx, (zf_cell)(float)(((r & 0xFF) << 16) | ((g & 0xFF) << 8) | (b & 0xFF)));
            } else if (custom == 32) {
                // tm-config ( maxDepth maxNodes -- )
                g_fsn_maxNodes = (int)zf_pop(ctx);   // shared spawn budget
                g_tm_maxDepth  = (int)zf_pop(ctx);
                g_tm_root = ".";
                if (const char* envRoot = std::getenv("WF_TM_ROOT")) {
                    g_tm_root = envRoot;
                }
            } else if (custom == 33) {
                // tm-scan ( -- nCells ) — run the squarified layout, fill the table.
                int n = tm_scan();
                fprintf(stderr, "TM: laid out '%s' — %d cells\n", g_tm_root.c_str(), n);
                zf_push(ctx, (zf_cell)(float)n);
            } else if (custom >= 34 && custom <= 39) {
                // tm-x/y/w/h/type/depth ( i -- v )
                int i = (int)zf_pop(ctx);
                float v = 0.0f;
                if (i >= 0 && i < (int)g_tm_cells.size()) {
                    const TmCell& c = g_tm_cells[i];
                    switch (custom) {
                        case 34: v = c.x; break;
                        case 35: v = c.y; break;
                        case 36: v = c.w; break;
                        case 37: v = c.h; break;
                        case 38: v = (float)c.type;  break;
                        default: v = (float)c.depth; break;   // 39
                    }
                }
                zf_push(ctx, (zf_cell)v);
            } else if (custom == 40) {
                // tm-count ( -- n )
                zf_push(ctx, (zf_cell)(float)(int)g_tm_cells.size());
            } else if (custom == 41 || custom == 42) {
                int section=(int)zf_pop(ctx);
                if(custom==41) wf_profile::begin(section); else wf_profile::end(section);
            } else if (custom == 43) {
                int actor=(int)zf_pop(ctx);
                float amplitude=(float)zf_pop(ctx), phase=(float)zf_pop(ctx);
                if(theLevel && actor>0 && actor<theLevel->GetMaxObjectIndex()) {
                    BaseObject* object=theLevel->GetObject(actor);
                    if(object && IsActor(object)) {
                        wf_profile::Scope animationProfile(wf_profile::Animation);
                        wf_profile::count(5);
                        const float channels[]={phase,amplitude};
                        static_cast<Actor*>(object)->GetRenderActor().Deform(DeformKind::Fish,channels,2);
                    }
                }
            } else if (custom == 44) {
                // fin-deform ( phase amplitude sweep spread actor -- ): solid UV-weighted membrane.
                const int actor=(int)zf_pop(ctx);
                const float spread=(float)zf_pop(ctx),sweep=(float)zf_pop(ctx),amplitude=(float)zf_pop(ctx),phase=(float)zf_pop(ctx);
                if(theLevel && actor>0 && actor<theLevel->GetMaxObjectIndex()) {
                    BaseObject* object=theLevel->GetObject(actor);
                    if(object && IsActor(object)) {
                        wf_profile::Scope animationProfile(wf_profile::Animation);
                        wf_profile::count(5);
                        const float channels[]={phase,amplitude,sweep,spread};
                        static_cast<Actor*>(object)->GetRenderActor().Deform(DeformKind::Fin,channels,4);
                    }
                }
            } else if (custom == 45) {
                // swim-deform ( phase amplitude bend fin-phase fin-amplitude min-x max-x actor -- )
                const int actor=(int)zf_pop(ctx);
                const float maxX=(float)zf_pop(ctx),minX=(float)zf_pop(ctx);
                const float finAmplitude=(float)zf_pop(ctx),finPhase=(float)zf_pop(ctx);
                const float bend=(float)zf_pop(ctx),amplitude=(float)zf_pop(ctx),phase=(float)zf_pop(ctx);
                if(theLevel && actor>0 && actor<theLevel->GetMaxObjectIndex()) {
                    BaseObject* object=theLevel->GetObject(actor);
                    if(object && IsActor(object)) {
                        wf_profile::Scope animationProfile(wf_profile::Animation);
                        wf_profile::count(5);
                        const float channels[]={phase,amplitude,bend,finPhase,finAmplitude,minX,maxX};
                        static_cast<Actor*>(object)->GetRenderActor().Deform(DeformKind::Swim,channels,7);
                    }
                }
            } else if (custom == 46) {
                // jelly-deform ( contraction phase pitch-lag roll-lag actor -- )
                const int actor=(int)zf_pop(ctx);
                const float rollLag=(float)zf_pop(ctx),pitchLag=(float)zf_pop(ctx);
                const float phase=(float)zf_pop(ctx),contraction=(float)zf_pop(ctx);
                if(theLevel && actor>0 && actor<theLevel->GetMaxObjectIndex()) {
                    BaseObject* object=theLevel->GetObject(actor);
                    if(object && IsActor(object)) {
                        wf_profile::Scope animationProfile(wf_profile::Animation);
                        wf_profile::count(5);
                        const float channels[]={contraction,phase,pitchLag,rollLag};
                        static_cast<Actor*>(object)->GetRenderActor().Deform(DeformKind::Jelly,channels,4);
                    }
                }
            } else if(custom==47) {
                int actor=int(zf_pop(ctx)),chunk=int(zf_pop(ctx));
                if(chunk==0)planted::enter();
                if(chunk>=0&&chunk<8)planted::state().actors[chunk]=actor;
            } else if(custom==48) {
                float phase=float(zf_pop(ctx)),dt=float(zf_pop(ctx));
                auto& s=planted::state();planted::tick(dt,phase);
                if(theLevel&&s.active)for(int i=0;i<8;i++){
                    int actor=s.actors[i];if(actor<=0||actor>=theLevel->GetMaxObjectIndex())continue;
                    BaseObject* obj=theLevel->GetObject(actor);if(obj&&IsActor(obj)){
                        wf_profile::Scope p(wf_profile::Animation);
                        static_cast<Actor*>(obj)->GetRenderActor().SetPlantGeometry(s.chunks[i],s.age,s.water,s.geometryGeneration,s.sway,unsigned(i)==s.topologySlot,s.textures);
                    }
                }
                s.topologySlot=(s.topologySlot+1)%8;
            } else if(custom==49) {
                const int actor=int(zf_pop(ctx));
                const float light=float(zf_pop(ctx)),dark=float(zf_pop(ctx));
                const float gape=float(zf_pop(ctx)),turn=float(zf_pop(ctx)),drive=float(zf_pop(ctx)),phase=float(zf_pop(ctx));
                if(std::isfinite(dark)&&std::isfinite(light)&&dark>=0&&dark<=16777215&&light>=0&&light<=16777215&&
                    theLevel&&actor>0&&actor<theLevel->GetMaxObjectIndex()) {
                    BaseObject* object=theLevel->GetObject(actor);
                    if(object&&IsActor(object)) {
                        wf_profile::Scope profile(wf_profile::Animation);wf_profile::count(5);
                        const float channels[]={phase,drive,turn,gape,float(unsigned(dark)),float(unsigned(light))};
                        static_cast<Actor*>(object)->GetRenderActor().Deform(DeformKind::Lion,channels,6);
                    }
                }
            } else if(custom>=50 && custom<=52) {
                // Generic instance-property reads, never plant-specific state.
                int position=custom==52?int(zf_pop(ctx)):0;
                int field=int(zf_pop(ctx)),actor=int(zf_pop(ctx));
                auto* registry=wfprops::activeRegistry();
                auto* object=registry?registry->object(actor):nullptr;
                const wfprops::Field* descriptor=object?object->field(field):nullptr;
                std::string readValue;
                const std::string* value=object&&object->readValue(field,readValue)?&readValue:nullptr;
                bool valid=theLevel && actor>0 && actor<theLevel->GetMaxObjectIndex() && theLevel->GetObject(actor) && descriptor && value;
                if(custom==50) {
                    double number=0;
                    if(valid && descriptor->kind<3){number=std::strtod(value->c_str(),nullptr);valid=std::isfinite(number)&&number>=-32768&&number<32768;}
                    else if(valid&&descriptor->kind==4)number=*value=="1"?1:0;
                    else valid=false;
                    zf_push(ctx,valid?number:0);zf_push(ctx,valid?1:0);
                } else if(custom==51) {
                    uint32_t number=0;
                    valid=valid&&descriptor->kind==0;
                    if(valid)number=uint32_t(std::strtoll(value->c_str(),nullptr,10));
                    for(int k=0;k<4;k++)zf_push(ctx,valid?((number>>(8*k))&255):0);
                    zf_push(ctx,valid?1:0);
                } else {
                    valid=valid&&descriptor->kind==3&&position>=0&&size_t(position)<value->size();
                    zf_push(ctx,valid?uint8_t((*value)[position]):0);zf_push(ctx,valid?1:0);
                }
            } else if (custom == 109) {
                // property! ( value actor field -- status ): what the level's own settings form does with a row. Status 1
                // when the row now holds the value; 0 when there is no such row, it is locked, or the value is not valid.
                const int field=int(zf_pop(ctx)),actor=int(zf_pop(ctx));const double number=double(zf_pop(ctx));
                auto* registry=wfprops::activeRegistry();
                auto* object=registry?registry->object(actor):nullptr;
                const wfprops::Field* descriptor=object?object->field(field):nullptr;
                bool valid=descriptor&&std::isfinite(number)&&(descriptor->kind<3||descriptor->kind==4);
                if(valid) {
                    char text[32];std::string reason;
                    if(descriptor->kind==1)snprintf(text,sizeof text,"%.4f",number);
                    else snprintf(text,sizeof text,"%lld",(long long)std::llround(number));
                    valid=registry->set(actor,field,text,reason);
                }
                zf_push(ctx,valid?1:0);
            } else if (custom == 110) {
                // aim-dial ( x y z opacity -- ): the lamp dial on this frame (wfui::AimDial).
                auto& dial=wfui::aimDial();
                dial.opacity=float(zf_pop(ctx));dial.z=float(zf_pop(ctx));dial.y=float(zf_pop(ctx));dial.x=float(zf_pop(ctx));
            } else if (custom == 53 || custom == 54) {
                // deform       (181) ( c0 .. cn-1 n kind actor -- status ): n <= 8 channels on the stack.
                // deform-block (182) ( block n kind actor -- status ): n consecutive mailboxes from block.
                // Status is a DeformStatus (renderassets/mesh_deformer.h); DFRM also writes it to
                // block + 39 and its wrap centre and tail tip to block + 33..38.
                // docs/plans/2026-10-16-saltwater-seahorses.md, E0 and E3. DFRM v2 blocks are
                // 40 + 4 x curves cells, at most 104 (DfrmMaxBlock;
                // docs/plans/2026-11-02-gulf-of-thailand-reef-tank.md, E4).
                // Pose (kind 8) takes the authored subset of MRPH, joint turns and wave.
                // Morph (kind 7) takes 10 cells: six weights, tint R G B, glow
                // (docs/plans/2026-11-26-lava-lamp.md, E1).
                const int actor=int(zf_pop(ctx)),kind=int(zf_pop(ctx)),n=int(zf_pop(ctx));
                const int maxChannels=custom==53?8:104;
                float channels[104]={0};
                int block=-1;
                DeformStatus status=DeformStatus::BadInput;
                if(n>=0&&n<=maxChannels) {
                    if(custom==53) for(int i=n-1;i>=0;--i) channels[i]=float(zf_pop(ctx));
                    else block=int(zf_pop(ctx));
                    if(custom==54&&g_mgr&&block>0) {
                        Mailboxes& mb=g_mgr->LookupMailboxes(g_curObj);
                        for(int i=0;i<n;++i) channels[i]=mb.ReadMailbox(block+i).AsFloat();
                    }
                    if(kind>=int(DeformKind::Fish)&&kind<=int(DeformKind::Pose)&&(custom==53||(g_mgr&&block>0))&&
                        theLevel&&actor>0&&actor<theLevel->GetMaxObjectIndex()) {
                        BaseObject* object=theLevel->GetObject(actor);
                        if(object&&IsActor(object)) {
                            wf_profile::Scope animationProfile(wf_profile::Animation);
                            wf_profile::count(5);
                            Actor* subject=static_cast<Actor*>(object);
                            RenderActor& render=subject->GetRenderActor();
                            // World rotation, rows = model axes in world (Matrix34 rows), so
                            // DFRM's vertical-post lead-in is world-vertical.
                            const Matrix34 world=subject->GetPhysicalAttributes().Matrix();
                            float rotation[9];
                            for(int r=0;r<3;++r) for(int c=0;c<3;++c) rotation[3*r+c]=world[r][c].AsFloat();
                            status=render.Deform(DeformKind(kind),channels,n,theLevel->LevelClock().Current().AsFloat(),rotation);
                            if(custom==54&&kind==int(DeformKind::Dfrm)) {
                                Mailboxes& mb=g_mgr->LookupMailboxes(g_curObj);
                                float outputs[6];
                                if(render.DeformOutputs(outputs,6)==6)
                                    for(int i=0;i<6;++i) mb.WriteMailbox(block+33+i,Scalar::FromFloat(outputs[i]));
                                mb.WriteMailbox(block+39,Scalar::FromFloat(float(int(status))));
                            }
                        }
                    }
                }
                zf_push(ctx,(zf_cell)float(int(status)));
            } else if (custom == 56) {
                // lava-pairs (184) ( first stride count dt -- ): the lava lamp's blob-pair pass (F3,
                // engine/stubs/lava_pairs.hpp) on `count` blobs of `stride` cells from mailbox `first`
                // (x y vx vy r T), the running script's mailboxes. docs/plans/2026-11-26-lava-lamp.md.
                const float dt = float(zf_pop(ctx));
                const int count = int(zf_pop(ctx)), stride = int(zf_pop(ctx)), first = int(zf_pop(ctx));
                if (g_mgr && first > 0 && stride >= 6 && stride <= 16 && count > 0 && count <= 16) {
                    Mailboxes& mb = g_mgr->LookupMailboxes(g_curObj);
                    float cells[16 * 16];
                    for (int i = 0; i < count * stride; ++i) cells[i] = mb.ReadMailbox(first + i).AsFloat();
                    wf::lava::Pairs(cells, stride, count, dt);
                    for (int b = 0; b < count; ++b)
                        for (int k = 2; k < 6; ++k)
                            mb.WriteMailbox(first + b * stride + k, Scalar::FromFloat(cells[b * stride + k]));
                } else {
                    fprintf(stderr, "zforth: lava-pairs refused (first %d stride %d count %d)\n", first, stride, count);
                    assert(0 && "lava-pairs: bad arguments");
                }
            } else if (custom == 55) {
                // doom-fire-frame ( actor x y width height clock reduced modal -- )
                const bool modal = zf_pop(ctx) != 0;
                const bool reduced = zf_pop(ctx) != 0;
                const double clock = (double)(float)zf_pop(ctx);
                const int height = (int)zf_pop(ctx), width = (int)zf_pop(ctx);
                const int y = (int)zf_pop(ctx), x = (int)zf_pop(ctx);
                const int actor = (int)zf_pop(ctx);
                WFUpdateDoomFire(actor, x, y, width, height, clock, reduced, modal);
            } else if (custom == 72) {
                /* Neural-forth dispatch gate: syscall 200 = ZF_SYSCALL_USER + 72.
                 * Pops word-id from stack and routes to nf_dispatch().
                 * Syscalls 8-71 are reserved for future WF primitives. */
#ifdef WF_NEURAL_FORTH
                int word_id = (int)zf_pop(ctx);
                nf_dispatch(ctx, word_id);
#else
                fprintf(stderr, "zforth: neural-forth syscall (200) received but WF_NEURAL_FORTH not compiled in\n");
#endif
            } else if (wf::forthmath::HandleSyscall(ctx, custom)) {
                // custom 73 to 81: sin-rev cos-rev tan-rev asin-rev acos-rev atan-rev atan2-rev
                // sincos-rev sqrt. Angles are in revolutions. Custom 82 to 108: floor ceil trunc round
                // roundeven fma copysign fmod popcount clz ctz exp expm1 exp2 pow ln log1p log2 log10
                // cbrt hypot sinh cosh tanh asinh acosh atanh. The maths is in forth_math.hpp and the
                // stack effects and aborts in forth_math_zforth.hpp. Plans: docs/plans/2026-11-21-forth-trig-words.md,
                // docs/plans/2026-11-26-forth-math-words.md
            } else {
                fprintf(stderr, "zforth: unknown sys id %d\n", (int)id);
            }
            break;
        }
    }
    return ZF_INPUT_INTERPRET;
}

// Trace callback — only called when ZF_ENABLE_TRACE=1, which we set to 0.
void zf_host_trace(zf_ctx* /*ctx*/, const char* fmt, va_list va)
{
    vfprintf(stderr, fmt, va);
}

// Number parser — called when an unknown word is encountered.
// Parses integers (decimal, hex with 0x prefix) and floats.
zf_cell zf_host_parse_num(zf_ctx* ctx, const char* buf)
{
    char* end = nullptr;

    // Try hex: 0x...
    if (buf[0] == '0' && (buf[1] == 'x' || buf[1] == 'X')) {
        long v = strtol(buf, &end, 16);
        if (end && *end == '\0') return (zf_cell)v;
    }

    // Try float (handles integer literals too)
    float v = strtof(buf, &end);
    if (end && *end == '\0') return (zf_cell)v;

    // Not a number — abort
    fprintf(stderr, "zforth unknown token: %s\n", buf);
    zf_abort(ctx, ZF_ABORT_NOT_A_WORD);
    return (zf_cell)0;
}

// ---------------------------------------------------------------------------
// forth_engine namespace — public plug interface

namespace forth_engine {

// Subset of zForth's core.zf needed to make `constant` work.
// zForth's bootstrap provides only primitive opcodes (>r, r>, :, ;, ,,, !!,
// _literal→literal, etc.) but not the higher-level words `!`, `@`,
// `postpone`, or `constant`. We eval just the minimum needed.
//
// Note: `constant` in zForth core.zf is defined as:
//   : constant >r : r> postpone literal postpone ; ;
// which requires `!` (for `postpone`'s body) and `postpone` itself.
// We also load `@` and `,` since scripts may use them.
static const char* kCoreBootstrap =
    // Dictionary shortcuts (default cell-width wrappers around sized ops)
    ": !    0 !! ; "
    ": @    0 @@ ; "
    ": ,    0 ,, ; "
    // Max-width cell stores for jump targets — must be fixed-width so the
    // compiler can back-patch branch addresses after emitting a placeholder.
    // 64 is ZF_MEM_SIZE_VAR_MAX; see zforth.c.
    ": !j  64 !! ; "
    ": ,j  64 ,, ; "
    // `here` — fetch current HERE (compilation pointer) value.
    // `h` alone is a uservar word that pushes its address (0); control-flow
    // words need the stored VALUE, so they use `here` (= `h @`). Matches the
    // vendor core.zf convention (see engine/vendor/zforth-41db72d1/forth/core.zf).
    ": here h @ ; "
    // Interpreter state control
    ": [ 0 compiling ! ; immediate "
    ": ] 1 compiling ! ; "
    // postpone: sets _postpone flag so next word is compiled not executed
    ": postpone 1 _postpone ! ; immediate "
    // constant: canonical zForth definition — stores literal in new word
    ": constant >r : r> postpone literal postpone ; ; "
    // Derived operators useful in game scripts
    ": 1+ 1 + ; "
    ": 1- 1 - ; "
    ": over 1 pick ; "
    ": not 0 = ; "
    ": <  - <0 ; "
    ": >  swap < ; "
    ": <= over over >r >r < r> r> = + ; "
    ": >= swap <= ; "
    ": <> = not ; "
    ": 0<> 0 <> ; "
    // Control flow — if/else/fi/then, begin/until/again
    // `if` emits a jmp0 with a placeholder target at HERE; `fi`/`then` back-
    // patch it with the value of HERE at their point. `else` emits an
    // unconditional jmp past the else-body, back-patches the if's jmp0 to
    // current HERE, then leaves the else's jmp placeholder for `fi`/`then`
    // to patch. All use `here` (the VALUE) not `h` (the uservar ID).
    ": if     ' jmp0 , here 0 ,j ; immediate "
    ": else   ' jmp  , here 0 ,j swap here swap !j ; immediate "
    ": fi     here swap !j ; immediate "
    ": then   here swap !j ; immediate "   // standard Forth alias for fi
    ": begin  here ; immediate "
    ": again  ' jmp  , , ; immediate "
    ": until  ' jmp0 , , ; immediate "
    // Counted loop: `limit start do ... loop`
    // `i` pushes the current loop index (TOR[0]); `j` the outer index (TOR[2]).
    // loop+ increments by n; loop by 1.  All immediate — compiled, not eval'd.
    ": i     ' lit , 0 , ' pickr , ; immediate "
    ": j     ' lit , 2 , ' pickr , ; immediate "
    ": do    ' swap , ' >r , ' >r , here ; immediate "
    ": loop+ ' r> , ' + , ' dup , ' >r , ' lit , 1 , ' pickr , ' >= , "
             "' jmp0 , , ' r> , ' drop , ' r> , ' drop , ; immediate "
    ": loop  ' lit , 1 , postpone loop+ ; immediate "
    // --- Standard ANS CORE words (tiers 1+2 + mod) — see
    // docs/plans/2026-05-17-add-tier-1-2-standard-forth-words-to-the-wf-zforth.md.
    // Order matters: later defs reuse earlier ones and the control-flow / stack
    // primitives defined above (over, <, >, if, then, =, <0, @, !, rot, >r, r>).
    ": 0=     0 = ; "
    ": 0<     <0 ; "                       // <0 is the zForth primitive; 0< is the ANS name
    ": 0>     0 > ; "
    ": negate 0 swap - ; "
    ": abs    dup 0< if negate then ; "
    ": min    over over > if swap then drop ; "
    ": max    over over < if swap then drop ; "
    ": ?dup   dup if dup then ; "
    ": nip    swap drop ; "
    ": tuck   swap over ; "
    ": -rot   rot rot ; "
    ": 2dup   over over ; "
    ": 2drop  drop drop ; "
    ": 2swap  >r -rot r> -rot ; "          // a b c d -> c d a b
    ": +!     dup @ rot + swap ! ; "
    // `mod` is the ANS name for zForth's native `%` primitive — integer remainder
    // (int)a%(int)b with a divide-by-zero abort (zforth.c PRIM_MOD). Same family as
    // & = and, | = or, <0 = 0<. NOT `over over / * -` — `/` is float division here.
    ": mod    % ; "
    ;

void Init(MailboxesManager& mgr)
{
    g_mgr    = &mgr;
    g_curObj = 0;
    const uint64_t wall = (uint64_t)std::chrono::system_clock::now().time_since_epoch().count();
    const uint64_t ticks = (uint64_t)std::chrono::steady_clock::now().time_since_epoch().count();
    SeedScriptRandom((uint32_t)(wall ^ (wall >> 32) ^ ticks ^ (ticks >> 32)));
    if (getenv("WF_SCRIPT_PROFILE")) WFScriptProfileEnable();

    zf_init(&g_ctx, 0 /* no trace */);
    zf_bootstrap(&g_ctx);

    // Load the core bootstrap words (constant, !, @, etc.).
    zf_result r = zf_eval(&g_ctx, kCoreBootstrap);
    if (r != ZF_OK)
        fprintf(stderr, "zforth: core bootstrap failed: %d\n", r);

    // Define the WF mailbox bridge words.
    // ZF_SYSCALL_USER = 128; sys pops its argument directly as syscall id.
    r = zf_eval(&g_ctx, ": read-mailbox  128 sys ;");
    if (r != ZF_OK)
        fprintf(stderr, "zforth: init failed (read-mailbox): %d\n", r);
    r = zf_eval(&g_ctx, ": write-mailbox 129 sys ;");
    if (r != ZF_OK)
        fprintf(stderr, "zforth: init failed (write-mailbox): %d\n", r);
    r = zf_eval(&g_ctx, ": write-actor-mailbox 130 sys ;");
    if (r != ZF_OK)
        fprintf(stderr, "zforth: init failed (write-actor-mailbox): %d\n", r);
    r = zf_eval(&g_ctx, ": read-actor-mailbox 152 sys ;");   // custom 24 (3-23 taken)
    if (r != ZF_OK)
        fprintf(stderr, "zforth: init failed (read-actor-mailbox): %d\n", r);
    r = zf_eval(&g_ctx, ": random 153 sys ; : seed-random 154 sys ;");
    if (r != ZF_OK)
        fprintf(stderr, "zforth: init failed (random): %d\n", r);
    r = zf_eval(&g_ctx, ": doom-fire-frame 183 sys ;");
    if (r != ZF_OK)
        fprintf(stderr, "zforth: init failed (doom-fire-frame): %d\n", r);

    // dfrm-pose ( block actor -- status ): a v1 DFRM block, cells 0..32 in.
    // dfrm-pose-curves ( block curves actor -- status ): a v2 block, 40 + 4 x curves cells.
    r = zf_eval(&g_ctx, ": profile-begin 169 sys ; : profile-end 170 sys ; : fish-deform 171 sys ; : fin-deform 172 sys ; : swim-deform 173 sys ; : jelly-deform 174 sys ; : plant-register 175 sys ; : plant-step 176 sys ; : lion-pose 177 sys ; : property@ 178 sys ; : property-int-bytes@ 179 sys ; : property-text-byte@ 180 sys ; : property! 237 sys ; : aim-dial 238 sys ; : deform 181 sys ; : deform-block 182 sys ; : lava-pairs 184 sys ; : dfrm-pose >r 33 6 r> deform-block ; : dfrm-pose-curves >r 4 * 40 + 6 r> deform-block ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: profiling/fish bridge init failed: %d\n", r);

    // FSN filesystem bridge words (custom 3-7 / sys 131-135)
    r = zf_eval(&g_ctx, ": cwd-scan      131 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (cwd-scan): %d\n", r);
    r = zf_eval(&g_ctx, ": cwd-is-dir    132 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (cwd-is-dir): %d\n", r);
    r = zf_eval(&g_ctx, ": cwd-file-size 133 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (cwd-file-size): %d\n", r);
    r = zf_eval(&g_ctx, ": cwd-dir-count 134 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (cwd-dir-count): %d\n", r);
    r = zf_eval(&g_ctx, ": spawn-template 135 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (spawn-template): %d\n", r);

    // FSN Phase 2 — recursive tree builder (C++ does scan/layout/spawn).
    r = zf_eval(&g_ctx, ": fsn-config 136 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (fsn-config): %d\n", r);
    r = zf_eval(&g_ctx, ": fsn-build 137 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (fsn-build): %d\n", r);
    r = zf_eval(&g_ctx, ": fsn-navigate 138 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (fsn-navigate): %d\n", r);
    r = zf_eval(&g_ctx, ": fsn-flydown 139 sys ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (fsn-flydown): %d\n", r);

    // Uniform scale helper — sets qbert scale mailboxes 3040-3042 on an actor.
    // Stack: ( actor scale -- )
    // write-actor-mailbox signature: ( val idx actorIdx -- )
    // 2dup swap 3040 swap builds ( actor scale scale 3040 actor ) then pops val=scale, idx=3040, actorIdx=actor.
    r = zf_eval(&g_ctx,
        ": set-scale "
        "  2dup swap 3040 swap write-actor-mailbox "
        "  2dup swap 3041 swap write-actor-mailbox "
        "  2dup swap 3042 swap write-actor-mailbox "
        "  2drop ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (set-scale): %d\n", r);

    // Z-only scale helper — sets X/Y=1.0 and Z=scale. Stack: ( actor scale -- )
    // Used for towers/boxes that should stay unit-width but vary in height.
    // 3 pick from ( actor scale 1.0 3040 ) reaches actor at depth 3.
    r = zf_eval(&g_ctx,
        ": set-z-scale "
        "  1.0 3040 3 pick write-actor-mailbox "
        "  1.0 3041 3 pick write-actor-mailbox "
        "  2dup swap 3042 swap write-actor-mailbox "
        "  2drop ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (set-z-scale): %d\n", r);

    // Integer square root (iterative). Stack: ( n -- s )
    // begin..until: increment s first, exit when s*s > n, return s-1.
    r = zf_eval(&g_ctx,
        ": isqrt "
        "  dup 0 = if else "
        "    1 swap "
        "    begin swap 1+ swap over dup * over > until "
        "    swap drop 1- "
        "  fi ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (isqrt): %d\n", r);

    // ---------------------------------------------------------------------
    // Filelight bridge words (custom 12-21 / sys 140-149) + shared render
    // primitives. The render *policy* (tile-seg, place-wedge, hue, height
    // curve) lives in the level's Director .fth for hot-reload — only the
    // primitives below live in the engine.
    static const struct { const char* name; const char* body; } kFlWords[] = {
        { "fl-config",    "140 sys" },
        { "fl-scan",      "141 sys" },
        { "seg-depth",    "142 sys" },
        { "seg-a0",       "143 sys" },
        { "seg-a1",       "144 sys" },
        { "seg-size",     "145 sys" },
        { "seg-branch",   "146 sys" },
        { "set-rotation", "147 sys" },
        { "fl-navigate",  "148 sys" },
        { "fl-flydown",   "149 sys" },
        { "hsv>rgb",      "150 sys" },
    };
    for (const auto& w : kFlWords) {
        char buf[64];
        snprintf(buf, sizeof(buf), ": %s %s ;", w.name, w.body);
        if (zf_eval(&g_ctx, buf) != ZF_OK)
            fprintf(stderr, "zforth: init failed (%s)\n", w.name);
    }
    // The math words (forth_math_zforth.hpp's table): ZF_SYSCALL_USER + custom.
    for (const auto& w : wf::forthmath::kWords) {
        char buf[64];
        snprintf(buf, sizeof(buf), ": %s %d sys ;", w.name, (int)ZF_SYSCALL_USER + w.custom);
        if (zf_eval(&g_ctx, buf) != ZF_OK)
            fprintf(stderr, "zforth: init failed (%s)\n", w.name);
    }

    // r@ — peek the return-stack top without popping (immediate: compiles `0 pickr`).
    // Render words stash a spawned actor on the rstack while configuring it.
    // (zForth ships `i`/`j` but no `r@`.)
    r = zf_eval(&g_ctx, ": r@ ' lit , 0 , ' pickr , ; immediate");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (r@): %d\n", r);

    // spawn0 ( tmpl -- actor ) — spawn a template at the world origin (0,0,0).
    r = zf_eval(&g_ctx, ": spawn0 >r 0 0 0 r> spawn-template ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (spawn0): %d\n", r);

    // set-color ( actor 0xRRGGBB -- ) — write the packed colour to all three face
    // colour mailboxes (3037/3038/3039). Mirrors set-scale's stack shuffle.
    r = zf_eval(&g_ctx,
        ": set-color "
        "  2dup swap 3037 swap write-actor-mailbox "
        "  2dup swap 3038 swap write-actor-mailbox "
        "  2dup swap 3039 swap write-actor-mailbox "
        "  2drop ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (set-color): %d\n", r);

    // set-x-scale ( actor scale -- ) — X=scale, Y=Z=1 (the FSN connector stretch).
    r = zf_eval(&g_ctx,
        ": set-x-scale "
        "  2dup swap 3040 swap write-actor-mailbox "
        "  1.0 3041 3 pick write-actor-mailbox "
        "  1.0 3042 3 pick write-actor-mailbox "
        "  2drop ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (set-x-scale): %d\n", r);

    // FSN Phase 3 flat-table bridge words (custom 23, 30, 31 and 57-62). A syscall id names
    // one word only: tests/check_level_scripts.py fails when two words share one.
    static const struct { const char* name; const char* body; } kFsnWords[] = {
        { "fsn-scan",   "151 sys" },
        { "node-kind",  "185 sys" },
        { "node-x",     "186 sys" },
        { "node-y",     "187 sys" },
        { "node-z",     "188 sys" },
        { "node-p1",    "189 sys" },
        { "node-p2",    "190 sys" },
        { "node-count", "158 sys" },
        { "pack-rgb",   "159 sys" },
    };
    for (const auto& w : kFsnWords) {
        char buf[64];
        snprintf(buf, sizeof(buf), ": %s %s ;", w.name, w.body);
        if (zf_eval(&g_ctx, buf) != ZF_OK)
            fprintf(stderr, "zforth: init failed (%s)\n", w.name);
    }

    // set-scale3 ( actor sx sy sz -- ) — non-uniform XY+Z scale (the treemap cell stretch).
    r = zf_eval(&g_ctx,
        ": set-scale3 "
        "  >r >r >r "
        "  r> 3040 2 pick write-actor-mailbox "
        "  r> 3041 2 pick write-actor-mailbox "
        "  r> 3042 2 pick write-actor-mailbox "
        "  drop ;");
    if (r != ZF_OK) fprintf(stderr, "zforth: init failed (set-scale3): %d\n", r);

    // KDirStat treemap bridge words (custom 32-40 / sys 160-168).
    static const struct { const char* name; const char* body; } kTmWords[] = {
        { "tm-config", "160 sys" },
        { "tm-scan",   "161 sys" },
        { "tm-x",      "162 sys" },
        { "tm-y",      "163 sys" },
        { "tm-w",      "164 sys" },
        { "tm-h",      "165 sys" },
        { "tm-type",   "166 sys" },
        { "tm-depth",  "167 sys" },
        { "tm-count",  "168 sys" },
    };
    for (const auto& w : kTmWords) {
        char buf[64];
        snprintf(buf, sizeof(buf), ": %s %s ;", w.name, w.body);
        if (zf_eval(&g_ctx, buf) != ZF_OK)
            fprintf(stderr, "zforth: init failed (%s)\n", w.name);
    }

#ifdef WF_NEURAL_FORTH
    nf_init(&g_ctx);
#endif
}

void Shutdown()
{
    // zForth state is a plain struct — no heap to free.
    g_mgr    = nullptr;
    g_curObj = 0;
    decltype(g_scriptCache){}.swap(g_scriptCache);
    decltype(g_actorOverride){}.swap(g_actorOverride);
    g_reloadCounter = 0;
}

void AddConstantArray(IntArrayEntry* entryList)
{
    // Define each constant as `: NAME VALUE ;` — the integer literal is
    // embedded inline at compile time so at runtime NAME just pushes VALUE.
    // `constant` (r> + postpone literal) is compile-time-only and broken
    // at runtime in zForth's embedding model.
    char buf[128];
    for (IntArrayEntry* p = entryList; p->name; ++p) {
        snprintf(buf, sizeof(buf), ": %s %d ;", p->name, p->value);
        zf_result r = zf_eval(&g_ctx, buf);
        if (r != ZF_OK)
            fprintf(stderr, "zforth: failed to define constant %s: %d\n", p->name, r);
    }
    // Spot-check: verify INDEXOF_CAMSHOT loaded correctly. Silent when it did.
    if (zf_eval(&g_ctx, "INDEXOF_CAMSHOT") == ZF_OK) {
        zf_cell v = zf_pop(&g_ctx);
        if ((int)v != 1921)
            fprintf(stderr, "zforth: INDEXOF_CAMSHOT = %d (expect 1921)\n", (int)v);
    }
}

void DeleteConstantArray(IntArrayEntry* /*entryList*/)
{
    // zForth dictionaries are append-only — constants cannot be removed.
    // This is a no-op; constants persist for the lifetime of the engine.
}

float RunScript(const char* src, int objectIndex)
{
    if (!src || !*src) return 0.0f;

    g_curObj = objectIndex;

    // Debug-bridge override: if a hot-reloaded script is registered for this
    // actor, dispatch to it instead of the OAD-baked source. The override
    // word was compiled by ReloadActorScript and lives in the global dict.
    auto ov = g_actorOverride.find(objectIndex);
    if (ov != g_actorOverride.end()) {
        zf_result r = zf_eval(&g_ctx, ov->second.c_str());
        if (r != ZF_OK) {
            fprintf(stderr, "zforth error %d calling override %s\n",
                    r, ov->second.c_str());
            return 0.0f;
        }
        zf_cell dsp = 0;
        zf_uservar_get(&g_ctx, ZF_USERVAR_DSP, &dsp);
        if ((int)dsp > 0) return (float)zf_pop(&g_ctx);
        return 0.0f;
    }

    // Compile each unique script once (keyed by src pointer) into a named word
    // so if/else/then work correctly (they require compile mode) and the
    // dictionary doesn't grow every frame.
    //
    // Scripts may contain `: word ... ;` definitions followed by a call body.
    // We can't nest `:` definitions inside the wrapper word, so we split:
    //   1. Eval the definitions part (everything through the last executable `;`, ignoring comments/strings)
    //      directly — compiled once, never re-eval'd.
    //   2. Wrap only the call body (everything after the last `;`) in `_wfsN`.
    auto it = g_scriptCache.find(src);
    if (it == g_scriptCache.end()) {
        const auto parts = forth_source::Split(src);
        if (!parts.definitions.empty()) {
            zf_result rc = zf_eval(&g_ctx, parts.definitions.c_str());
            if (rc != ZF_OK) {
                fprintf(stderr, "zforth compile error %d (defs): %.120s\n", rc, src);
                return 0.0f;
            }
        }
        char wordName[32];
        snprintf(wordName, sizeof(wordName), "_wfs%zu", g_scriptCache.size());
        const std::string def = forth_source::Wrap(wordName, parts.body);
        zf_result rc = zf_eval(&g_ctx, def.c_str());
        if (rc != ZF_OK) {
            fprintf(stderr, "zforth compile error %d (call): %.120s\n", rc, src);
            return 0.0f;
        }
        g_scriptCache[src] = wordName;
        it = g_scriptCache.find(src);
    }

    const auto profT0 = g_profOn ? std::chrono::steady_clock::now() : std::chrono::steady_clock::time_point();
    zf_result r = zf_eval(&g_ctx, it->second.c_str());
    if (g_profOn)
        ProfNote(objectIndex, std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - profT0).count());
    if (r != ZF_OK) {
        fprintf(stderr, "zforth error %d calling %s\n", r, it->second.c_str());
        return 0.0f;
    }

    // Return TOS as float if stack is non-empty; 0 otherwise.
    // Use zf_uservar_get to check DSP without risking underrun.
    zf_cell dsp = 0;
    zf_uservar_get(&g_ctx, ZF_USERVAR_DSP, &dsp);
    if ((int)dsp > 0) {
        return (float)zf_pop(&g_ctx);
    }
    return 0.0f;
}

// ---------------------------------------------------------------------------
// Debug-bridge hot reload (B2)

bool ReloadActorScript(int actor_idx, const char* source, std::string& log_out)
{
    if (!source || !*source) {
        log_out = "empty source";
        return false;
    }

    const auto parts = forth_source::Split(source);
    if (!parts.definitions.empty()) {
        zf_result rc = zf_eval(&g_ctx, parts.definitions.c_str());
        if (rc != ZF_OK) {
            log_out = std::string("defs: ") + zf_result_str(rc);
            return false;
        }
    }

    char wordName[40];
    snprintf(wordName, sizeof(wordName), "_wfsRld%d", g_reloadCounter++);
    const std::string def = forth_source::Wrap(wordName, parts.body);
    zf_result rc = zf_eval(&g_ctx, def.c_str());
    if (rc != ZF_OK) {
        log_out = std::string("call: ") + zf_result_str(rc);
        return false;
    }

    g_actorOverride[actor_idx] = wordName;
    return true;
}

void ClearActorScriptOverrides()
{
    g_actorOverride.clear();
    // Note: orphaned _wfsRld* definitions remain in the dict (append-only).
}

void ClearActorScriptOverride(int actor_idx)
{
    g_actorOverride.erase(actor_idx);
}

} // namespace forth_engine

#endif // WF_FORTH_ENGINE_ZFORTH
