/* Internal submission interface for the Z50's two GEVG command channels. */
#ifndef Z50_GEVG_SUBMIT_H
#define Z50_GEVG_SUBMIT_H
#ifdef __KERNEL__
#include <linux/io.h>
typedef void __iomem *z50_gevg_regs;
#else
#include <stdint.h>
typedef uint32_t u32;
typedef volatile u32 *z50_gevg_regs;
#endif
struct z50_gevg_list {
    u32 dma_base, bytes;
};
/* Both lists are owned by the caller and remain mapped until the completion
 * interrupt. Empty lists are skipped. Caller serializes jobs, powers the
 * engine and synchronizes any streaming mappings before submission. */
int z50_gevg_submit(z50_gevg_regs regs, const struct z50_gevg_list lists[2],
                    unsigned int mode);
#endif
