/* fp L port: no native menu row yet. The ON/OFF switch is a word in the cave the AutoRun writes:
 * FPL_SWITCH holds 0x53534F4C ("LOSS") -> lossless ON, anything else -> OFF (every take stock). */
#include "menu_page.h"
#ifndef FPL_SWITCH
#define FPL_SWITCH 0xC072EFF0u
#endif
#define FPL_SWITCH_ON 0x53534F4Cu
uint32_t fpl_menu_install(struct fpl_menu *m, uintptr_t area, uint32_t area_bytes) {
    (void)area; (void)area_bytes; m->result = 1u; return 0u;
}
uint32_t fpl_menu_install_data(struct fpl_menu *m, uintptr_t data, uint32_t data_len) {
    (void)data; (void)data_len; m->result = 1u; return 0u;
}
uint32_t fpl_menu_now(struct fpl_menu *m) { (void)m; return 0xFFFFFFFFu; }
uint32_t fpl_menu_on(struct fpl_menu *m) {
    uint32_t on = *(volatile const uint32_t *)FPL_SWITCH == FPL_SWITCH_ON;
    m->reads++; if (on) m->on_reads++;
    return on;
}
