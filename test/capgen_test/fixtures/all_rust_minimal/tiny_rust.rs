// tiny_rust.rs - capgen golden-fixture Rust scheme.
//
// Same argument shape as tiny_fortran in the all_fortran_baseline
// fixture so the goldens differ ONLY in the language-specific FFI
// emission, not in variable layout. Per CP-D of the Phase 1 plan.

use std::os::raw::{c_char, c_int};

#[no_mangle]
pub extern "C" fn tiny_rust_init(
    int_in:     c_int,
    int_out:    *mut c_int,
    errmsg:     *mut c_char,
    errmsg_len: c_int,
) -> c_int {
    let _ = (errmsg, errmsg_len);
    if int_out.is_null() {
        return 1;
    }
    unsafe { *int_out = int_in + 1; }
    0
}
