"""Discovery and shallow validation of Rust scheme source files.

The Fortran path uses parse_fortran_file.py to do a full module/parameter
parse and then check_fortran_against_metadata.py to confirm signatures
match. Rust scheme metadata is the contract end-to-end (cargo+linker
will surface any signature mismatch at link time), so the Rust path only
performs a regex sanity check that each .meta scheme entry has a
matching `#[no_mangle] pub extern "C" fn` in the .rs source. The check
catches the common mistake of forgetting to implement (or rename) a
function, with a useful error message rather than a cryptic linker
miss late in the build.
"""

import os
import re

from parse_tools import CCPPError

# Regex that finds `#[no_mangle] pub extern "C" fn <name>(`.
# Allows whitespace/newlines between any two tokens in the attribute
# and the function header, to tolerate the common rustfmt-friendly
# multi-line form:
#     #[no_mangle]
#     pub extern "C" fn rust_demo_init(
_EXPORT_RE = re.compile(
    r'#\s*\[\s*no_mangle\s*\]\s*'
    r'pub\s+extern\s+"C"\s+fn\s+(\w+)\s*\(',
    re.MULTILINE,
)


def find_associated_rust_file(meta_path, source_path):
    """Return the path to the .rs file that pairs with `meta_path`, or
    None if no obvious candidate exists.

    Search order, mirroring the conventions used by Phase 1 schemes:
      1. <source_path>/<base>.rs            (single-file scheme)
      2. <source_path>/src/<base>.rs        (Cargo crate, <base>-named module)
      3. <source_path>/src/lib.rs           (Cargo crate root)

    `<base>` is the metadata file's basename without the `.meta`
    extension. `source_path` is whatever the metadata table reports
    as `fortran_source_path` (which defaults to the .meta file's
    directory; the misleading name is a historical artifact of the
    Fortran-only era and is not changed here for the same byte-for-
    byte-compatibility reason that the rest of the framework's Fortran
    path is left untouched).
    """
    base = os.path.splitext(os.path.basename(meta_path))[0]
    candidates = (
        os.path.join(source_path, base + ".rs"),
        os.path.join(source_path, "src", base + ".rs"),
        os.path.join(source_path, "src", "lib.rs"),
    )
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return None


def verify_rust_exports(rust_src, mtables, logger=None):
    """Confirm that every scheme entry-point declared in `mtables`
    has a `#[no_mangle] pub extern "C" fn <name>` in `rust_src`.

    Raises CCPPError on the first missing entry-point. Logs nothing
    on success (the absence of news is good news; capgen is verbose
    enough already).
    """
    with open(rust_src, "r") as fh:
        content = fh.read()
    exported = set(_EXPORT_RE.findall(content))
    for table in mtables:
        for section in table.sections():
            if section.title not in exported:
                emsg = (
                    f"Rust source {rust_src} does not export "
                    f"`#[no_mangle] pub extern \"C\" fn {section.title}`; "
                    f"required by metadata section [ccpp-arg-table] "
                    f"name = {section.title}"
                )
                raise CCPPError(emsg)
    if logger is not None:
        logger.debug(
            "verify_rust_exports: %d scheme entry-point(s) confirmed in %s",
            sum(len(t.sections()) for t in mtables),
            rust_src,
        )
