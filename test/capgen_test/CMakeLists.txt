
#------------------------------------------------------------------------------
#
# Create list of SCHEME_FILES, HOST_FILES, and SUITE_FILES
# Paths should be relative to CMAKE_SOURCE_DIR (this file's directory)
#
#------------------------------------------------------------------------------
set(SCHEME_FILES       "setup_coeffs" "temp_set" "temp_adjust" "temp_calc_adjust")
set(SUITE_SCHEME_FILES "make_ddt" "environ_conditions" "temp_kinds")
set(HOST_FILES         "test_host_data" "test_host_mod")
set(SUITE_FILES        "ddt_suite.xml" "temp_suite.xml" "rust_test_suite.xml")
set(KIND_TYPE          "kind_phys=REAL64")

# Rust scheme fixture for the rust_test_suite. Carried as a separate
# list because Rust schemes have no .F90 source: the .meta declares
# `language = rust`, the .rs file satisfies capgen's regex sanity
# check (verify_rust_exports), and the actual FFI symbol is provided
# by a hand-written C stub so the framework's test toolchain does not
# need rustc/cargo. The capgen-emitted bind(C) cap is then compile-
# tested by CAPGEN_TESTLIB below — that step catches the two classes
# of bug (missing `use` modules, malformed call-site continuations)
# that text-diff-only golden harnesses cannot.
set(RUST_SCHEME_META_FILES "tiny_rust.meta")
set(RUST_STUB_C_FILES      "tiny_rust_stub.c")

# HOST is the name of the executable we will build.
# We assume there are files ${HOST}.meta and ${HOST}.F90 in CMAKE_SOURCE_DIR
set(HOST "test_host")

# By default, generated caps go in ccpp subdir
set(CCPP_CAP_FILES "${CMAKE_CURRENT_BINARY_DIR}/ccpp")

# Create lists for Fortran and meta data files from file names
# Fortran files are not all in one directory
set(SCHEME_FORTRAN_FILES "")
foreach(sfile ${SCHEME_FILES})
  find_file(fort_file "${sfile}.F90" NO_CACHE
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}/source_dir1
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}/source_dir2)
  list(APPEND SCHEME_FORTRAN_FILES ${fort_file})
  unset(fort_file)
endforeach()
find_file(fort_file "ddt2.F90" NO_CACHE
          HINTS ${CMAKE_CURRENT_SOURCE_DIR})
list(APPEND SCHEME_FORTRAN_FILES ${fort_file})
unset(fort_file)
list(TRANSFORM SCHEME_FILES       APPEND ".meta" OUTPUT_VARIABLE SCHEME_META_FILES)
set(SUITE_SCHEME_FORTRAN_FILES "")
foreach(sfile ${SUITE_SCHEME_FILES})
  find_file(fort_file "${sfile}.F90" NO_CACHE
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}/source_dir1
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}/source_dir2
            HINTS ${CMAKE_CURRENT_SOURCE_DIR}/adjust)
  list(APPEND SUITE_SCHEME_FORTRAN_FILES ${fort_file})
  unset(fort_file)
endforeach()

list(TRANSFORM SUITE_SCHEME_FILES APPEND ".meta" OUTPUT_VARIABLE SUITE_SCHEME_META_FILES)
list(TRANSFORM HOST_FILES         APPEND ".F90"  OUTPUT_VARIABLE CAPGEN_HOST_FORTRAN_FILES)
list(TRANSFORM HOST_FILES         APPEND ".meta" OUTPUT_VARIABLE CAPGEN_HOST_METADATA_FILES)

list(APPEND CAPGEN_HOST_METADATA_FILES "${HOST}.meta")

ccpp_capgen(CAPGEN_DEBUG ON
            VERBOSITY ${CCPP_VERBOSITY}
            HOSTFILES ${CAPGEN_HOST_METADATA_FILES}
            SCHEMEFILES ${SCHEME_META_FILES} ${SUITE_SCHEME_META_FILES} ${RUST_SCHEME_META_FILES}
            SUITES ${SUITE_FILES}
            HOST_NAME ${HOST}
            KIND_TYPES ${KIND_TYPES}
            OUTPUT_ROOT "${CCPP_CAP_FILES}")

# Retrieve the list of Fortran files required for test host from datatable.xml and set to CCPP_CAPS_LIST
ccpp_datafile(DATATABLE "${CCPP_CAP_FILES}/datatable.xml"
              REPORT_NAME "--ccpp-files")

# Create test host library.
#
# The Rust stub (RUST_STUB_C_FILES) and the `ccpp_rust_kinds` Fortran
# stub (stubs/ccpp_rust_kinds.F90) are added unconditionally: capgen
# now produces a cap for rust_test_suite.xml whose bind(C) interface
# block references both, so omitting them would break the link.
# Build-time compile of the rust_test_suite cap is the verification
# (no separate ctest target needed — capgen_host_integration's prereq
# graph includes CAPGEN_TESTLIB).
add_library(CAPGEN_TESTLIB OBJECT ${SCHEME_FORTRAN_FILES}
                                  ${SUITE_SCHEME_FORTRAN_FILES}
                                  ${CAPGEN_HOST_FORTRAN_FILES}
                                  ${RUST_STUB_C_FILES}
                                  ${CMAKE_CURRENT_SOURCE_DIR}/stubs/ccpp_rust_kinds.F90
                                  ${CMAKE_SOURCE_DIR}/src/ccpp_constituent_prop_ccapi.F90
                                  ${CCPP_CAPS_LIST})
# Generated rust_test_suite cap uses ccpp_rs_marshal_mod, which lives
# in the ccpp_framework static library. Linking propagates the
# INTERFACE_INCLUDE_DIRECTORIES so the .mod file is on the compile
# path for CAPGEN_TESTLIB's Rust-cap source files.
target_link_libraries(CAPGEN_TESTLIB PRIVATE ccpp_framework)

# Setup test executable with needed dependencies
add_executable(capgen_host_integration test_capgen_host_integration.F90 ${HOST}.F90)
if(OPENMP)
  target_link_libraries(capgen_host_integration PRIVATE OpenMP::OpenMP_Fortran)
endif()
target_link_libraries(capgen_host_integration PRIVATE CAPGEN_TESTLIB test_utils)
target_include_directories(capgen_host_integration PRIVATE "$<TARGET_PROPERTY:test_utils,BINARY_DIR>")

# Add executable to be called with ctest
add_test(NAME ctest_capgen_host_integration_omp1
         COMMAND capgen_host_integration)

add_test(NAME ctest_capgen_host_integration_omp2
         COMMAND capgen_host_integration)

set_tests_properties(ctest_capgen_host_integration_omp1
    PROPERTIES
    ENVIRONMENT "OMP_NUM_THREADS=1"
)

set_tests_properties(ctest_capgen_host_integration_omp2
    PROPERTIES
    ENVIRONMENT "OMP_NUM_THREADS=2"
)

