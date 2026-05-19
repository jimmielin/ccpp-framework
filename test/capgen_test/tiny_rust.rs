// Capgen-test scheme. The framework's verify_rust_exports does a text
// regex check for `#[no_mangle] pub extern "C" fn <name>` against
// metadata section titles. The symbol itself is provided by the
// hand-written C stub `tiny_rust_stub.c` so this fixture does not
// need rustc in the test toolchain.
//
// Phase 2 ABI with hoisted dimensions: dim extents (ncols, pver,
// pcnst) come first as scalar args, then explicit scalars, then
// data pointers, then cprops handle, then errmsg buffer. The cprops
// handle still carries its own `_count` because
// `number_of_ccpp_constituents` has no clean cross-host scalar
// binding (see RUST_DESIGN.md Phase 2 cleanup).

#[no_mangle]
pub extern "C" fn tiny_rust_init(
    _ncols: i32,
    _pver: i32,
    _pcnst: i32,
    _config_var: bool,
    _ps_ptr: *const f64,
    _u_ptr: *const f64,
    _q_ptr: *const f64,
    _cprops_hdl: *mut core::ffi::c_void,
    _cprops_count: i32,
    _errmsg_buf: *mut u8,
    _errmsg_len: i32,
) -> i32 {
    // Implementation is in tiny_rust_stub.c — this Rust body never
    // executes. The body exists only to make the file syntactically
    // valid Rust in case someone later runs rustc on it.
    0
}
