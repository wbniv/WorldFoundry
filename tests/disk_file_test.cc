// DiskFileHD reads whole sectors from its current position (hal/dfhd.cc).
//
// Before 2026-12-12 every ReadBytes needed a SeekRandom first, even to the
// position the previous read had ended at. This test drives the real
// DiskFileHD over an AssetAccessor that behaves like the Android AAsset and
// POSIX backends (one handle position that a read advances) and counts what
// reaches it: consecutive reads need no seek, a seek to the current position
// makes no accessor call, a seek back or forward makes one, and a misaligned
// seek or read, or a read the backend cuts short, stops the game (FatalError)
// in every build, not only where asserts are compiled in.
#include <hal/diskfile.hp>
#include <hal/asset_accessor.hp>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cstring>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

static void Require(bool ok, const char* what)
{
    if (!ok) { std::fprintf(stderr, "disk_file_test: %s\n", what); std::exit(2); }
}

struct AssetHandle { int64_t position = 0; };

// One asset: SIZE bytes, reported as REPORTED (a short read when larger).
class CountingAccessor : public AssetAccessor
{
public:
    std::vector<unsigned char> bytes;
    int64_t reported = 0;
    int seeks = 0, reads = 0;
    AssetHandle handle;
    explicit CountingAccessor(size_t size) : bytes(size), reported(int64_t(size)) {
        for (size_t i = 0; i < size; ++i) bytes[i] = static_cast<unsigned char>((i / 2048) * 31 + i % 251);
    }
    AssetHandle* OpenForRead(const char*) override { handle.position = 0; return &handle; }
    void Close(AssetHandle*) override {}
    int64_t Size(AssetHandle*) override { return reported; }
    int64_t SeekAbsolute(AssetHandle* h, int64_t offset) override {
        ++seeks;
        if (offset < 0 || offset > reported) return -1;
        return h->position = offset;
    }
    int64_t Read(AssetHandle* h, void* out, int64_t count) override {
        ++reads;
        const int64_t available = std::max<int64_t>(0, int64_t(bytes.size()) - h->position);
        const int64_t n = std::min(count, available);
        std::memcpy(out, bytes.data() + h->position, size_t(n));
        h->position += n;
        return n;
    }
};

static bool Same(const unsigned char* got, const CountingAccessor& a, int64_t at, size_t n)
{
    return std::memcmp(got, a.bytes.data() + at, n) == 0;
}

// Run BODY in a child process and require it to stop with FatalError (exit 1)
// or, where asserts are compiled in, an engine assertion (pigsys/assert.cc,
// exit(-1), status 255).
template <typename Body>
static void RequireStops(Body body, const char* what)
{
    std::fflush(nullptr);
    const pid_t pid = fork();
    Require(pid >= 0, "fork failed");
    if (pid == 0) {
        std::freopen("/dev/null", "w", stdout);
        std::freopen("/dev/null", "w", stderr);
        body();
        std::_Exit(0);                       // it carried on: the check is missing
    }
    int status = 0;
    Require(waitpid(pid, &status, 0) == pid, "waitpid failed");
    const bool fatal = WIFEXITED(status) && WEXITSTATUS(status) == 1;
    const bool asserted = WIFEXITED(status) && WEXITSTATUS(status) == 255;
    Require(fatal || asserted, what);
}

int main()
{
    const int32 S = DiskFileCD::_SECTOR_SIZE;
    CountingAccessor accessor(8 * S);
    HALSetAssetAccessor(&accessor);
    std::vector<unsigned char> buffer(3 * S);
    {
        DiskFileHD file("cd.iff");
        const int openSeeks = accessor.seeks;      // the constructor rewinds the handle once

        // A read straight after opening, then a read after a read: no seek at all.
        file.ReadBytes(buffer.data(), S);
        file.ReadBytes(buffer.data() + S, 2 * S);
        Require(Same(buffer.data(), accessor, 0, 3 * S) && file.FilePos() == 3 * S,
                "consecutive reads returned the wrong bytes or position");
        Require(accessor.seeks == openSeeks && accessor.reads == 2, "consecutive reads made an accessor seek");

        // A seek to the current position (callers state where a chunk starts) is free.
        file.SeekRandom(3 * S);
        file.SeekForward(3 * S);
        Require(accessor.seeks == openSeeks, "a seek to the current position reached the accessor");
        file.ReadBytes(buffer.data(), S);
        Require(Same(buffer.data(), accessor, 3 * S, S), "a read after a no-op seek returned the wrong bytes");

        // A seek forward, then back: one accessor seek each, and the read follows it.
        file.SeekRandom(6 * S);
        file.ReadBytes(buffer.data(), S);
        Require(Same(buffer.data(), accessor, 6 * S, S) && accessor.seeks == openSeeks + 1,
                "a read after a forward seek is wrong");
        file.SeekRandom(S);
        file.ReadBytes(buffer.data(), 2 * S);
        file.ReadBytes(buffer.data() + 2 * S, S);
        Require(Same(buffer.data(), accessor, S, 3 * S) && accessor.seeks == openSeeks + 2 && file.FilePos() == 4 * S,
                "a seek back and the reads after it are wrong");

        // The last sector, exactly to the end of the asset.
        file.SeekRandom(7 * S);
        file.ReadBytes(buffer.data(), S);
        Require(Same(buffer.data(), accessor, 7 * S, S) && file.FilePos() == 8 * S, "the last sector is wrong");
        file.SeekRandom(0);                         // ~_DiskFile validates the position
    }

    // Everything a caller can get wrong stops the game.
    RequireStops([&] { DiskFileHD f("cd.iff"); f.SeekRandom(S / 2); }, "a seek inside a sector carried on");
    RequireStops([&] { DiskFileHD f("cd.iff"); f.SeekRandom(-S); }, "a negative seek carried on");
    RequireStops([&] { DiskFileHD f("cd.iff"); f.ReadBytes(buffer.data(), S + 4); }, "a read of part of a sector carried on");
    RequireStops([&] { DiskFileHD f("cd.iff"); f.ReadBytes(buffer.data(), 0); }, "an empty read carried on");
    RequireStops([&] { DiskFileHD f("cd.iff"); f.SeekRandom(7 * S); f.ReadBytes(buffer.data(), 2 * S); },
                 "a read past the end of the asset carried on");
    // A backend that delivers less than asked (an I/O error, or an asset shorter
    // than it reported): FatalError, which Release builds keep.
    accessor.reported = 9 * S;
    RequireStops([&] { DiskFileHD f("cd.iff"); f.SeekRandom(7 * S); f.ReadBytes(buffer.data(), 2 * S); },
                 "a short read carried on");
    RequireStops([&] { DiskFileHD f("cd.iff"); f.SeekRandom(8 * S); f.ReadBytes(buffer.data(), S); },
                 "a read at the end of a short asset carried on");
    std::puts("disk_file_test: ok");
    return 0;
}
