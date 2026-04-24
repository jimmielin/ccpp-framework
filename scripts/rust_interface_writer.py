"""Capgen-side emission of the Fortran glue for Rust scheme calls.

This module implements RUST_DESIGN.md §8.4 (the "what capgen emits"
contract) and §7.1 (the type mapping between CCPP metadata and the C
ABI). It is the only place in the framework that knows the layout of
the bind(C) interface block and the per-call marshal/unmarshal
prologue/epilogue. Everything else in the capgen pipeline either
computes "is this a Rust scheme?" (suite_objects.py / ccpp_capgen.py)
or sequences calls through the standard SuiteObject.write hooks.

NOMENCLATURE: RUST_DESIGN.md refers to "MetadataHeader" objects.
The actual class is `MetadataSection` in metadata_table.py. The names
are interchangeable for the purposes of this module — every parameter
named `header` below is a MetadataSection.

Phase 1 scope (per RUST_DESIGN.md §8.8): scalar types only. Arrays,
DDTs, and the constituent property façade are deferred to Phase 2.
This writer raises CCPPError if asked to emit a non-scalar interface,
preventing silent miscompilation against an unsupported variable.
"""

from parse_tools import CCPPError


# ---------------------------------------------------------------------------
# Phase-1 type map. Maps (metadata_type, metadata_kind) to the Fortran
# bind(C) base type. `kind = None` matches a metadata variable that
# omits the kind property (the common case for plain integers/logicals).
# ---------------------------------------------------------------------------
_TYPE_MAP = {
    ("real",    "kind_phys"): "real(c_kind_phys)",
    ("real",    None):        "real(c_kind_phys)",  # bare 'real' rare in CCPP, but tolerate
    ("integer", None):        "integer(c_int)",
    ("logical", None):        "logical(c_bool)",
    # 'character' and 'ccpp_constituent_prop_ptr_t' are handled out of band
    # because they require auxiliary length / count arguments.
}

# Standard names that get special handling; both surface as part of the
# CCPP error-handling convention rather than as ordinary scheme args.
_ERRMSG_SNAME = "ccpp_error_message"
_ERRFLG_SNAME = "ccpp_error_code"

# Default character buffer length when the metadata declares
# `kind = len=*` rather than a specific length. Matches the CCPP-wide
# convention for `errmsg` (kind = len=512).
_DEFAULT_CHAR_LEN = 512


# ---------------------------------------------------------------------------
# Public entry points
# ---------------------------------------------------------------------------
def write_rust_interface_block(header, outfile, indent):
    """Emit one `function ... bind(C, ...)` declaration for `header`
    inside the enclosing module-level `interface ... end interface`
    block.

    The declared function takes the metadata's argument list converted
    to ISO_C_BINDING types per RUST_DESIGN §7.1, and returns the integer
    error code as its function result (matching the Rust `extern "C" fn
    <name>(...) -> c_int` ABI in the scheme source).
    """
    args = _interface_arg_names(header)
    title = header.title

    outfile.write(
        "function {0}_c({1}) result(errflg) &".format(title, ", ".join(args)),
        indent,
    )
    outfile.write(
        '         bind(C, name="{0}")'.format(title),
        indent,
    )
    outfile.write(
        "import :: c_int, c_bool, c_char, c_ptr, c_kind_phys",
        indent + 1,
    )
    for var in _scheme_args(header):
        outfile.write(_fortran_ffi_decl(var), indent + 1)
    outfile.write("integer(c_int) :: errflg", indent + 1)
    outfile.write("end function {0}_c".format(title), indent)


def write_rust_local_buffers(header, outfile, indent):
    """Emit the local FFI buffer declarations for one Rust scheme into
    the enclosing Group subroutine's *declaration* section.

    Fortran requires all declarations precede any executable statement,
    so these buffers must be emitted by Group.write — not by
    write_rust_scheme_call (which runs in the executable section). The
    two emission points stay coupled by sharing the `<title>_<lname>_c`
    / `<title>_<lname>_cbuf` naming convention.
    """
    title = header.title
    args = _scheme_args(header)
    if not any(_needs_local_buffer(v) for v in args):
        return
    outfile.write(
        "! Local buffers for FFI marshaling of Rust scheme {0}".format(title),
        indent,
    )
    for var in args:
        for decl in _local_buffer_decls(var, title):
            outfile.write(decl, indent)


