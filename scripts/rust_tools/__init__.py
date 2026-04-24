"""Tools for parsing and validating Rust scheme sources.

The capgen pipeline branches on `MetadataTable.language`. When a metadata
table declares `language = rust`, the modules in this package replace the
Fortran-source discovery and signature-check helpers used for traditional
Fortran schemes.
"""

from rust_tools.parse_rust_file import (find_associated_rust_file,
                                         verify_rust_exports)

__all__ = ["find_associated_rust_file", "verify_rust_exports"]
