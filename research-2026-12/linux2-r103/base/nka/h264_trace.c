/* C2.60 stock playback observer. Only the SD report and the initial notice
 * are written. In particular, the decoder's FIFO and IRQ ACK are never read. */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define ROWS_PER_FILE 10
#define MAX_PARTS 55
#define TABLE 0xc1d44788u
#define RING 0xc1d44808u
#define ACTIVE_KEY 0x119e1d60u
#define PATCH_KEY  0x119e1e20u

struct row {
    uint32_t ms, producer, consumer, last_irq, ctx, patch, valid;
    uint32_t slot[2], size_y_c[2][3], input[4], coefficients[18];
    uint32_t irq_ring[32];
    struct {
        uint32_t address, input[4], bank_words[30];
    } client[2];
    uint32_t pixel_slot, pixels[32];
    uint32_t clock88, stream_slot, prefixes[2][40];
    struct {
        uint32_t param_ptr, work_ptr, bank_count, valid, params[12], work[2];
    } setup[2];
    uint32_t clock_group[4], active_snapshot, codec_state[5];
    uint32_t resource_alias[2], domain_status, reset_state[6];
};
struct report {
    uint32_t magic, version, row_bytes, count, done;
    struct row rows[ROWS_PER_FILE];
};

/* C2.60 returns this aligned address in 102aa6f8. A separate live
 * variable starts at c1807e60. Capture only the 4 KiB between them,
 * without assuming the hardware consumes that whole window. */
#define PATCH_RAM 0xc1806e60u
struct patch_snapshot {
    uint32_t magic, address, ms, client, bytes;
    uint32_t words[1024];
};

static uint32_t lookup(uint32_t key)
{
    /* Firmware getter 0x102bedb8 compares the key pointers in 16 pairs. */
    for (unsigned i=0; i<16; ++i)
        if (WORD(TABLE+8*i)==key) return WORD(TABLE+8*i+4);
    return 0;
}

static int stock_ram(uint32_t p, unsigned n)
{
    /* Restrict indirect reads to the low stock working-RAM aperture. Save
     * the pointer itself if this build places the object outside it. */
    return !(p & 3) && p>=0xc0000000u && p<=0xc2800000u-n;
}

/* Read ordinary C2.60 data only, including the two stock video/working RAM
 * windows and the mapped firmware image. All indirect accesses are aligned. */
static int session_data(uint32_t address, unsigned bytes)
{
    if (address & 3) return 0;
    return stock_ram(address, bytes) ||
           (address >= 0xe5600000u && address <= 0xff8eb400u - bytes) ||
           (address >= 0x8a600000u && address <= 0xbda62200u - bytes) ||
           (address >= 0x10020000u && address <= 0x11e13038u - bytes);
}

static int copy_stable_words(uint32_t *dst, uint32_t address, unsigned count)
{
    if (!session_data(address, count * 4)) return 0;
    for (unsigned j = 0; j < count; j++) dst[j] = WORD(address + 4*j);
    for (unsigned j = 0; j < count; j++)
        if (dst[j] != WORD(address + 4*j)) return 0;
    return 1;
}

static void sample_setup(struct row *r, unsigned i, uint32_t client)
{
    uint32_t p = WORD(client), w = WORD(client + 8), count = WORD(client + 0x10);
    r->setup[i].param_ptr = p;
    r->setup[i].work_ptr = w;
    r->setup[i].bank_count = count;
    unsigned valid = 1;
    if (copy_stable_words(r->setup[i].params, p, 12)) valid |= 2;
    if (copy_stable_words(r->setup[i].work, w, 2)) valid |= 4;
    if (WORD(client) == p && WORD(client + 8) == w && WORD(client + 0x10) == count)
        r->setup[i].valid = valid;
}

/* HC03 recorded two adjacent 64 MiB input banks. Copy the first 128 bytes
 * and 32 bytes at +4096 of each. No cursor, FIFO or decoder MMIO is touched. */
