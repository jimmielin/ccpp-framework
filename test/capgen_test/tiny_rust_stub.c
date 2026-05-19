/*
 * C-ABI stub providing the symbol that capgen's emitted bind(C)
 * interface block expects for the `tiny_rust` scheme. Mirrors what
 * the real Rust scheme would export via #[no_mangle]. By providing
 * the symbol in C rather than building a real Rust crate, the
 * ccpp-framework test toolchain does not depend on rustc/cargo.
 *
 * Signature must match the metadata-derived bind(C) interface in
 * the generated ccpp_<suite>_cap.F90. Phase 2 ABI with hoisted
 * dimensions: array extents (ncols, pver, pcnst) are emitted once
 * each as scalar args at the head of the parameter list; arrays
 * themselves carry only their data pointer. The cprops opaque
 * handle keeps its own _count because number_of_ccpp_constituents
 * has no cross-host scalar binding (RUST_DESIGN.md Phase 2 ABI
 * cleanup, plus the open Phase 3 task for full 3D ccpp_constituents
 * support).
 */

#include <stdbool.h>

int tiny_rust_init(int ncols, int pver, int pcnst,
                   bool config_var,
                   const double *ps_ptr,
                   const double *u_ptr,
                   const double *q_ptr,
                   void *cprops_hdl, int cprops_count,
                   char *errmsg_buf, int errmsg_len)
{
    (void)ncols; (void)pver; (void)pcnst;
    (void)config_var;
    (void)ps_ptr;
    (void)u_ptr;
    (void)q_ptr;
    (void)cprops_hdl; (void)cprops_count;
    (void)errmsg_buf; (void)errmsg_len;
    return 0;
}
