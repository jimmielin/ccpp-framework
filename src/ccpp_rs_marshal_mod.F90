!>
!! @brief Helpers used by capgen-emitted Rust scheme caps to marshal
!!        Fortran character(len=*) arguments into c_char buffers and
!!        back.
!!
!! Fortran character dummies carry a hidden length whose position and
!! type are compiler-dependent; passing them across `bind(C)` is a
!! portability bomb. The capgen-emitted cap therefore allocates a
!! fixed-size `character(kind=c_char,len=1)` buffer for every
!! character argument of a Rust scheme, marshals into / out of it via
!! these helpers, and passes the buffer + length pair to Rust as
!! `(*const c_char, c_int)` (Phase 1 scope: only intent(out) errmsg
!! is exercised; the contract supports intent(in)/inout too).
!!
!! Ownership: the buffer is always Fortran-owned. Rust writes into it
!! and may NUL-terminate; Fortran reads back up to the first NUL,
!! space-pads the rest. RUST_DESIGN.md §7.4.
!<
module ccpp_rs_marshal_mod

   use iso_c_binding, only: c_char, c_null_char

   implicit none
   private

   public :: ccpp_rs_marshal_string
   public :: ccpp_rs_unmarshal_string

contains

   !>
   !! Copy `f_str` into `c_buf`, NUL-terminating the byte after the
   !! last copied character. Truncates silently if `f_str` is longer
   !! than `size(c_buf) - 1` so a single NUL byte always fits at the
   !! end. The remaining trailing bytes are also set to NUL so the
   !! Rust side never observes uninitialized memory in the buffer.
   !<
   subroutine ccpp_rs_marshal_string(f_str, c_buf)
      character(len=*),             intent(in)  :: f_str
      character(kind=c_char,len=1), intent(out) :: c_buf(:)
      integer :: i, n

      n = min(len(f_str), size(c_buf) - 1)
      do i = 1, n
         c_buf(i) = f_str(i:i)
      end do
      do i = n + 1, size(c_buf)
         c_buf(i) = c_null_char
      end do
   end subroutine ccpp_rs_marshal_string

   !>
   !! Copy `c_buf` into `f_str`, stopping at the first NUL byte and
   !! space-padding the remainder of `f_str`. Tolerates buffers with
   !! no NUL (treats them as exactly `size(c_buf)` characters long,
   !! still capped by `len(f_str)`).
   !<
   subroutine ccpp_rs_unmarshal_string(c_buf, f_str)
      character(kind=c_char,len=1), intent(in)  :: c_buf(:)
      character(len=*),             intent(out) :: f_str
      integer :: i, n

      f_str = ''
      n = min(size(c_buf), len(f_str))
      do i = 1, n
         if (c_buf(i) == c_null_char) exit
         f_str(i:i) = c_buf(i)
      end do
   end subroutine ccpp_rs_unmarshal_string

end module ccpp_rs_marshal_mod