static int sample_stream(struct row *r, const uint32_t words[4], uint32_t client)
{
    const uint32_t bank_bytes=0x04000000u;
    uint32_t first=words[1];
    if (words[0]!=bank_bytes || words[2]!=bank_bytes || (first&3) ||
        first<0x8a600000u || first>0xbda62200u-2*bank_bytes ||
        words[3]!=first+bank_bytes) return 0;
    for (unsigned bank=0;bank<2;bank++) {
        uint32_t base=words[2*bank+1];
        for (unsigned pass=0;pass<2;pass++) {
            for (unsigned j=0;j<40;j++) {
                uint32_t offset=j<32?j*4:4096+(j-32)*4;
                uint32_t value=WORD(base+offset);
                if (!pass) r->prefixes[bank][j]=value;
                else if (r->prefixes[bank][j]!=value) return 0;
            }
        }
    }
    for (unsigned j=0;j<4;j++)
        if (words[j]!=WORD(client+0x8c+4*j)) return 0;
    return 1;
}

static void sample(struct row *r, int read_context)
{
    r->ms=z50_ms();
    /* C2.60 101d963a indexes resource group 2 at table+16.
     * Copy the pointers as data; read only known status registers. */
    r->resource_alias[0]=WORD(0xc1806d24);
    r->resource_alias[1]=WORD(0xc1806d28);
    r->domain_status=WORD(0x0428700c);
    for (unsigned j=0; j<6; ++j)
        r->reset_state[j]=WORD(0x04281038u+4*j);
    r->clock88=WORD(0x04280088);
    for (unsigned j=0; j<4; ++j)
        r->clock_group[j]=WORD(0x04280078u+4*j);
    r->producer=WORD(RING+0x80);
    r->consumer=WORD(RING+0x84);
    if (r->producer<32 && r->consumer<32) {
        for (unsigned i=0; i<32; i++) r->irq_ring[i]=WORD(RING+4*i);
        r->last_irq=r->irq_ring[r->producer];
        if (WORD(RING+0x80)==r->producer) r->valid |= 1;
    }
    r->ctx=lookup(ACTIVE_KEY);
    r->patch=lookup(PATCH_KEY);
    if (!read_context) return;
    if (stock_ram(r->ctx,0x9c)) {
        for (unsigned i=0;i<2;i++) {
            uint32_t slot=WORD(r->ctx+8+8*i);
            r->slot[i]=slot&255;
            if (r->slot[i]!=1) continue;
            /* C2.60 102beeea compares this slot's client with the receiver
             * of 104d5ddc. The latter writes the two pairs in the client,
             * whereas the decoded-frame callback writes back to the context. */
            uint32_t link=r->ctx+12+i*8;
            uint32_t client=WORD(link);
            r->client[i].address=client;
            /* Upper working RAM extent from the Z50 scatter map. HC02
             * recorded the active stock movie client at 0xfb233f70. */
            if (stock_ram(client,0x9c) ||
                (!(client&3) && client>=0xe5600000u && client<=0xff8eb400u-0x9c)) {
                for (unsigned j=0;j<4;j++)
                    r->client[i].input[j]=WORD(client+0x8c+j*4);
                for (unsigned j=0;j<30;j++)
                    r->client[i].bank_words[j]=WORD(client+0x14+j*4);
                sample_setup(r,i,client);
                int stable=1;
                for (unsigned j=0;j<4;j++)
                    if (r->client[i].input[j]!=WORD(client+0x8c+j*4)) stable=0;
                if (stable && WORD(link)==client && WORD(r->ctx+8+8*i)==slot)
                    r->valid |= 32u<<i;
                if (!r->stream_slot && (r->valid & (32u<<i)) &&
                    sample_stream(r,r->client[i].input,client) &&
                    WORD(link)==client && WORD(r->ctx+8+8*i)==slot)
                    r->stream_slot=i+1;
            }
            uint32_t base=r->ctx+0x64+i*12;
            for (unsigned j=0;j<3;j++) r->size_y_c[i][j]=WORD(base+j*4);
            if (WORD(base)==r->size_y_c[i][0] && WORD(base+4)==r->size_y_c[i][1]
                && WORD(base+8)==r->size_y_c[i][2] && WORD(r->ctx+8+8*i)==slot)
                r->valid |= 4u<<i;
            /* Only sample the tightly packed UHD layout seen in HC01/HC02,
             * inside Z50 video RAM and from a bank listed by this client. */
            uint32_t y=r->size_y_c[i][1], c=r->size_y_c[i][2];
            if (r->pixel_slot || !(r->valid & (32u<<i)) || !(r->valid & (4u<<i)) ||
                r->size_y_c[i][0]!=12441600 || y<0x8a600000u ||
                y>0xbdA62200u-12441600 || (y&3) || c!=y+8294400) continue;
            unsigned bank=0;
            while (bank<30 && r->client[i].bank_words[bank]!=y) ++bank;
            if (bank==30) continue;
            static const uint16_t xs[]={256,960,1920,3072}, ys[]={256,640,1080,1600};
            for (unsigned k=0;k<4;k++) {
                for (unsigned j=0;j<4;j++) {
                    r->pixels[k*4+j]=WORD(y+ys[k]*3840+xs[k]+j*4);
                    r->pixels[16+k*4+j]=WORD(c+(ys[k]/2)*3840+xs[k]+j*4);
                }
            }
            if (WORD(link)==client && WORD(base+4)==y && WORD(base+8)==c &&
                WORD(r->ctx+8+8*i)==slot) r->pixel_slot=i+1;
        }
        if (lookup(ACTIVE_KEY)==r->ctx) r->valid |= 2;
        else { r->valid &= ~(4u|8u|32u|64u); r->pixel_slot=0; r->stream_slot=0; }
    }
    if (stock_ram(r->patch,72) ||
        (!(r->patch&3) && r->patch>=0x10020000u && r->patch<=0x11e13038u-72)) {
        for (unsigned j=0;j<18;j++) r->coefficients[j]=WORD(r->patch+4*j);
        if (lookup(PATCH_KEY)==r->patch) r->valid |= 16;
    }
    /* Read status only while the same UHD client is publishing a frame.
     * Discard a snapshot across a context switch or a frame change. */
    if (r->pixel_slot) {
        unsigned i=r->pixel_slot-1;
        uint32_t link=r->ctx+12+8*i, frame=r->ctx+0x64+12*i;
        if (lookup(ACTIVE_KEY)==r->ctx && WORD(link)==r->client[i].address &&
            (WORD(r->ctx+8+8*i)&255)==1 && WORD(frame+4)==r->size_y_c[i][1]) {
            static const uint16_t offsets[]={0x4f0,0xc20,0xd08,0x4d4,0xf1c};
            for (unsigned j=0;j<5;j++) r->codec_state[j]=WORD(0x24070000u+offsets[j]);
            if (lookup(ACTIVE_KEY)==r->ctx && WORD(link)==r->client[i].address &&
                (WORD(r->ctx+8+8*i)&255)==1 && WORD(frame+4)==r->size_y_c[i][1])
                r->active_snapshot=i+1;
        }
    }
}

