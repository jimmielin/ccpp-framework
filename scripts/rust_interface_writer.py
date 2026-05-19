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

Phase 2 scope (per RUST_DESIGN.md §9.1): scalars + 2D arrays of
real(kind_phys) + the ccpp_constituent_prop_ptr_t DDT (opaque handle).
3D+ arrays and additional DDTs are deferred to Phase 3. This writer
raises CCPPError if asked to emit an interface for an unsupported
type/rank combination, preventing silent miscompilation.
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
def write_rust_interface_block(header, outfile, indent, lookup_strict):
    """Emit one `function ... bind(C, ...)` declaration for `header`
    inside the enclosing module-level `interface ... end interface`
    block.

    The declared function takes the metadata's argument list converted
    to ISO_C_BINDING types per RUST_DESIGN §7.1, and returns the integer
    error code as its function result (matching the Rust `extern "C" fn
    <name>(...) -> c_int` ABI in the scheme source).
    """
    scheme_args = _scheme_args(header)
    hoisted_dims = _collect_hoisted_dims(scheme_args, lookup_strict, header)
    arg_names = ([lname for (_, lname) in hoisted_dims]
                 + _interface_arg_names(header))
    title = header.title

    outfile.write(
        "function {0}_c({1}) result(errflg) &".format(
            title, ", ".join(arg_names)),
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
    # Hoisted dim scalars come first in the bind(C) declaration block,
    # mirroring their position in the argument list.
    for (_, lname) in hoisted_dims:
        outfile.write(
            "integer(c_int),  value :: {0}".format(lname),
            indent + 1,
        )
    for var in scheme_args:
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
                           lookup_local_name, lookup_strict):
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
    #    matching the §8.4.1 example. Hoisted-dim values appear first
    #    in the call, matching their position in the interface decl.
    hoisted_dims = _collect_hoisted_dims(args, lookup_strict, header)
    hoisted_call_args = [
        "int({0}, c_int)".format(lname) for (_, lname) in hoisted_dims
    ]
    call_args = (hoisted_call_args
                 + [_call_site_arg(v, title, lookup_local_name) for v in args])
    outfile.write("! Call Rust scheme", indent + 1)
    outfile.write(
        "{0} = {1}_c( &".format(errcode, title),
        indent + 1,
    )
    last_idx = len(call_args) - 1
    for i, ca in enumerate(call_args):
        suffix = ")" if i == last_idx else ", &"
        outfile.write("     {0}{1}".format(ca, suffix), indent + 1)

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


