// Capgen-test scheme. The framework's verify_rust_exports does a text
// regex check for `#[no_mangle] pub extern "C" fn <name>` against
// metadata section titles. The symbol itself is provided by the
// hand-written C stub `tiny_rust_stub.c` so this fixture does not
// need rustc in the test toolchain.

#[no_mangle]
pub extern "C" fn tiny_rust_init(
    _pcnst: i32,
    _config_var: bool,
    _errmsg_buf: *mut u8,
    _errmsg_len: i32,
) -> i32 {
    // Implementation is in tiny_rust_stub.c — this Rust body never
    // executes. The body exists only to make the file syntactically
    // valid Rust in case someone later runs rustc on it.
    0
}