static void notice(const app_api_t *api, const char *message, const char *path)
{
    z50_osd_save_t saved={0};
    if (!z50_osd(api,&saved.s) || saved.s.w!=720 || saved.s.h!=480) return;
    z50_osd_save(api,&saved);
    if (!saved.copy) return;
    uint32_t bg=z50_yuv_pair(22,30,41), fg=z50_yuv_pair(240,242,244);
    for (unsigned y=4*TEXT_CELL_H; y<9*TEXT_CELL_H; ++y) {
        if (y/TEXT_CELL_H!=4 && y/TEXT_CELL_H!=8) continue;
        uint8_t *alpha=saved.s.alpha+y*saved.s.alpha_stride;
        for (unsigned x=TEXT_CELL_W; x<saved.s.w; ++x) alpha[x]=255;
    }
    text_line(&saved.s,1,4,message,30,fg,bg);
    text_line(&saved.s,1,8,path,30,fg,bg);
    z50_osd_flush(api,&saved.s);
    api->tk_dly_tsk(1800);
    z50_osd_restore(api,&saved);
}

static int save_patch_snapshot(const app_api_t *api, const struct row *r, const char *path)
{
    if (!r->active_snapshot || !(r->valid & 16) || r->coefficients[17] != PATCH_RAM)
        return 0;
    struct patch_snapshot *snap = api->malloc(sizeof(*snap), 0);
    if (!snap) return -1;
    int result = 0;
    unsigned slot = r->active_snapshot - 1;
    uint32_t client = r->client[slot].address;
    if (copy_stable_words(snap->words, PATCH_RAM, 1024) &&
        lookup(PATCH_KEY) == r->patch && WORD(r->patch + 68) == PATCH_RAM &&
        lookup(ACTIVE_KEY) == r->ctx && WORD(r->ctx + 12 + 8*slot) == client &&
        (WORD(r->ctx + 8 + 8*slot) & 255) == 1) {
        snap->magic = 0x31425448; /* HTB1 */
        snap->address = PATCH_RAM;
        snap->ms = r->ms;
        snap->client = client;
        snap->bytes = sizeof(snap->words);
        result = z50_save(api, path, snap, sizeof(*snap)) ? 1 : -1;
    }
    api->free(snap);
    return result;
}

