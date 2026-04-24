!
! This work (Common Community Physics Package Framework), identified by
! NOAA, NCAR, CU/CIRES, is free of known copyright restrictions and is
! placed in the public domain.
!
! THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
! IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
! FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
! THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
! IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
! CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

!>
!! @brief Auto-generated CCPP Suite Cap for fixture_suite
!!
!
module ccpp_fixture_suite_cap

  use ccpp_kinds
  use ccpp_constituent_prop_mod, only: ccpp_constituent_properties_t

  implicit none
  private

  ! Suite interfaces
  
  character(len=16) :: ccpp_suite_state = 'uninitialized'
  
  public :: fixture_suite_register
  public :: fixture_suite_initialize
  public :: fixture_suite_timestep_initial
  public :: fixture_suite_physics
  public :: fixture_suite_timestep_final
  public :: fixture_suite_finalize
  ! Public interfaces for handling constituents
  ! Return the number of constituents for this suite
  public :: suite_constituents_num_consts
  ! Return the name of a constituent
  public :: suite_constituents_const_name
  ! Copy the data for a constituent
  public :: suite_constituents_copy_const
  ! Private constituent module data
  logical, private :: ccpp_constituents_initialized = .false.
  ! Private interface for constituents
  private :: ccpp_create_constituent_array
  
  ! Private suite variables

contains
  
  subroutine fixture_suite_register(errflg, errmsg)
  

    ! Dummy arguments
    integer,            intent(out)   :: errflg
    character(len=512), intent(out)   :: errmsg

    ! Initialize ccpp error handling
    errflg = 0
    errmsg = ''
    
    ! Output threaded region check
#ifdef _OPENMP
    if (omp_get_thread_num() > 1) then
      errflg = 1
      errmsg = "Cannot call register routine from a threaded region"
      return
    end if
#endif
    ! Check state machine
    if (trim(ccpp_suite_state) /= 'uninitialized') then
      errflg = 1
      write(errmsg, '(3a)') "Invalid initial CCPP state, '", trim(ccpp_suite_state), &
          "' in fixture_suite_register"
      return
    end if
    ! Set horizontal loop extent
    
    ! Allocate local arrays
    ! Suite state does not change
  
  end subroutine fixture_suite_register
  
  ! ========================================================================
  
  
  subroutine fixture_suite_initialize(errflg, errmsg, int_in, int_out, int_out1)
  
    use, intrinsic :: iso_c_binding, only: c_int, c_bool, c_char, c_null_char, c_loc, c_ptr
    use ccpp_rust_kinds,     only: c_kind_phys
    use ccpp_rs_marshal_mod, only: ccpp_rs_marshal_string, ccpp_rs_unmarshal_string

    ! Rust scheme bind(C) interfaces
    interface
      function rust_a_init_c(int_in, int_out, errmsg_buf, errmsg_len) result(errflg) &
      bind(C, name="rust_a_init")
        import :: c_int, c_bool, c_char, c_ptr, c_kind_phys
        integer(c_int), value :: int_in
        integer(c_int), intent(out) :: int_out
        character(kind=c_char), dimension(*), intent(inout) :: errmsg_buf
        integer(c_int),                       value         :: errmsg_len
        integer(c_int) :: errflg
      end function rust_a_init_c
      function rust_b_init_c(int_in, int_out, errmsg_buf, errmsg_len) result(errflg) &
      bind(C, name="rust_b_init")
        import :: c_int, c_bool, c_char, c_ptr, c_kind_phys
        integer(c_int), value :: int_in
        integer(c_int), intent(out) :: int_out
        character(kind=c_char), dimension(*), intent(inout) :: errmsg_buf
        integer(c_int),                       value         :: errmsg_len
        integer(c_int) :: errflg
      end function rust_b_init_c
    end interface

    ! Dummy arguments
    integer,            intent(out)   :: errflg
    character(len=512), intent(out)   :: errmsg
    integer,            intent(in)    :: int_in
    integer,            intent(inout) :: int_out
    integer,            intent(out)   :: int_out1
    ! Local FFI buffers for Rust schemes
    ! Local buffers for FFI marshaling of Rust scheme rust_a_init
    integer(c_int) :: rust_a_init_int_out_c
    character(kind=c_char,len=1), target :: rust_a_init_errmsg_cbuf(513)
    ! Local buffers for FFI marshaling of Rust scheme rust_b_init
    integer(c_int) :: rust_b_init_int_out_c
    character(kind=c_char,len=1), target :: rust_b_init_errmsg_cbuf(513)

    ! Initialize ccpp error handling
    errflg = 0
    errmsg = ''
    
    ! Output threaded region check