def collect_rust_array_standard_names(rust_headers):
    """Return the set of standard_names that at least one Rust scheme in
    the group consumes as a 2D array. Group.write uses this set to mark
    the matching dummy arguments `contiguous` in the enclosing
    subroutine's argument list, so the actual array pointer passed via
    `c_loc(...)` is guaranteed to be stride-1.

    Restricting to "only stdnames consumed by Rust schemes" is what
    keeps Fortran-only groups byte-identical to the pre-Phase-2
    baseline (CP-H verification gate G2).
    """
    snames = set()
    for header in rust_headers:
        for var in _scheme_args(header):
            dims = var.get_dimensions()
            if dims and len(dims) >= 1:
                snames.add(var.get_prop_value("standard_name"))
    return snames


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
    declaration order. errmsg becomes `<lname>_buf, <lname>_len`;
    1/2/3D real arrays become a single `<lname>_ptr` (their extents
    are hoisted out to separate scalar args — see
    `_collect_hoisted_dims`); cprops DDTs become `<lname>_hdl,
    <lname>_count` (the count is the DDT-specific escape valve and is
    NOT hoisted, since `number_of_ccpp_constituents` has no
    cross-host scalar binding convention)."""
    names = []
    for var in _scheme_args(header):
        lname = var.get_prop_value("local_name")
        sname = var.get_prop_value("standard_name")
        vtype = var.get_prop_value("type")
        vkind = var.get_prop_value("kind") or None
        dims = var.get_dimensions()
        if sname == _ERRMSG_SNAME:
            names.append(lname + "_buf")
            names.append(lname + "_len")
        elif vtype == "ccpp_constituent_prop_ptr_t":
            names.append(lname + "_hdl")
            names.append(lname + "_count")
        elif (dims and 1 <= len(dims) <= 3
              and vtype == "real" and vkind == "kind_phys"):
            names.append(lname + "_ptr")
        else:
            names.append(lname)
    return names


def _collect_hoisted_dims(args, lookup_strict, header):
    """Return an ordered, deduplicated list of `(dim_standard_name,
    hoisted_local_name)` tuples for every distinct dimension used by
    1/2/3D real(kind_phys) array dummies in `args`.

    Hoisting moves per-array dimension extents (formerly emitted as
    `<lname>_d1, _d2, _d3`) into shared scalar arguments at the head
    of the bind(C) signature. The hoisted scalar's Fortran name is
    whatever the cap's scope already calls that standard_name, found
    via `lookup_strict` (typically a host-registered scalar like
    `pver` for `vertical_layer_dimension`, or a scheme arg like
    `ncol` for `horizontal_loop_extent`).

    Dedup rules:
    - One entry per unique dimension standard_name, ordered by first
      appearance among array dummies.
    - Skip any standard_name that already appears as an explicit
      scalar arg of this scheme — that arg's value is already
      available in the bind(C) signature.

    Fails loudly (raises CCPPError) when an array dimension's
    standard_name has no scalar in scope. This applies uniformly to
    every dim — including `number_of_ccpp_constituents`. Schemes that
    use a constituent dim must therefore declare an explicit scalar
    arg with `standard_name = number_of_ccpp_constituents` (the
    local_name in the scheme's arg-table is up to the scheme author;
    pcnst, ncnst, num_const, etc. all work).

    The cprops handle keeps its own per-handle `_count` (no
    interaction with hoisting) because the DDT count is a property
    of the handle, not of the constituent array.
    """
    explicit_scalar_snames = {
        v.get_prop_value("standard_name")
        for v in args
        if not v.get_dimensions()
        and v.get_prop_value("type") != "ccpp_constituent_prop_ptr_t"
    }

    seen = set(explicit_scalar_snames)
    hoisted = []
    for var in args:
        vtype = var.get_prop_value("type")
        vkind = var.get_prop_value("kind") or None
        dims = var.get_dimensions()
        if not dims:
            continue
        if not (vtype == "real" and vkind == "kind_phys"
                and 1 <= len(dims) <= 3):
            continue
        for dim_expr in dims:
            dim_sname = dim_expr.split(":")[-1].strip()
            if dim_sname in seen:
                continue
            seen.add(dim_sname)
            local_name = lookup_strict(dim_sname)
            if local_name is None:
                emsg = (
                    "Rust scheme '{0}' argument '{1}' (standard_name "
                    "'{2}') has dimension standard_name '{3}' which is "
                    "not bound to a scalar in the cap's scope. Hoisted "
                    "dimensions require either a host-registered scalar "
                    "or an explicit scheme argument with that "
                    "standard_name. Add a scalar binding to the host "
                    "metadata (preferred) or to this scheme's "
                    "arg-table."
                ).format(
                    header.title,
                    var.get_prop_value("local_name"),
                    var.get_prop_value("standard_name"),
                    dim_sname,
                )
                raise CCPPError(emsg)
            hoisted.append((dim_sname, local_name))
    return hoisted


def _fortran_ffi_decl(var):
    """Return the bind(C)-interface declaration line for `var`."""
    vtype = var.get_prop_value("type")
    vkind = var.get_prop_value("kind") or None
    intent = var.get_prop_value("intent")
    lname = var.get_prop_value("local_name")
    sname = var.get_prop_value("standard_name")
    dims = var.get_dimensions()

    if dims:
        # Phase 2: 1D, 2D, and 3D arrays of real(kind_phys). The actual
        # array is passed as (c_ptr, d1, ..., dN); the Rust side
        # reassembles it via ccpp_rs::Field{1,2,3}D::from_raw.
        # Per RUST_DESIGN.md §9.1.
        if vtype == "ccpp_constituent_prop_ptr_t":
            # Treated below alongside the scalar DDT case — the opaque-
            # handle path uses (c_ptr, count) which mirrors the array
            # layout but with an integer count instead of explicit
            # extents.
            pass
        elif vtype == "real" and vkind == "kind_phys" and 1 <= len(dims) <= 3:
            # Extents are emitted once each as hoisted scalar args at
            # the head of the bind(C) signature (see
            # _collect_hoisted_dims); the per-array decl is just the
            # opaque pointer to the array data.
            return ["type(c_ptr),     value :: {0}_ptr".format(lname)]
        else:
            emsg = (
                "Rust scheme argument '{0}' (standard_name {1}) has "
                "dimensions {2} of type/kind ({3}/{4}); only 1D, 2D, "
                "and 3D arrays of real(kind_phys) are supported in "
                "Phase 2 (RUST_DESIGN.md §9.1)."
            ).format(lname, sname, dims, vtype, vkind)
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
        # Opaque-handle DDT pass: (c_ptr to array of cprops) + integer
        # count. Rust reassembles via ccpp_rs::ConstituentProps::from_raw.
        # The framework-side façade module ccpp_constituent_prop_ccapi.F90
        # provides bind(C) getter functions that Rust calls back into to
        # access individual property fields. Per RUST_DESIGN.md §7.6.2.
        return [
            "type(c_ptr),     value :: {0}_hdl".format(lname),
            "integer(c_int),  value :: {0}_count".format(lname),
        ]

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
    dims = var.get_dimensions()
    if dims:
        # Arrays and DDTs (cprops handle) are passed by reference via
        # c_loc; no local C-ABI buffer needed.
        return False
    if vtype == "ccpp_constituent_prop_ptr_t":
        return False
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
    dims = var.get_dimensions()
    name = "{0}_{1}".format(title, lname)
    in_scope = lookup_local_name(sname)

    if dims or vtype == "ccpp_constituent_prop_ptr_t":
        # Arrays / DDTs are passed by reference (c_loc) with no marshal.
        return []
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
    vkind = var.get_prop_value("kind") or None
    intent = var.get_prop_value("intent")
    sname = var.get_prop_value("standard_name")
    lname = var.get_prop_value("local_name")
    dims = var.get_dimensions()
    name = "{0}_{1}".format(title, lname)
    in_scope = lookup_local_name(sname)

    if sname == _ERRMSG_SNAME:
        # errmsg expands to two call arguments, joined here so the
        # caller's continuation logic stays linear.
        return "{0}_cbuf, &\n     int(size({0}_cbuf), c_int)".format(name)
    if vtype == "ccpp_constituent_prop_ptr_t":
        # The host-side variable is itself an array of cprops; pass its
        # c_loc plus its size as the (handle, count) pair.
        return ("c_loc({0}), &\n"
                "     int(size({0}), c_int)").format(in_scope)
    if (dims and 1 <= len(dims) <= 3
            and vtype == "real" and vkind == "kind_phys"):
        # Extents are passed once each via the hoisted-dim prefix in
        # write_rust_scheme_call; per-array call site emits only the
        # data pointer.
        return "c_loc({0})".format(in_scope)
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
        "Internal error: no Phase 2 call-site marshaling for "
        "variable '{0}' (type {1}, standard_name {2})".format(lname, vtype, sname)
    )


def _post_marshal_stmts(var, title, errcode_lname, errmsg_lname,
                        lookup_local_name):
    """Return zero or more statements to emit AFTER the bind(C) call."""
    vtype = var.get_prop_value("type")
    intent = var.get_prop_value("intent")
    sname = var.get_prop_value("standard_name")
    lname = var.get_prop_value("local_name")
    dims = var.get_dimensions()
    name = "{0}_{1}".format(title, lname)
    in_scope = lookup_local_name(sname)

    if dims or vtype == "ccpp_constituent_prop_ptr_t":
        # Arrays / DDTs were passed by reference; no unmarshal needed.
        return []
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
