module fixture_host

   implicit none
   private

   public :: col_start, col_end, host_int_in, host_int_mid, host_int_out
   public :: errmsg, errflg

!> \section arg_table_fixture_host  Argument Table
!! \htmlinclude arg_table_fixture_host.html
!!
   integer            :: col_start
   integer            :: col_end
   integer            :: host_int_in
   integer            :: host_int_mid
   integer            :: host_int_out
   character(len=512) :: errmsg
   integer            :: errflg

end module fixture_host
