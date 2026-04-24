!>
!! @brief Test-only stub for ccpp_rust_kinds.F90.
!!
!! In production builds CAM-SIMA's `cime_config/gen_rust_kinds.py`
!! emits this module at build time, choosing `c_double` or `c_float`
!! to match the configured `kind_phys`. The capgen integration tests
!! in this directory don't run under CIME, so this hand-maintained
!! stub stands in. It hardcodes `c_double` because every fixture in
!! the test tree builds with `kind_phys = REAL64`.
!!
!! Per RUST_DESIGN.md §7.2 + §11.2. CP-C of the Phase 1 plan.
!!
!! DO NOT check the production-emitted `ccpp_rust_kinds.F90` into
!! version control under any circumstances — it is build-time
!! generated and varies with `CAM_KIND_PHYS`. This stub stays under
!! `test/capgen_test/stubs/` for that reason.
!<
module ccpp_rust_kinds

   use iso_c_binding, only: c_double

   implicit none
   public

   integer, parameter :: c_kind_phys = c_double

end module ccpp_rust_kinds