int32_t h264_trace_main(const app_api_t *api,uint32_t argc,const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version<NKA_API_VERSION) return -1;
    if (WORD(0x102bedb8)!=0x46024b16 || WORD(0x102bee14)!=RING ||
        WORD(0x1062b234)!=ACTIVE_KEY || WORD(0x1062b280)!=PATCH_KEY)
        return -2;
    char path[]="A:\\HC00.BIN";
    unsigned i;
    for (i=0;i<100;i++) {
        z50_file_t f;
        path[5]='0'+i/10; path[6]='0'+i%10;
        if (!z50_open_read(api,&f,path)) break;
        api->file_close(&f);
    }
    if (i==100) return -3;
    char part[]="A:\\H00P0000.BIN";
    part[4]=path[5]; part[5]=path[6];
    char table[]="A:\\H00TABLE.BIN";
    table[4]=path[5]; table[5]=path[6];
    z50_file_t prior;
    if (z50_open_read(api,&prior,table)) {
        api->file_close(&prior);
        return -3;
    }
    struct report *t=api->malloc(sizeof(*t),0);
    if (!t) return -4;
    api->bzero(t,sizeof(*t));
    t->magic=0x31444348; t->version=9; t->row_bytes=sizeof(struct row);
    unsigned header=sizeof(*t)-sizeof(t->rows);
    sample(&t->rows[0],0);
    t->count=1;
    if (!z50_save(api,path,t,header+sizeof(struct row))) { api->free(t); return -5; }
    notice(api,"PLAY YOUR 4K MOVIE",path);
    int ok=1;
    int captured=0;
    int table_saved=0;
    uint32_t last_active=0;
    for (unsigned n=0; n<MAX_PARTS; n++) {
        part[9]='0'+n/10;
        part[10]='0'+n%10;
        api->bzero(t->rows,sizeof(t->rows));
        t->count=0;
        /* Persist the first detailed sample immediately. Thereafter every
         * file has its own header and is closed before collecting more. */
        unsigned limit=n==0?1:ROWS_PER_FILE;
        while (t->count<limit && !*api->stop_request) {
            struct row *row=&t->rows[t->count++];
            sample(row,1);
            if (table_saved == 0)
                table_saved = save_patch_snapshot(api, row, table);
            if (row->pixel_slot && row->stream_slot) captured=1;
            if (row->slot[0]==1 || row->slot[1]==1) last_active=row->ms;
            if (captured && row->ms-last_active>=3000u) { t->done=1; break; }
            if (n!=0) api->tk_dly_tsk(100);
        }
        if (*api->stop_request) t->done=2;
        else if (n+1==MAX_PARTS) t->done=1;
        ok=z50_save(api,part,t,header+t->count*sizeof(struct row));
        if (!ok || t->done) break;
    }
    api->free(t);
    if (!*api->stop_request) notice(api,!ok || table_saved < 0 ? "SD WRITE FAILED" :
                                   table_saved ? "H264 TABLE SAVED" : "NO ACTIVE TABLE",path);
    return ok && table_saved >= 0 ? 0 : -5;
}
