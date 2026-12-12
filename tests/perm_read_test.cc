// The permanent (PERM) chunk is read with one forward read (asset/permread.hp).
//
// Regression guard for the Android load time of 2026-12-11: from 5d2c651b9 the
// chunk was read one asset at a time through ReadAlignedFileRange, which seeks
// back to the start of a sector the previous read had passed. A bundle the
// APK holds deflated re-inflates from byte 0 on every backward seek: 12 of them
// for 7 assets were 11.5 s of a 14 s load on cast1. This test counts the seeks
// a level's PERM read makes on a disk that records them, with the small assets
// sharing sectors as they do in a real level, and checks that every malformed
// chunk is refused (docs/plans/2026-12-02-icelandic-cuckoo-village.md, "A2").
#include <asset/permread.hp>
#include <hal/diskfile.hp>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

static void Require(bool ok, const char* what)
{
    if (!ok) { std::fprintf(stderr, "perm_read_test: %s\n", what); std::exit(1); }
}

// A bundle in memory that counts what the engine asks of it. DiskFileHD's rules
// hold: sector-aligned seeks and reads, and a seek before every read.
class CountingDisk : public _DiskFile
{
public:
    std::vector<unsigned char> bytes;
    int seeks = 0, backward = 0, reads = 0;
    bool seeked = false;
    explicit CountingDisk(size_t size) : _DiskFile("perm-read-test"), bytes(size, 0) {
#if DO_ASSERTIONS
        _fileSize = static_cast<int32>(bytes.size());
#endif
    }
    void SeekRandom(int32 position) override {
        Require(position >= 0 && position % 2048 == 0 && position <= int32(bytes.size()), "unaligned seek");
        ++seeks;
        if (position < _currentFilePosition) ++backward;
        _currentFilePosition = position;
        seeked = true;
    }
    void ReadBytes(void* output, int32 count) override {
        Require(seeked && count > 0 && count % 2048 == 0 && _currentFilePosition + count <= int32(bytes.size()),
                "unaligned, unseeked or out-of-range read");
        std::memcpy(output, bytes.data() + _currentFilePosition, size_t(count));
        _currentFilePosition += count;
        seeked = false;
        ++reads;
    }
    void Reset(int32 position) { _currentFilePosition = position; seeks = backward = reads = 0; seeked = false; }
};

static void Put32(unsigned char* p, uint32_t n) { p[0] = n; p[1] = n >> 8; p[2] = n >> 16; p[3] = n >> 24; }

// A PERM chunk at OFFSET: small assets that share sectors, a 3000-byte one that
// crosses a sector boundary, and a payload that is not a multiple of 4.
static int32 WriteChunk(CountingDisk& disk, int32 offset, std::vector<int32>& payloads)
{
    const uint32_t sizes[] = {8, 16, 3000, 8, 7, 40, 8};
    unsigned char* chunk = disk.bytes.data() + offset;
    std::memcpy(chunk, "PERM", 4);
    uint32_t cursor = 8;
    uint32_t id = 0x01000001;
    for (uint32_t payload : sizes) {
        std::memcpy(chunk + cursor, "ASS\0", 4);
        Put32(chunk + cursor + 4, payload + 4);
        Put32(chunk + cursor + 8, id++);
        for (uint32_t i = 0; i < payload; ++i) chunk[cursor + 12 + i] = static_cast<unsigned char>(i * 7 + cursor);
        payloads.push_back(offset + int32(cursor) + 12);
        cursor += 8 + ((payload + 4 + 3) & ~3u);
    }
    Put32(chunk + 4, cursor - 8);
    return int32((cursor + 2047) / 2048 * 2048);
}

int main()
{
    CountingDisk disk(16384);
    const int32 offset = 4096;
    std::vector<int32> payloads;
    const int32 length = WriteChunk(disk, offset, payloads);
    Require(length == 4096, "test setup: the chunk should span two sectors");

    // The level is read in order: the file is at the chunk when the PERM read starts.
    disk.Reset(offset);
    PermanentAssets perm;
    Require(ReadPermanentAssets(disk, offset, length, perm), "a valid chunk was refused");
    Require(disk.reads == 1 && disk.backward == 0 && disk.seeks <= 1,
            "the PERM chunk was not read with one forward read");
    Require(disk.FilePos() == offset + length, "the file is not left after the chunk");
    Require(perm.assetCount == 7 && perm.chunk.size() == size_t(length) &&
            std::memcmp(perm.chunk.data(), disk.bytes.data() + offset, size_t(length)) == 0,
            "the chunk's bytes or asset count are wrong");
    Require(perm.assetBytes == int32(PermReadLE32(disk.bytes.data() + offset + 4)), "wrong asset byte count");

    // Each asset payload is where the file says it is: offsets in the chunk map
    // one to one onto offsets in the file, which context-loss restores rely on.
    for (int32 payload : payloads)
        Require(std::memcmp(perm.chunk.data() + (payload - offset), disk.bytes.data() + payload, 8) == 0,
                "an asset payload is not at its file offset");

    // A random seek to the chunk (the file is elsewhere) is one seek, still one read.
    disk.Reset(12288);
    Require(ReadPermanentAssets(disk, offset, length, perm) && disk.reads == 1 && disk.seeks == 1,
            "a read from elsewhere in the file took more than one seek and one read");

    // Everything malformed is refused, so LoadPermanents stops with a FatalError.
    auto refused = [&](void (*corrupt)(unsigned char*), const char* what) {
        CountingDisk bad(16384);
        std::vector<int32> ignored;
        const int32 n = WriteChunk(bad, offset, ignored);
        corrupt(bad.bytes.data() + offset);
        PermanentAssets result;
        Require(!ReadPermanentAssets(bad, offset, n, result), what);
    };
    refused([](unsigned char* c) { std::memcpy(c, "ROOM", 4); }, "accepted a chunk that is not PERM");
    refused([](unsigned char* c) { Put32(c + 4, 1u << 20); }, "accepted a chunk larger than its TOC entry");
    refused([](unsigned char* c) { std::memcpy(c + 8, "ASX\0", 4); }, "accepted an asset that is not ASS");
    refused([](unsigned char* c) { Put32(c + 12, 3); }, "accepted an asset shorter than its ID");
    refused([](unsigned char* c) { Put32(c + 12, 1u << 20); }, "accepted an asset past the chunk's end");
    refused([](unsigned char* c) { Put32(c + 4, PermReadLE32(c + 4) - 4); }, "accepted a chunk that ends inside an asset");
    Require(!ReadPermanentAssets(disk, offset + 4, length, perm), "accepted an unaligned offset");
    Require(!ReadPermanentAssets(disk, offset, length - 4, perm), "accepted an unaligned length");
    Require(!ReadPermanentAssets(disk, -2048, length, perm), "accepted a negative offset");

    // An empty PERM chunk is valid: a level with no permanent assets.
    CountingDisk empty(8192);
    std::memcpy(empty.bytes.data() + 2048, "PERM", 4);
    Require(ReadPermanentAssets(empty, 2048, 2048, perm) && perm.assetCount == 0 && perm.assetBytes == 0,
            "refused an empty PERM chunk");
    std::puts("perm_read_test: ok");
    return 0;
}
