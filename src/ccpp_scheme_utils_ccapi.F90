!>
!! @brief bind(C) façade exposing `ccpp_scheme_utils` helpers to Rust
!!        CCPP schemes.
!!
!! Currently exposes a single function,
!! `ccpp_scheme_constituent_index`, wrapping `ccpp_constituent_index`.
!! Rust schemes pass a NUL-padded standard_name buffer; the façade
!! unmarshals it into a Fortran string, calls the Fortran lookup, and
!! returns the resulting index plus errcode/errmsg. The lookup is
!! keyed off the module-private `constituent_obj` pointer initialized
!! at host-side framework init (`ccpp_initialize_constituent_ptr`);
!! no opaque handle is needed at the FFI boundary.
!!
!! Failure-path contract: if the standard_name is not registered,
!! `ccpp_constituent_index` returns a non-zero errcode AND sets
!! `const_index = int_unassigned`. The façade returns whatever value
!! the type-bound `const_index` produced (typically the
!! int_unassigned sentinel on failure). Rust callers interpret a
!! non-zero errcode as a hard error; the index value on the failure
!! branch is not meaningful.
!!
!! Build-dependency note: same as `ccpp_constituent_prop_ccapi` —
!! uses only `ccpp_kinds` (always generated) and the always-present
!! `ccpp_scheme_utils` + `ccpp_rs_marshal_mod`. Registered as a CCPP
!! utility file (`scripts/ccpp_datafile.py:_add_generated_files`) so
!! it compiles into every CCPP build, not just Rust-bearing ones.
!<
module ccpp_scheme_utils_ccapi

   use iso_c_binding, only: c_int, c_char
   use ccpp_scheme_utils,   only: ccpp_constituent_index
   use ccpp_rs_marshal_mod, only: ccpp_rs_marshal_string, &
                                  ccpp_rs_unmarshal_string

   implicit none
   private

   public :: ccpp_scheme_constituent_index

contains

   !>
   !! Look up the model index of a constituent by standard name.
   !! name/name_len give a NUL-padded c_char buffer (Rust side).
   !! On success, idx_out is set to the (1-based) Fortran index and
   !! the return value (errcode) is 0. On failure, errcode is the
   !! non-zero code from `ccpp_constituent_index` and idx_out holds
   !! the int_unassigned sentinel; errmsg is marshaled into the
   !! Rust-supplied NUL-terminated buffer.
   !<
   function ccpp_scheme_constituent_index(name, name_len, &
                                          idx_out, &
                                          errmsg, errmsg_len) result(errcode) &
        bind(C, name="ccpp_scheme_constituent_index")
      character(kind=c_char), dimension(*) :: name
      integer(c_int), value                :: name_len
      integer(c_int)                       :: idx_out
      character(kind=c_char), dimension(*) :: errmsg
      integer(c_int), value                :: errmsg_len
      integer(c_int)                       :: errcode

      character(len=256) :: f_name
      integer            :: f_const_index
      integer            :: f_errcode
      character(len=512) :: f_errmsg

      if (name_len > 0) then
         call ccpp_rs_unmarshal_string(name(1:name_len), f_name)
      else
         f_name = ''
      end if

      call ccpp_constituent_index(trim(f_name), f_const_index, &
                                  f_errcode, f_errmsg)

      idx_out = int(f_const_index, c_int)
      errcode = int(f_errcode, c_int)
      if (errmsg_len > 0) then
         call ccpp_rs_marshal_string(trim(f_errmsg), errmsg(1:errmsg_len))
      end if
   end function ccpp_scheme_constituent_index

end module ccpp_scheme_utils_ccapi
