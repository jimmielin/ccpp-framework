module tiny_fortran

   implicit none
   private

   public :: tiny_fortran_init

contains

   !> \section arg_table_tiny_fortran_init  Argument Table
   !! \htmlinclude arg_table_tiny_fortran_init.html
   !!
   subroutine tiny_fortran_init(int_in, int_out, errmsg, errflg)
      integer,            intent(in)  :: int_in
      integer,            intent(out) :: int_out
      character(len=512), intent(out) :: errmsg
      integer,            intent(out) :: errflg

      int_out = int_in + 1
      errmsg  = ''
      errflg  = 0
   end subroutine tiny_fortran_init

end module tiny_fortran
