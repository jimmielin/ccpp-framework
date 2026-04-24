// tiny_rust.rs - capgen golden-fixture Rust scheme that consumes
// the fixture_int_mid value produced by the preceding Fortran scheme
// in the same group.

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
    unsafe { *int_out = int_in * 2; }
    0
}