#ifdef _OPENMP
    if (omp_get_thread_num() > 1) then
      errflg = 1
      errmsg = "Cannot call initialize routine from a threaded region"
      return
    end if
#endif
    ! Check state machine
    if (trim(ccpp_suite_state) /= 'uninitialized') then
      errflg = 1
      write(errmsg, '(3a)') "Invalid initial CCPP state, '", trim(ccpp_suite_state), &
          "' in fixture_suite_initialize"
      return
    end if
    ! Set horizontal loop extent
    
    ! Allocate local arrays
    
    ! Allocate suite_vars
    
    ! ---- Rust scheme: rust_a_init ----
    if (errflg == 0) then
      ! Marshal arguments into C ABI types
      call ccpp_rs_marshal_string('', rust_a_init_errmsg_cbuf)
      
      ! Call Rust scheme
      errflg = rust_a_init_c( &
      int(int_in, c_int), &
      rust_a_init_int_out_c, &
      rust_a_init_errmsg_cbuf, &
      int(size(rust_a_init_errmsg_cbuf), c_int)
      )
      
      ! Unmarshal C ABI outputs back to host types
      int_out = int(rust_a_init_int_out_c)
      if (errflg /= 0) then
      call ccpp_rs_unmarshal_string(rust_a_init_errmsg_cbuf, errmsg)
      end if
    end if
    
    ! ---- Rust scheme: rust_b_init ----
    if (errflg == 0) then
      ! Marshal arguments into C ABI types
      call ccpp_rs_marshal_string('', rust_b_init_errmsg_cbuf)
      
      ! Call Rust scheme
      errflg = rust_b_init_c( &
      int(int_out, c_int), &
      rust_b_init_int_out_c, &
      rust_b_init_errmsg_cbuf, &
      int(size(rust_b_init_errmsg_cbuf), c_int)
      )
      
      ! Unmarshal C ABI outputs back to host types
      int_out1 = int(rust_b_init_int_out_c)
      if (errflg /= 0) then
      call ccpp_rs_unmarshal_string(rust_b_init_errmsg_cbuf, errmsg)
      end if
    end if
    ccpp_suite_state = 'initialized'
  
  end subroutine fixture_suite_initialize
  
  ! ========================================================================
  
  
  subroutine fixture_suite_timestep_initial(errflg, errmsg)
  

    ! Dummy arguments
    integer,            intent(out)   :: errflg
    character(len=512), intent(out)   :: errmsg

    ! Initialize ccpp error handling
    errflg = 0
    errmsg = ''
    
    ! Output threaded region check
#ifdef _OPENMP
    if (omp_get_thread_num() > 1) then
      errflg = 1
      errmsg = "Cannot call timestep_initial routine from a threaded region"
      return
    end if
#endif
    ! Check state machine
    if (trim(ccpp_suite_state) /= 'initialized') then
      errflg = 1
      write(errmsg, '(3a)') "Invalid initial CCPP state, '", trim(ccpp_suite_state), &
          "' in fixture_suite_timestep_initial"
      return
    end if
    ! Set horizontal loop extent
    
    ! Allocate local arrays
    
    ! Allocate suite_vars
    ccpp_suite_state = 'in_time_step'
  
  end subroutine fixture_suite_timestep_initial
  
  ! ========================================================================
  
  
  subroutine fixture_suite_physics(errflg, errmsg)
  

    ! Dummy arguments
    integer,            intent(out)   :: errflg
    character(len=512), intent(out)   :: errmsg

    ! Initialize ccpp error handling
    errflg = 0
    errmsg = ''
    
    ! Check state machine
    if (trim(ccpp_suite_state) /= 'in_time_step') then
      errflg = 1
      write(errmsg, '(3a)') "Invalid initial CCPP state, '", trim(ccpp_suite_state), &
          "' in fixture_suite_physics"
      return
    end if
    ! Set horizontal loop extent
    
    ! Allocate local arrays
    
    if (errflg == 0) then
      
      
    
    end if
    
    if (errflg == 0) then
      
      
    
    end if
    ! Suite state does not change
  
  end subroutine fixture_suite_physics
  
  ! ========================================================================
  
  
  subroutine fixture_suite_timestep_final(errflg, errmsg)
  

    ! Dummy arguments
    integer,            intent(out)   :: errflg
    character(len=512), intent(out)   :: errmsg

    ! Initialize ccpp error handling
    errflg = 0
    errmsg = ''
    
    ! Output threaded region check
