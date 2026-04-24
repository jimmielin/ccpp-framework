// rust_b.rs - second Rust scheme in the two_rust_schemes fixture.
// See rust_a.rs for the no-collision invariant this fixture proves.

use std::os::raw::{c_char, c_int};

#[no_mangle]
pub extern "C" fn rust_b_init(
    int_in:     c_int,
    int_out:    *mut c_int,
    errmsg:     *mut c_char,
    errmsg_len: c_int,
) -> c_int {
    let _ = (errmsg, errmsg_len);
    if int_out.is_null() {
        return 1;
    }
    unsafe { *int_out = int_in * 2; }
    0
}
