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
!! @brief Auto-generated cap for fixture_host calls to CCPP API
!!
!
module fixture_host_ccpp_cap

  use ccpp_kinds
  use ccpp_constituent_prop_mod, only: ccpp_model_constituents_t
  use ccpp_constituent_prop_mod, only: ccpp_constituent_properties_t

  implicit none
  private

  ! Public Interfaces
  public :: fixture_host_ccpp_physics_timestep_initial
  public :: fixture_host_ccpp_physics_timestep_final
  public :: fixture_host_ccpp_physics_initialize
  public :: fixture_host_ccpp_physics_finalize
  public :: fixture_host_ccpp_physics_register
  public :: fixture_host_ccpp_physics_run
  public :: ccpp_physics_suite_list
  public :: ccpp_physics_suite_part_list
  public :: ccpp_physics_suite_variables
  public :: ccpp_physics_suite_schemes
  public :: fixture_host_ccpp_register_constituents
  public :: fixture_host_ccpp_initialize_constituents
  public :: fixture_host_ccpp_number_constituents
  public :: fixture_host_ccpp_is_scheme_constituent
  public :: fixture_host_ccpp_gather_constituents
  public :: fixture_host_ccpp_update_constituents
  public :: fixture_host_ccpp_deallocate_dynamic_constituents
  public :: fixture_host_constituents_array
  public :: fixture_host_advected_constituents_array
  public :: fixture_host_model_const_properties
  public :: fixture_host_const_get_index

  ! Private module variables
  type(ccpp_model_constituents_t), target                      :: fixture_host_constituents_obj
  type(ccpp_constituent_properties_t), allocatable, target :: &
      fixture_suite_dynamic_constituents(:)
  character(len=0) :: fixture_host_model_const_stdnames(0)
  integer :: fixture_host_model_const_indices(0) = -1