#ifdef _OPENMP
    if (omp_get_thread_num() > 1) then
      errflg = 1
      errmsg = "Cannot call timestep_final routine from a threaded region"
      return
    end if
#endif
    ! Check state machine
    if (trim(ccpp_suite_state) /= 'in_time_step') then
      errflg = 1
      write(errmsg, '(3a)') "Invalid initial CCPP state, '", trim(ccpp_suite_state), &
          "' in fixture_suite_timestep_final"
      return
    end if
    ! Set horizontal loop extent
    
    ! Allocate local arrays
    ccpp_suite_state = 'initialized'
  
  end subroutine fixture_suite_timestep_final
  
  ! ========================================================================
  
  
  subroutine fixture_suite_finalize(errflg, errmsg)
  

    ! Dummy arguments
    integer,            intent(out)   :: errflg
    character(len=512), intent(out)   :: errmsg

    ! Initialize ccpp error handling
    errflg = 0
    errmsg = ''
    
    ! Output threaded region check
#ifdef _OPENMP
    if (omp_get_thread_num() > 1) then
      errflg = 1
      errmsg = "Cannot call finalize routine from a threaded region"
      return
    end if
#endif
    ! Check state machine
    if (trim(ccpp_suite_state) /= 'initialized') then
      errflg = 1
      write(errmsg, '(3a)') "Invalid initial CCPP state, '", trim(ccpp_suite_state), &
          "' in fixture_suite_finalize"
      return
    end if
    ! Set horizontal loop extent
    
    ! Allocate local arrays
    ccpp_suite_state = 'uninitialized'
  
  end subroutine fixture_suite_finalize
  
  ! ========================================================================
  
  subroutine ccpp_create_constituent_array(errmsg, errflg)
    ! Allocate and fill the constituent property array
    !    for this suite
    ! Dummy arguments
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg
    errmsg = ''
    errflg = 0
    ccpp_constituents_initialized = .true.
  end subroutine ccpp_create_constituent_array

  
  ! ========================================================================
  
  integer function suite_constituents_num_consts(errmsg, errflg)
    ! Return the number of constituents for this suite
    ! Dummy arguments
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg
    errmsg = ''
    errflg = 0
    ! Make sure that our constituent array is initialized
    if (.not. ccpp_constituents_initialized) then
      call ccpp_create_constituent_array(errflg=errflg, errmsg=errmsg)
    end if
    suite_constituents_num_consts = 0
  end function suite_constituents_num_consts
  
  ! ========================================================================
  
  subroutine suite_constituents_const_name(index, name_out, errmsg, errflg)
    ! Return the name of constituent, <index>
    ! Dummy arguments
    integer,            intent(in)    :: index
    character(len=*),   intent(out)   :: name_out
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    errflg = 0
    errmsg = ''
    ! Make sure that our constituent array is initialized
    if (.not. ccpp_constituents_initialized) then
      errflg = 1
      errmsg = "constituent properties not initialized for suite, fixture_suite"
    end if
    errflg = 1
    write(errmsg, '(a,i0,a)') 'ERROR: suite_constituents, has no constituents'
  end subroutine suite_constituents_const_name
  
  ! ========================================================================
  
  subroutine suite_constituents_copy_const(index, cnst_out, errmsg, errflg)
    ! Copy the data for a constituent
    ! Dummy arguments
    integer,            intent(in)    :: index
    type(ccpp_constituent_properties_t), intent(out)     :: cnst_out
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    errflg = 0
    errmsg = ''
    ! Make sure that our constituent array is initialized
    if (.not. ccpp_constituents_initialized) then
      errflg = 1
      errmsg = "constituent properties not initialized for suite, fixture_suite"
    end if
    errflg = 1
    write(errmsg, '(a,i0,a)') 'ERROR: suite_constituents, has no constituents'
  end subroutine suite_constituents_copy_const

end module ccpp_fixture_suite_cap
