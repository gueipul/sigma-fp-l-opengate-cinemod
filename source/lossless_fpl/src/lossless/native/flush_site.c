#include "flush_site.h"

#define WRITER_NODE   0x0cu
#define WRITER_HEAD   0x8cu
#define WRITER_COUNT  0x90u
#define NODE_BUFFER   0x04u
#define NODE_LENGTH   0x08u

#if defined(FPL_FLUSH_SITE_HOST_TEST)
#define F (&fpl_flush_test_natives)
#define peek(a) F->read(a)
#define poke(a, v) F->write(a, v)
#define uncached(a) F->uncached(a)
#define civac(s, n) ((void)0)
#define barrier() F->barrier()
static uint32_t rd(uintptr_t a) { return F->read(a); }
static void wr(uintptr_t a, uint32_t v) { F->write(a, v); }
#elif defined(__arm__) && UINTPTR_MAX == UINT32_MAX
#define peek(a) (*(volatile const uint32_t *)(a))
#define poke(a, v) (*(volatile uint32_t *)(a) = (v))
/* fp L port: there is no +0x40000000 uncached alias on the fp L (probe card 117: 0x4.. and 0xC.. map the
 * same memory, 0x8.. does not). Use the address as the firmware does and keep coherency with DMA by
 * clean+invalidate by range, C000EA54(start, end_inclusive): before reading DMA-written data, after CPU writes. */
#define uncached(a) ((uintptr_t)(a))
static void civac(uintptr_t s, uint32_t n) {
    typedef void (*fn)(uintptr_t, uintptr_t);
    if (n) ((fn)0xc000ea54u)(s, s + n - 1u);
}
#define barrier() __asm__ volatile("dsb sy" ::: "memory")
static uint32_t rd(uintptr_t a) { return *(volatile const uint32_t *)a; }
static void wr(uintptr_t a, uint32_t v) { *(volatile uint32_t *)a = v; }
#else
#error "ARM32 native writer ABI required; host tests must explicitly substitute it"
#endif

static void saturate(uint32_t *v) { if (*v != UINT32_MAX) ++*v; }

uint32_t fpl_flush_before(uintptr_t writer, struct fpl_frame_hold *h,
                          struct fpl_frame_hold *h2, const struct fpl_header_tag *tag,
                          struct fpl_flush_stats *s) {
    const struct fpl_hold_commit *c;
    uintptr_t node, buffer;
    uint32_t length, rounded, file_bytes = 0;

    if (!s) return FPL_INVALID;
    saturate(&s->calls);
    /* The shape G3 checked and the 9/29 probe relied on. */
    if (!writer || (writer & 3u) || peek(writer + WRITER_COUNT) != 1 ||
        peek(writer + WRITER_HEAD) != writer + WRITER_NODE) {
        saturate(&s->shape);
        return FPL_OK;
    }
    node = writer + WRITER_NODE;
    buffer = peek(node + NODE_BUFFER);
    length = peek(node + NODE_LENGTH);
    if (buffer && !(buffer & 3u) && !fpl_hold_peek(h, buffer) && fpl_hold_peek(h2, buffer))
        h = h2;                          /* the second lane's promise */
    if (!buffer || (buffer & 3u) || !(c = fpl_hold_peek(h, buffer))) {
        saturate(&s->no_promise);
        return FPL_OK;
    }
    if (length != c->stock_bytes) {
        /* Not the whole stock file: some other write of this buffer. The
         * promise stays for the real one. */
        saturate(&s->length_mismatch);
        return FPL_OK;
    }
    if (tag) civac(buffer, tag->head);   /* the header the firmware DMA'd in, fresh */
    if (!s->why) {
        uint32_t why = 0, sum = 0;
        uintptr_t f = uncached(buffer);
#define RD16(a) ((rd((a) & ~3u) >> (((a) & 2u) * 8u)) & 0xffffu)
        if (!tag) why = 1;
        else if (c->head != tag->head) why = 2;
        else {
            for (uint32_t n = 0; n < c->tiles && n < FPL_CODEC_TILE_MAX; ++n) sum += c->tile_bytes[n];
            if (!c->tiles || c->tiles > tag->max_tiles) why = 3;
            else if (sum != c->payload) why = 4;
            else if (c->payload > c->capacity || tag->head > c->capacity - c->payload) why = 5;
            else if (rd(f) != 0x002a4949u) why = 6;
            else if (RD16(f + tag->ifd_at) != tag->entries) why = 7;
            else if (RD16(f + tag->offsets_at) != 324u || RD16(f + tag->bytes_at) != 325u) why = 8;
            s->d_magic = rd(f);
            s->d_entries_file = RD16(f + tag->ifd_at);
            s->d_off_tag = RD16(f + tag->offsets_at);
            s->d_cnt_tag = RD16(f + tag->bytes_at);
            s->d_entries_tag = tag->entries; s->d_ifd_at = tag->ifd_at;
            s->d_offsets_at = tag->offsets_at; s->d_bytes_at = tag->bytes_at;
            s->d_max_tiles = tag->max_tiles; s->d_thead = tag->head;
        }
#undef RD16
        s->d_payload = c->payload; s->d_sum = sum; s->d_tiles = c->tiles;
        s->d_capacity = c->capacity; s->d_chead = c->head; s->d_file = buffer;
        s->d_tb0 = c->tile_bytes[0]; s->d_tb1 = c->tile_bytes[1];
        if (why) s->why = why;
    }
    if (!tag || c->head != tag->head ||
        fpl_header_tag_complete(tag, uncached(buffer), c->payload, c->tile_bytes, c->tiles,
                                c->tile_width, c->tile_height, c->capacity,
                                rd, wr, &file_bytes) != FPL_OK) {
        /* The payload is already in the raster and the header does not hold
         * the take's IFD: this frame is lost either way. Recorded, consumed,
         * not retried. */
        saturate(&s->tag_failed);
        fpl_hold_consumed(h, c);
        return FPL_FAULT;
    }
    civac(buffer, tag->head);            /* our header writes out to memory before the writer's DMA */
    barrier();
    /* Rounded up to 1 KiB, as every length given to this writer has been:
     * the extra bytes are the old raster's, after the last tile. */
    rounded = (file_bytes + 0x3ffu) & ~0x3ffu;
    if (rounded > c->capacity || rounded >= c->stock_bytes) rounded = file_bytes;
    poke(node + NODE_LENGTH, rounded);
    barrier();
    s->last_length = peek(node + NODE_LENGTH);
    fpl_hold_consumed(h, c);
    saturate(&s->applied);
    return FPL_OK;
}