def write_rust_scheme_call(header, outfile, errcode, errmsg, indent,
                           lookup_local_name):
    """Emit the per-call prologue/call/epilogue inside a Group
    subroutine body. Local FFI buffers must already have been declared
    by write_rust_local_buffers in the surrounding declaration section.

    Layout (matches RUST_DESIGN.md §8.4.1):
      1. `if (<errcode> == 0) then`
      2. Pre-call marshal statements (logical -> c_bool; string blank or
         copy-in via ccpp_rs_marshal_string; intent(inout) int/real
         marshal-in for kind safety).
      3. The bind(C) function call assigning result to <errcode>.
      4. Post-call unmarshal statements (intent(out)/inout int/real
         convert back to host kind; string copy-out via
         ccpp_rs_unmarshal_string for character intent(out)/inout).
      5. `end if`

    `errcode` / `errmsg` are the in-scope local names of the host-side
    error variables. `lookup_local_name(standard_name) -> local_name`
    resolves a metadata variable to whatever name it carries inside
    the Group subroutine (typically the scheme's local_name once the
    framework has promoted it through the call_list, but the resolution
    needs to happen at write-time because variable promotion / renaming
    can change the surface name).
    """
    title = header.title
    args = _scheme_args(header)

    # 1. Open the error short-circuit block.
    outfile.write("if ({0} == 0) then".format(errcode), indent)

    # 2. Pre-call marshals.
    pre_marshals = []
    for var in args:
        pre_marshals.extend(_pre_marshal_stmts(var, title, errmsg,
                                               lookup_local_name))
    if pre_marshals:
        outfile.write("! Marshal arguments into C ABI types", indent + 1)
        for stmt in pre_marshals:
            outfile.write(stmt, indent + 1)
        outfile.write("", indent + 1)

    # 3. The bind(C) call. Built as a continued line for readability,
    #    matching the §8.4.1 example.
    call_args = [_call_site_arg(v, title, lookup_local_name) for v in args]
    outfile.write("! Call Rust scheme", indent + 1)
    outfile.write(
        "{0} = {1}_c( &".format(errcode, title),
        indent + 1,
    )
    last_idx = len(call_args) - 1
    for i, ca in enumerate(call_args):
        suffix = "" if i == last_idx else ", &"
        outfile.write("     {0}{1}".format(ca, suffix), indent + 1)
    outfile.write(")", indent + 1)

    # 4. Post-call unmarshals.
    post_marshals = []
    for var in args:
        post_marshals.extend(_post_marshal_stmts(var, title, errcode, errmsg,
                                                 lookup_local_name))
    if post_marshals:
        outfile.write("", indent + 1)
        outfile.write("! Unmarshal C ABI outputs back to host types", indent + 1)
        for stmt in post_marshals:
            outfile.write(stmt, indent + 1)

    # 5. Close the error short-circuit block.
    outfile.write("end if", indent)


def group_uses_marshal_mod(rust_headers):
    """Return True iff any header in `rust_headers` has at least one
    character or logical argument and therefore requires the
    ccpp_rs_marshal_mod helpers / c_bool conversion.

    `rust_headers` is the list/iterable of MetadataSection objects for
    every Rust scheme entry-point in a single Group.
    """
    for header in rust_headers:
        for var in _scheme_args(header):
            vtype = var.get_prop_value("type")
            if vtype in ("character", "logical"):
                return True
    return False


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
def _scheme_args(header):
    """Return the argument variables of `header` in declaration order,
    excluding the special CCPP error variables (which are translated
    into `errmsg_buf` / `errmsg_len` / function-result `errflg`)."""
    return [
        v for v in header.variable_list()
        if v.get_prop_value("standard_name") not in (_ERRMSG_SNAME, _ERRFLG_SNAME)
    ] + [
        v for v in header.variable_list()
        if v.get_prop_value("standard_name") == _ERRMSG_SNAME
    ]


