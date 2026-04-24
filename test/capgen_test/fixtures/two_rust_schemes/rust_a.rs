// rust_a.rs - first Rust scheme in the two_rust_schemes fixture.
// Verifies that prefixed local FFI buffers (rust_a_init_*) do not
// collide with rust_b's (rust_b_init_*) when both schemes coexist
// in the same Group cap. CP-D of the Phase 1 plan.

use std::os::raw::{c_char, c_int};

#[no_mangle]
pub extern "C" fn rust_a_init(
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