contains
  
  subroutine fixture_host_ccpp_physics_timestep_initial(suite_name, host_int_in, host_int_mid, &
      host_int_out, errmsg, errflg)
  
    use ccpp_fixture_suite_cap,    only: fixture_suite_timestep_initial
  
    character(len=*),   intent(in)    :: suite_name
    integer,            intent(inout) :: host_int_in
    integer,            intent(inout) :: host_int_mid
    integer,            intent(inout) :: host_int_out
    character(len=512), intent(inout) :: errmsg
    integer,            intent(inout) :: errflg

    errflg = 0
    errmsg = ""
    if (trim(suite_name) == 'fixture_suite') then
      call fixture_suite_timestep_initial(errflg=errflg, errmsg=errmsg)
    else
      write(errmsg, '(3a)')"No suite named ", trim(suite_name), "found"
      errflg = 1
    end if
  
  end subroutine fixture_host_ccpp_physics_timestep_initial
  
  
  subroutine fixture_host_ccpp_physics_timestep_final(suite_name, host_int_in, host_int_mid, &
      host_int_out, errmsg, errflg)
  
    use ccpp_fixture_suite_cap,    only: fixture_suite_timestep_final
  
    character(len=*),   intent(in)    :: suite_name
    integer,            intent(inout) :: host_int_in
    integer,            intent(inout) :: host_int_mid
    integer,            intent(inout) :: host_int_out
    character(len=512), intent(inout) :: errmsg
    integer,            intent(inout) :: errflg

    errflg = 0
    errmsg = ""
    if (trim(suite_name) == 'fixture_suite') then
      call fixture_suite_timestep_final(errflg=errflg, errmsg=errmsg)
    else
      write(errmsg, '(3a)')"No suite named ", trim(suite_name), "found"
      errflg = 1
    end if
  
  end subroutine fixture_host_ccpp_physics_timestep_final
  
  
  subroutine fixture_host_ccpp_physics_initialize(suite_name, host_int_in, host_int_mid, &
      host_int_out, errmsg, errflg)
  
    use ccpp_fixture_suite_cap,    only: fixture_suite_initialize
  
    character(len=*),   intent(in)    :: suite_name
    integer,            intent(inout) :: host_int_in
    integer,            intent(inout) :: host_int_mid
    integer,            intent(inout) :: host_int_out
    character(len=512), intent(inout) :: errmsg
    integer,            intent(inout) :: errflg

    errflg = 0
    errmsg = ""
    if (trim(suite_name) == 'fixture_suite') then
      call fixture_suite_initialize(errflg=errflg, errmsg=errmsg, int_in=host_int_in, &
          int_mid=host_int_mid, int_out=host_int_out)
    else
      write(errmsg, '(3a)')"No suite named ", trim(suite_name), "found"
      errflg = 1
    end if
  
  end subroutine fixture_host_ccpp_physics_initialize
  
  
  subroutine fixture_host_ccpp_physics_finalize(suite_name, host_int_in, host_int_mid, &
      host_int_out, errmsg, errflg)
  
    use ccpp_fixture_suite_cap,    only: fixture_suite_finalize
  
    character(len=*),   intent(in)    :: suite_name
    integer,            intent(inout) :: host_int_in
    integer,            intent(inout) :: host_int_mid
    integer,            intent(inout) :: host_int_out
    character(len=512), intent(inout) :: errmsg
    integer,            intent(inout) :: errflg

    errflg = 0
    errmsg = ""
    if (trim(suite_name) == 'fixture_suite') then
      call fixture_suite_finalize(errflg=errflg, errmsg=errmsg)
    else
      write(errmsg, '(3a)')"No suite named ", trim(suite_name), "found"
      errflg = 1
    end if
  
  end subroutine fixture_host_ccpp_physics_finalize
  
  
  subroutine fixture_host_ccpp_physics_register(suite_name, host_int_in, host_int_mid, &
      host_int_out, errmsg, errflg)
  
    use ccpp_fixture_suite_cap,    only: fixture_suite_register
  
    character(len=*),   intent(in)    :: suite_name
    integer,            intent(inout) :: host_int_in
    integer,            intent(inout) :: host_int_mid
    integer,            intent(inout) :: host_int_out
    character(len=512), intent(inout) :: errmsg
    integer,            intent(inout) :: errflg

    errflg = 0
    errmsg = ""
    if (trim(suite_name) == 'fixture_suite') then
      call fixture_suite_register(errflg=errflg, errmsg=errmsg)
      if (errflg /= 0) then
        return
      end if
      ! Suite does not return dynamic constituents; allocate to zero
      allocate(fixture_suite_dynamic_constituents(0 ))
    else
      write(errmsg, '(3a)')"No suite named ", trim(suite_name), "found"
      errflg = 1
    end if
  
  end subroutine fixture_host_ccpp_physics_register
  
  
  subroutine fixture_host_ccpp_physics_run(suite_name, suite_part, col_start, col_end, &
      host_int_in, host_int_mid, host_int_out, errmsg, errflg)
  
    use ccpp_fixture_suite_cap,    only: fixture_suite_physics
  
    character(len=*),   intent(in)    :: suite_name
    character(len=*),   intent(in)    :: suite_part
    integer,            intent(in)    :: col_start
    integer,            intent(in)    :: col_end
    integer,            intent(inout) :: host_int_in
    integer,            intent(inout) :: host_int_mid
    integer,            intent(inout) :: host_int_out
    character(len=512), intent(inout) :: errmsg
    integer,            intent(inout) :: errflg

    errflg = 0
    errmsg = ""
    if (trim(suite_name) == 'fixture_suite') then
      if (trim(suite_part) == 'physics') then
        call fixture_suite_physics(errflg=errflg, errmsg=errmsg)
      else
        write(errmsg, '(3a)')"No suite part named ", trim(suite_part), &
            " found in suite fixture_suite"
        errflg = 1
      end if
    else
      write(errmsg, '(3a)')"No suite named ", trim(suite_name), "found"
      errflg = 1
    end if
  
  end subroutine fixture_host_ccpp_physics_run
  
  subroutine ccpp_physics_suite_list(suites)
    character(len=*), allocatable, intent(out)   :: suites(:)
    
    allocate(suites(1))
    suites(1) = 'fixture_suite'
  end subroutine ccpp_physics_suite_list

  subroutine ccpp_physics_suite_part_list(suite_name, part_list, errmsg, errflg)
    character(len=*),              intent(in)    :: suite_name
    character(len=*), allocatable, intent(out)   :: part_list(:)
    character(len=512),            intent(out)   :: errmsg
    integer,                       intent(out)   :: errflg
    errflg = 0
    errmsg = ''
    if(trim(suite_name) == 'fixture_suite') then
      allocate(part_list(1))
      part_list(1) = 'physics'
    else
      write(errmsg, '(3a)')'No suite named ', trim(suite_name), ' found'
      errflg = 1
    end if
  end subroutine ccpp_physics_suite_part_list
  
  subroutine ccpp_physics_suite_variables(suite_name, variable_list, errmsg, errflg, input_vars, &
      output_vars, struct_elements)
    ! Dummy arguments
    character(len=*),              intent(in)    :: suite_name
    character(len=*), allocatable, intent(out)   :: variable_list(:)
    character(len=512),            intent(out)   :: errmsg
    integer,                       intent(out)   :: errflg
    logical, optional,             intent(in)    :: input_vars
    logical, optional,             intent(in)    :: output_vars
    logical, optional,             intent(in)    :: struct_elements
    ! Local variables
    logical                                   :: input_vars_use
    logical                                   :: output_vars_use
    logical                                   :: struct_elements_use
    integer                                   :: num_vars

    errflg = 0
    errmsg = ''
    if (present(input_vars)) then
      input_vars_use = input_vars
    else
      input_vars_use = .true.
    end if
    if (present(output_vars)) then
      output_vars_use = output_vars
    else
      output_vars_use = .true.
    end if
    if (present(struct_elements)) then
      struct_elements_use = struct_elements
    else
      struct_elements_use = .true.
    end if
    if(trim(suite_name) == 'fixture_suite') then
      if (input_vars_use .and. output_vars_use) then
        num_vars = 5
      else if (input_vars_use) then
        num_vars = 2
      else if (output_vars_use) then
        num_vars = 4
      else
        num_vars = 0
      end if
      allocate(variable_list(num_vars))
      if (input_vars_use .or. output_vars_use) then
        variable_list(1) = 'fixture_int_mid'
        num_vars = 1
      end if
      if (input_vars_use) then
        variable_list(num_vars + 1) = 'fixture_int_in'
        num_vars = num_vars + 1
      end if
      if (output_vars_use) then
        variable_list(num_vars + 1) = 'ccpp_error_code'
        variable_list(num_vars + 2) = 'ccpp_error_message'
        variable_list(num_vars + 3) = 'fixture_int_out'
      end if
    else
      write(errmsg, '(3a)')'No suite named ', trim(suite_name), ' found'
      errflg = 1
    end if
  end subroutine ccpp_physics_suite_variables
  
  subroutine ccpp_physics_suite_schemes(suite_name, scheme_list, errmsg, errflg)
    character(len=*),              intent(in)    :: suite_name
    character(len=*), allocatable, intent(out)   :: scheme_list(:)
    character(len=512),            intent(out)   :: errmsg
    integer,                       intent(out)   :: errflg
    errflg = 0
    errmsg = ''
    if(trim(suite_name) == 'fixture_suite') then
      allocate(scheme_list(2))
      scheme_list(1) = 'tiny_fortran'
      scheme_list(2) = 'tiny_rust'
    else
      write(errmsg, '(3a)')'No suite named ', trim(suite_name), ' found'
      errflg = 1
    end if
  end subroutine ccpp_physics_suite_schemes

  subroutine fixture_host_ccpp_register_constituents(host_constituents , errflg, errmsg)
    ! Create constituent object for suites in <suite_list>

    use ccpp_constituent_prop_mod, only: ccpp_constituent_properties_t
    ! Suite constituent interfaces
    use ccpp_fixture_suite_cap,    only: suite_constituents_num_consts
    use ccpp_fixture_suite_cap,    only: suite_constituents_const_name
    use ccpp_fixture_suite_cap,    only: suite_constituents_copy_const

    ! Dummy arguments
    type(ccpp_constituent_properties_t), target, intent(in)    :: host_constituents(:)
    character(len=512),                          intent(out)   :: errmsg
    integer,                                     intent(out)   :: errflg
    ! Local variables
    integer                                      :: num_suite_consts
    integer                                      :: num_consts
    integer                                      :: index, index_start
    integer                                      :: field_ind
    type(ccpp_constituent_properties_t), pointer :: const_prop => NULL()

    errflg = 0
    num_consts = size(host_constituents, 1)
    ! Number of suite constants for fixture_suite
    num_suite_consts = suite_constituents_num_consts(errflg=errflg, errmsg=errmsg)
    if (errflg /= 0) then
      return
    end if
    num_consts = num_consts + num_suite_consts
    ! Initialize constituent data and field object
    call fixture_host_constituents_obj%initialize_table(num_consts)
    ! Add host model constituent metadata
    do index = 1, size(host_constituents, 1)
      const_prop => host_constituents(index)
      call fixture_host_constituents_obj%new_field(const_prop, errcode=errflg, errmsg=errmsg)
      nullify(const_prop)
      if (errflg /= 0) then
        return
      end if
    end do

    ! Add dynamic constituent properties
    do index = 1, size(fixture_suite_dynamic_constituents, 1)
      const_prop => fixture_suite_dynamic_constituents(index)
      call fixture_host_constituents_obj%new_field(const_prop, errcode=errflg, errmsg=errmsg)
      nullify(const_prop)
      if (errflg /= 0) then
        return
      end if
    end do
    ! Add fixture_suite constituent metadata
    num_suite_consts = suite_constituents_num_consts(errflg=errflg, errmsg=errmsg)
    if (errflg /= 0) then
      return
    end if
    do index = 1, num_suite_consts
      allocate(const_prop, stat=errflg)
      if (errflg /= 0) then
        errmsg = "ERROR allocating const_prop"
        return
      end if
      call suite_constituents_copy_const(index, const_prop, errflg=errflg, errmsg=errmsg)
      if (errflg /= 0) then
        return
      end if
      call fixture_host_constituents_obj%new_field(const_prop, errcode=errflg, errmsg=errmsg)
      nullify(const_prop)
      if (errflg /= 0) then
        return
      end if
    end do

    call fixture_host_constituents_obj%lock_table(errcode=errflg, errmsg=errmsg)
    if (errflg /= 0) then
      return
    end if
    ! Set the index for each active constituent
    do index = 1, SIZE(fixture_host_model_const_indices)
      call fixture_host_constituents_obj%const_index(field_ind, &
          fixture_host_model_const_stdnames(index), errcode=errflg, errmsg=errmsg)
      if (errflg /= 0) then
        return
      end if
      if (field_ind > 0) then
        fixture_host_model_const_indices(index) = field_ind
      else
        errflg = 1
        errmsg = 'No field index for '//trim(fixture_host_model_const_stdnames(index))
        return
      end if
    end do
  end subroutine fixture_host_ccpp_register_constituents

  subroutine fixture_host_ccpp_initialize_constituents(ncols, num_layers, errflg, errmsg)
    ! Initialize constituent data

    use ccpp_scheme_utils, only: ccpp_initialize_constituent_ptr

    ! Dummy arguments
    integer,            intent(in)    :: ncols
    integer,            intent(in)    :: num_layers
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    call fixture_host_constituents_obj%lock_data(ncols, num_layers, errcode=errflg, &
        errmsg=errmsg)
    call ccpp_initialize_constituent_ptr(fixture_host_constituents_obj)
  end subroutine fixture_host_ccpp_initialize_constituents

  subroutine fixture_host_ccpp_number_constituents(num_flds, advected, errflg, errmsg)
    ! Return the number of constituent fields for this run

    ! Dummy arguments
    integer,            intent(out)   :: num_flds
    logical, optional,  intent(in)    :: advected
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    call fixture_host_constituents_obj%num_constituents(num_flds, advected=advected, &
        errcode=errflg, errmsg=errmsg)
  end subroutine fixture_host_ccpp_number_constituents

  subroutine fixture_host_ccpp_is_scheme_constituent(var_name, constituent_exists, errflg, &
      errmsg)
    ! Return constituent_exists = true iff var_name appears in fixture_host_model_const_stdnames

    character(len=*),   intent(in)    :: var_name
    logical,            intent(out)   :: constituent_exists
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    errflg = 0
    errmsg = ''

    constituent_exists = .false.
    if (any(fixture_host_model_const_stdnames == var_name)) then
      constituent_exists = .true.
    end if

  end subroutine fixture_host_ccpp_is_scheme_constituent

  subroutine fixture_host_ccpp_gather_constituents(const_array, errflg, errmsg)
    ! Copy constituent field info into <const_array>

    ! Dummy arguments
    real(kind_phys),    intent(out)   :: const_array(:,:,:)
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    call fixture_host_constituents_obj%copy_in(const_array, errcode=errflg, errmsg=errmsg)
  end subroutine fixture_host_ccpp_gather_constituents

  subroutine fixture_host_ccpp_update_constituents(const_array, errflg, errmsg)
    ! Update constituent field info from <const_array>

    ! Dummy arguments
    real(kind_phys),    intent(in)    :: const_array(:,:,:)
    character(len=512), intent(out)   :: errmsg
    integer,            intent(out)   :: errflg

    call fixture_host_constituents_obj%copy_out(const_array, errcode=errflg, errmsg=errmsg)
  end subroutine fixture_host_ccpp_update_constituents

  subroutine fixture_host_ccpp_deallocate_dynamic_constituents()
    ! Deallocate dynamic constituent array

    if (allocated(fixture_suite_dynamic_constituents)) then
      deallocate(fixture_suite_dynamic_constituents)
    end if
    call fixture_host_constituents_obj%reset()
  end subroutine fixture_host_ccpp_deallocate_dynamic_constituents

  function fixture_host_constituents_array() result(const_ptr)

    ! Return pointer to constituent array

    ! Dummy argument
    real(kind_phys), pointer :: const_ptr(:,:,:)

    const_ptr => fixture_host_constituents_obj%field_data_ptr()
  end function fixture_host_constituents_array

  function fixture_host_advected_constituents_array() result(const_ptr)

    ! Return pointer to advected constituent array

    ! Dummy argument
    real(kind_phys), pointer :: const_ptr(:,:,:)

    const_ptr => fixture_host_constituents_obj%advected_constituents_ptr()
  end function fixture_host_advected_constituents_array

  function fixture_host_model_const_properties() result(const_ptr)
    use ccpp_constituent_prop_mod, only: ccpp_constituent_prop_ptr_t

    ! Return pointer to array of constituent properties

    ! Dummy argument
    type(ccpp_constituent_prop_ptr_t), pointer :: const_ptr(:)

    const_ptr => fixture_host_constituents_obj%constituent_props_ptr()
  end function fixture_host_model_const_properties

  subroutine fixture_host_const_get_index(stdname, const_index, errflg, errmsg)
    ! Set <const_index> to the constituent array index for <stdname>.
    ! If <stdname> is not found, set <const_index> to -1 set an error condition

    ! Dummy arguments
    character(len=*),    intent(in)    :: stdname
    integer,             intent(out)   :: const_index
    character(len=512),  intent(out)   :: errmsg
    integer,             intent(out)   :: errflg

    call fixture_host_constituents_obj%const_index(const_index, stdname, errcode=errflg, &
        errmsg=errmsg)
  end subroutine fixture_host_const_get_index

end module fixture_host_ccpp_cap