def _interface_arg_names(header):
    """Return the bind(C) function's argument-name list in
    declaration order. errmsg becomes `<lname>_buf, <lname>_len`."""
    names = []
    for var in _scheme_args(header):
        lname = var.get_prop_value("local_name")
        if var.get_prop_value("standard_name") == _ERRMSG_SNAME:
            names.append(lname + "_buf")
            names.append(lname + "_len")
        else:
            names.append(lname)
    return names


def _fortran_ffi_decl(var):
    """Return the bind(C)-interface declaration line for `var`."""
    vtype = var.get_prop_value("type")
    vkind = var.get_prop_value("kind") or None
    intent = var.get_prop_value("intent")
    lname = var.get_prop_value("local_name")
    sname = var.get_prop_value("standard_name")
    dims = var.get_dimensions()

    if dims:
        emsg = (
            "Rust scheme arguments with non-scalar dimensions are a "
            "Phase 2 feature (RUST_DESIGN.md §9.1). Argument '{0}' "
            "(standard_name {1}) has dimensions {2}."
        ).format(lname, sname, dims)
        raise CCPPError(emsg)

    if vtype == "character":
        # Special case: errmsg gets two args (buf + len). All other
        # character scalars also follow the same buf+len pattern, but
        # Phase 1's scope only really exercises errmsg.
        return [
            "character(kind=c_char), dimension(*), intent(inout) :: {0}_buf".format(lname),
            "integer(c_int),                       value         :: {0}_len".format(lname),
        ]

    if vtype == "ccpp_constituent_prop_ptr_t":
        emsg = (
            "Rust scheme DDT arguments are a Phase 2 feature "
            "(RUST_DESIGN.md §7.6). Argument '{0}' (standard_name {1})."
        ).format(lname, sname)
        raise CCPPError(emsg)

    key = (vtype, vkind if vkind else None)
    if key not in _TYPE_MAP:
        emsg = (
            "Rust scheme argument '{0}' (standard_name {1}) has "
            "type/kind ({2}/{3}) which is not yet supported by the "
            "Phase 1 type map."
        ).format(lname, sname, vtype, vkind)
        raise CCPPError(emsg)
    base = _TYPE_MAP[key]

    if intent == "in":
        return "{0}, value :: {1}".format(base, lname)
    return "{0}, intent({1}) :: {2}".format(base, intent, lname)


def _needs_local_buffer(var):
    """Return True if a local _c / _cbuf buffer must be declared in the
    surrounding subroutine for this variable."""
    vtype = var.get_prop_value("type")
    intent = var.get_prop_value("intent")
    if vtype == "character":
        return True
    if vtype == "logical":
        # Always needs a c_bool conversion buffer (default Fortran
        # logical is not portable across bind(C)).
        return True
    if vtype in ("integer", "real"):
        # intent(out) and intent(inout) need a separate c_int / c_kind_phys
        # buffer that the C side writes into; intent(in) can use the
        # int(<sname>, c_int) inline cast at the call site.
        return intent in ("out", "inout")
    return False


def _local_buffer_decls(var, title):
    """Return Fortran declaration lines for `var`'s local FFI buffer(s),
    or an empty list if no buffer is needed."""
    vtype = var.get_prop_value("type")
    vkind = var.get_prop_value("kind") or None
    intent = var.get_prop_value("intent")
    lname = var.get_prop_value("local_name")
    name = "{0}_{1}".format(title, lname)

    if vtype == "character":
        clen = _char_len(var)
        return [
            "character(kind=c_char,len=1), target :: {0}_cbuf({1})".format(
                name, clen + 1
            )
        ]
    if vtype == "logical":
        return ["logical(c_bool) :: {0}_c".format(name)]
    if vtype == "integer" and intent in ("out", "inout"):
        return ["integer(c_int) :: {0}_c".format(name)]
    if vtype == "real" and intent in ("out", "inout"):
        return ["real(c_kind_phys) :: {0}_c".format(name)]
    return []


