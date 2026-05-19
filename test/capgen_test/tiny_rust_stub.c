/*
 * C-ABI stub providing the symbol that capgen's emitted bind(C)
 * interface block expects for the `tiny_rust` scheme. Mirrors what
 * the real Rust scheme would export via #[no_mangle]. By providing
 * the symbol in C rather than building a real Rust crate, the
 * ccpp-framework test toolchain does not depend on rustc/cargo.
 *
 * Signature must match the metadata-derived bind(C) interface in
 * the generated ccpp_<suite>_cap.F90:
 *
 *   int tiny_rust_init(int pcnst, _Bool config_var,
 *                      char *errmsg_buf, int errmsg_len);
 */

#include <stdbool.h>

int tiny_rust_init(int pcnst, bool config_var,
                   char *errmsg_buf, int errmsg_len)
{
    (void)pcnst;
    (void)config_var;
    (void)errmsg_buf;
    (void)errmsg_len;
    return 0;
}