def _pre_marshal_stmts(var, title, errmsg_lname, lookup_local_name):
    """Return zero or more statements to emit BEFORE the bind(C) call,
    converting host-typed arguments into their C ABI buffers."""
    vtype = var.get_prop_value("type")
    intent = var.get_prop_value("intent")
    sname = var.get_prop_value("standard_name")
    lname = var.get_prop_value("local_name")
    name = "{0}_{1}".format(title, lname)
    in_scope = lookup_local_name(sname)

    if sname == _ERRMSG_SNAME:
        # Always blank the buffer prior to the call so the Rust side
        # observes a well-defined initial state.
        return [
            "call ccpp_rs_marshal_string('', {0}_cbuf)".format(name),
        ]
    if vtype == "logical" and intent in ("in", "inout"):
        return ["{0}_c = logical({1}, c_bool)".format(name, in_scope)]
    if vtype == "integer" and intent == "inout":
        return ["{0}_c = int({1}, c_int)".format(name, in_scope)]
    if vtype == "real" and intent == "inout":
        return ["{0}_c = real({1}, c_kind_phys)".format(name, in_scope)]
    return []


def _call_site_arg(var, title, lookup_local_name):
    """Return the argument expression to pass at the call site."""
    vtype = var.get_prop_value("type")
    intent = var.get_prop_value("intent")
    sname = var.get_prop_value("standard_name")
    lname = var.get_prop_value("local_name")
    name = "{0}_{1}".format(title, lname)
    in_scope = lookup_local_name(sname)

    if sname == _ERRMSG_SNAME:
        # errmsg expands to two call arguments, joined here so the
        # caller's continuation logic stays linear.
        return "{0}_cbuf, &\n     int(size({0}_cbuf), c_int)".format(name)
    if vtype == "logical":
        return "{0}_c".format(name)
    if vtype == "integer":
        if intent == "in":
            return "int({0}, c_int)".format(in_scope)
        return "{0}_c".format(name)
    if vtype == "real":
        if intent == "in":
            return "real({0}, c_kind_phys)".format(in_scope)
        return "{0}_c".format(name)
    if vtype == "character":
        # Non-errmsg character scalars: same buf+len pair.
        return "{0}_cbuf, &\n     int(size({0}_cbuf), c_int)".format(name)
    raise CCPPError(
        "Internal error: no Phase 1 call-site marshaling for "
        "variable '{0}' (type {1}, standard_name {2})".format(lname, vtype, sname)
    )


def _post_marshal_stmts(var, title, errcode_lname, errmsg_lname,
                        lookup_local_name):
    """Return zero or more statements to emit AFTER the bind(C) call."""
    vtype = var.get_prop_value("type")
    intent = var.get_prop_value("intent")
    sname = var.get_prop_value("standard_name")
    lname = var.get_prop_value("local_name")
    name = "{0}_{1}".format(title, lname)
    in_scope = lookup_local_name(sname)

    if sname == _ERRMSG_SNAME:
        # Per RUST_DESIGN.md §8.4.2 (mixed-group rules, item 5):
        # only overwrite the host's errmsg if the Rust scheme actually
        # reported an error. This preserves any informational message
        # left behind by a preceding Fortran scheme that returned 0.
        return [
            "if ({0} /= 0) then".format(errcode_lname),
            "   call ccpp_rs_unmarshal_string({0}_cbuf, {1})".format(
                name, errmsg_lname
            ),
            "end if",
        ]
    if vtype == "logical" and intent in ("out", "inout"):
        return ["{0} = logical({1}_c)".format(in_scope, name)]
    if vtype == "integer" and intent in ("out", "inout"):
        return ["{0} = int({1}_c)".format(in_scope, name)]
    if vtype == "real" and intent in ("out", "inout"):
        return ["{0} = real({1}_c, kind=kind_phys)".format(in_scope, name)]
    return []


def _char_len(var):
    """Return the integer character length declared in `var`'s metadata.
    Accepts `len=N` and `len=*` (the latter falling back to a default
    that matches CCPP's errmsg convention)."""
    vkind = var.get_prop_value("kind") or ""
    vkind = vkind.strip()
    if vkind.startswith("len="):
        rest = vkind[len("len="):].strip()
        if rest == "*":
            return _DEFAULT_CHAR_LEN
        try:
            return int(rest)
        except ValueError:
            pass
    return _DEFAULT_CHAR_LEN
