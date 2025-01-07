#define XLEN  12.0       !channel length
#define ZLEN  3.1      !channel width
#define H     1.0	!channel half-height
!-----------------------------------------------------------------------
!
!     user subroutines required by nek5000
!
!     Parameters used by this set of subroutines:
!
!-----------------------------------------------------------------------
      subroutine uservp (ix,iy,iz,ieg)
      include 'SIZE'
      include 'NEKUSE'          ! UDIFF, UTRANS

      UDIFF =0.0
      UTRANS=0.0

      return
      end
!-----------------------------------------------------------------------
      subroutine userf  (ix,iy,iz,ieg)
      
      include 'SIZE'
      include 'NEKUSE'          ! FF[XYZ]
      include 'PARALLEL'

      integer ix,iy,iz,ieg

      ffx = 0.0
      ffy = 0.0
      ffz = 0.0

      return
      end
!-----------------------------------------------------------------------
      subroutine userq  (ix,iy,iz,ieg)
      include 'SIZE'
      include 'NEKUSE'          ! QVOL

      QVOL   = 0.0

      return
      end
!-----------------------------------------------------------------------
      subroutine userchk
      implicit none
      include 'SIZE'            !
      include 'TSTEP'           ! ISTEP, lastep, time
      include 'INPUT'           ! IF3D, PARAM
      include 'SOLN'

!     error indicator and averaged slope
      real eindx(LELT), eindy(LELT), eindz(LELT), time_col
      common /rerror_indicator/ eindx, eindy, eindz, time_col

      integer iref_step
      real iref_dt,iref_init  

      logical ifsave
!     start framework
      if (ISTEP.eq.0) call frame_start

!     Spectral error indicator
      iref_init = int(abs(UPARAM(1)))
      iref_dt = abs(UPARAM(2))

      if (ISTEP.eq.0) then
         call eind_reset  ! initial reset
      else if(ISTEP.gt.iref_init) then
         ! collect error indicator
         call eind_collect
         if(time_col.gt.iref_dt) then
            if (NIO.eq.0) write(*,*) 'Refinement interval',iref_dt
            call error_IO
            UPARAM(2) = min(UPARAM(2)*UPARAM(4),abs(UPARAM(3)))
            UPARAM(1) = ISTEP
         endif
      endif

!     monitor simulation
      call frame_monitor

!     save/load files for full-restart
      call chkpt_main

!     collect time series
      ifsave = .false. ! no I/O correlation with other packages
      call tsrs_main(ifsave)

!     for statistics
      call stat_avg
      
!     finalise framework
      if (ISTEP.eq.NSTEPS.or.LASTEP.eq.1) then
         call frame_end
      endif
     
      return
      end
!-----------------------------------------------------------------------
      subroutine userbc (ix,iy,iz,iside,eg)

      implicit none

      integer ix, iy, iz, iside, eg

      include 'SIZE'
      include 'NEKUSE'          ! UX, UY, UZ, TEMP, X, Y
      include 'TOTAL'

      integer ie
      ie=gllel(eg) !get local element number
	
!     velocity
      ux =  0.0
      uy =  0.0
      uz =  0.0
      temp=1.0

      if(boundaryID(iside,ie).eq.3 .OR. boundaryID(iside,ie).eq.4) then
        temp = 1.0
        ux = 0.0
        uy = 0.0
        uz = 0.0
      endif

      return
      end
!-----------------------------------------------------------------------
      subroutine useric (ix,iy,iz,ieg)
      implicit none
      include 'SIZE'
      include 'INPUT'
      include 'TSTEP'           ! PI
      include 'NEKUSE'          ! UX, UY, UZ, TEMP, Z

!     argument list
      integer ix,iy,iz,ieg

!     local variables
      real C, k, kx, kz,alpha,beta,const,eps
      real yp,ReTau, u_x, u_z
      integer meanProfType

c     Define the initial mean profile
      meanProfType=1;   !1: parabolic velocity profile
                        !2: Reichardt law at a given ReTau

 
c     Parabolic profile uavg=2/3
      if (meanProfType.eq.1) then
         const = 3*H !for mass flow rate 1.
         ux = const*(y-0.5*y*y)
      else
c        Reichardt function
         ReTau = 200.0
         C = 5.17
         k = 0.41

         yp = (1.0-y)*ReTau
         ux = log(1+k*yp)/k + (C - log(k)/k) *
     $      (1 - exp(-yp/11.0) - yp/11.0*exp(-yp/3))
         ux  = ux*ReTau*param(2)
      endif

c     perturb
      eps = 1e-2
      kx  = 13
      kz  = 23

      alpha = kx * 2*PI/XLEN
      beta  = kz * 2*PI/ZLEN

      ! add perturbation to trigger turbulence
      ux  = ux  + eps*beta  * sin(alpha*x)*cos(beta*z)
      uy  =       eps       * sin(alpha*x)*sin(beta*z)
      uz  =      -eps*alpha * cos(alpha*x)*sin(beta*z)

      ! thin boundary layer at the lower wall
      !gamma = 5e-6 ! initial thickness
      !temp = erfc((1+y)/sqrt(1./param(8) * gamma))

      return
      end
!-----------------------------------------------------------------------
      subroutine usrdat
      implicit none
      include 'SIZE'

!     Define BC by verifying with the mesh input file

      call setbc(8,1,'W  ') !wall boundary conditions
      call setbc(7,1,'W  ') !wall boundary conditions or free slip check the documentation

      return
      end
!-----------------------------------------------------------------------
      subroutine usrdat2
      implicit none
      include 'SIZE'

      return
      end
!-----------------------------------------------------------------------
      subroutine usrdat3
      implicit none
      include 'SIZE'
      include 'INPUT'

      ! To set up forcing in z-direction
      param(54) = -1 !main flow direction: x-direction >0 for mass flow rate constant, negative value for constant Ubulk
      param(55) = 1.0  ! mass flow rate value/ubulk value

      return
      end
!======================================================================
!> @brief Register user specified modules
      subroutine frame_usr_register
      implicit none

      include 'SIZE'
      include 'FRAMELP'
!-----------------------------------------------------------------------
!     register modules
      call chkpt_register
      call stat_register
      call tsrs_register

      return
      end subroutine
!======================================================================
!> @brief Initialise user specified modules
      subroutine frame_usr_init
      implicit none

      include 'SIZE'
      include 'FRAMELP'
      include 'SOLN'
!-----------------------------------------------------------------------
!     initialise modules
      call chkpt_init
      call stat_init
      call tsrs_init

      return
      end subroutine
!======================================================================
!> @brief Finalise user specified modules
      subroutine frame_usr_end
      implicit none

      include 'SIZE'
      include 'FRAMELP'
!-----------------------------------------------------------------------
!     finalise modules
      call stat_end
      call tsrs_end

      return
      end subroutine
!======================================================================
!> @brief Provide element coordinates and local numbers (user interface)
!! @param[out]  idir              mapping (uniform) direction
!! @param[out]  ctrs              2D element centres
!! @param[out]  cell              local element numberring
!! @param[in]   lctrs1,lctrs2     array sizes
!! @param[out]  nelsort           number of local 3D elements to sort
!! @param[out]  map_xm1, map_ym1  2D coordinates of mapped elements
!! @param[out]  ierr              error flag
      subroutine user_map2d_get(idir,ctrs,cell,lctrs1,lctrs2,nelsort,
     $     map_xm1,map_ym1,ierr)
      implicit none

      include 'SIZE'
      include 'INPUT'           ! [XYZ]C
      include 'GEOM'            ! [XYZ]M1

!     argument list
      integer idir
      integer lctrs1,lctrs2
      real ctrs(lctrs1,lctrs2)  ! 2D element centres  and diagonals 
      integer cell(lctrs2)      ! local element numberring
      integer nelsort           ! number of local 3D elements to sort
      real map_xm1(lx1,lz1,lelt), map_ym1(lx1,lz1,lelt)
      integer ierr              ! error flag

!     local variables
      integer ntot              ! tmp array size for copying
      integer el ,il ,jl        ! loop indexes
      integer nvert             ! vertex number
      real rnvert               ! 1/nvert
      real xmid,ymid            ! 2D element centre
      real xmin,xmax,ymin,ymax  ! to get approximate element diagonal
      integer ifc               ! face number

!     dummy arrays
      real xcoord(8,LELT), ycoord(8,LELT) ! tmp vertex coordinates

#ifdef DEBUG
!     for testing
      character*3 str1, str2
      integer iunit, ierrl
      ! call number
      integer icalldl
      save icalldl
      data icalldl /0/
#endif

!-----------------------------------------------------------------------
!     initial error flag
      ierr = 0
!     set important parameters
!     uniform direction; should be taken as input parameter
!     x-> 1, y-> 2, z-> 3
      idir = 3
      
!     get element midpoints
!     vertex number
      nvert = 2**NDIM
      rnvert= 1.0/real(nvert)

!     eliminate uniform direction
      ntot = 8*NELV
      if (idir.EQ.1) then  ! uniform X
         call copy(xcoord,YC,ntot) ! copy y
         call copy(ycoord,ZC,ntot) ! copy z
      elseif (idir.EQ.2) then  ! uniform Y
         call copy(xcoord,XC,ntot) ! copy x
         call copy(ycoord,ZC,ntot) ! copy z
      elseif (idir.EQ.3) then  ! uniform Z
         call copy(xcoord,XC,ntot) ! copy x
         call copy(ycoord,YC,ntot) ! copy y
      endif

!     set initial number of elements to sort
      nelsort = 0
      call izero(cell,NELT)

!     for every element
      do el=1,NELV
!     element centre
         xmid = xcoord(1,el)
         ymid = ycoord(1,el)
!     element diagonal
         xmin = xmid
         xmax = xmid
         ymin = ymid
         ymax = ymid
         do il=2,nvert
            xmid=xmid+xcoord(il,el)
            ymid=ymid+ycoord(il,el)
            xmin = min(xmin,xcoord(il,el))
            xmax = max(xmax,xcoord(il,el))
            ymin = min(ymin,ycoord(il,el))
            ymax = max(ymax,ycoord(il,el))
         enddo
         xmid = xmid*rnvert
         ymid = ymid*rnvert

!     count elements to sort
            nelsort = nelsort + 1
!     2D position
!     in general this coud involve some curvilinear transform
            ctrs(1,nelsort)=xmid
            ctrs(2,nelsort)=ymid
!     reference distance
            ctrs(3,nelsort)=sqrt((xmax-xmin)**2 + (ymax-ymin)**2)
            if (ctrs(3,nelsort).eq.0.0) then
               ierr = 1
               return
            endif
!     element index
            cell(nelsort) = el
      enddo

!     provide 2D mesh
!     in general this coud involve some curvilinear transform
      if (idir.EQ.1) then  ! uniform X
         ifc = 4
         do el=1,NELV
            call ftovec(map_xm1(1,1,el),ym1,el,ifc,nx1,ny1,nz1)
            call ftovec(map_ym1(1,1,el),zm1,el,ifc,nx1,ny1,nz1)
         enddo
      elseif (idir.eq.2) then  ! uniform y
         ifc = 1
         do el=1,nelv
            call ftovec(map_xm1(1,1,el),xm1,el,ifc,nx1,ny1,nz1)
            call ftovec(map_ym1(1,1,el),zm1,el,ifc,nx1,ny1,nz1)
         enddo
      elseif (idir.eq.3) then  ! uniform z
         ifc = 5
         do el=1,nelv
            call ftovec(map_xm1(1,1,el),xm1,el,ifc,nx1,ny1,nz1)
            call ftovec(map_ym1(1,1,el),ym1,el,ifc,nx1,ny1,nz1)
         enddo
      endif

#ifdef DEBUG
!     testing
      ! to output refinement
      icalldl = icalldl+1
      call io_file_freeid(iunit, ierrl)
      write(str1,'(i3.3)') NID
      write(str2,'(i3.3)') icalldl
      open(unit=iunit,file='map2d_usr.txt'//str1//'i'//str2)
      
      write(iunit,*) idir, NELV, nelsort
      write(iunit,*) 'Centre coordinates and cells'
      do el=1,nelsort
         write(iunit,*) el, ctrs(:,el), cell(el)
      enddo
      write(iunit,*) 'GLL coordinates'
      do el=1,nelsort
         write(iunit,*) 'Element ', el
         write(iunit,*) 'XM1'
         do il=1,nz1
            write(iunit,*) (map_xm1(jl,il,el),jl=1,nx1)
         enddo
         write(iunit,*) 'YM1'
         do il=1,nz1
            write(iunit,*) (map_ym1(jl,il,el),jl=1,nx1)
         enddo
      enddo
      close(iunit)
#endif

      return
      end subroutine
!=======================================================================
!> @brief Provide velocity, deriv. and vort. in required coordinates and normalise pressure
!! @param[out]   lvel             velocity
!! @param[out]   dudx,dvdx,dwdx   velocity derivatives
!! @param[out]   vort             vorticity
!! @param[inout] pres             pressure
      subroutine user_stat_trnsv(lvel,dudx,dvdx,dwdx,vort,pres)
      implicit none

      include 'SIZE'
      include 'SOLN'
      include 'INPUT'               ! if3d
      include 'GEOM'

      ! argument list
      real lvel(LX1,LY1,LZ1,LELT,3) ! velocity array
      real dudx(LX1,LY1,LZ1,LELT,3) ! velocity derivatives; U
      real dvdx(LX1,LY1,LZ1,LELT,3) ! V
      real dwdx(LX1,LY1,LZ1,LELT,3) ! W
      real vort(LX1,LY1,LZ1,LELT,3) ! vorticity
      real pres(LX1,LY1,LZ1,LELT)   ! pressure

      ! local variables
      integer itmp              ! dummy variable
      integer il, jl            ! loop index
      integer ifll              ! field number for object definition
      real vrtmp(lx1*lz1)       ! work array for face
      real vrtmp2(2)            ! work array
      
      ! functions
      real vlsum
!-----------------------------------------------------------------------
      ! Velocity transformation; simple copy
      itmp = NX1*NY1*NZ1*NELV
      call copy(lvel(1,1,1,1,1),VX,itmp)
      call copy(lvel(1,1,1,1,2),VY,itmp)
      call copy(lvel(1,1,1,1,3),VZ,itmp)

      ! Derivative transformation
      ! No transformation
      call gradm1(dudx(1,1,1,1,1),dudx(1,1,1,1,2),dudx(1,1,1,1,3),
     $      lvel(1,1,1,1,1))
      call gradm1(dvdx(1,1,1,1,1),dvdx(1,1,1,1,2),dvdx(1,1,1,1,3),
     $      lvel(1,1,1,1,2))
      call gradm1(dwdx(1,1,1,1,1),dwdx(1,1,1,1,2),dwdx(1,1,1,1,3),
     $      lvel(1,1,1,1,3))

      ! get vorticity
      if (IF3D) then
         ! curlx
         call sub3(vort(1,1,1,1,1),dwdx(1,1,1,1,2),
     $        dvdx(1,1,1,1,3),itmp)
         ! curly
         call sub3(vort(1,1,1,1,2),dudx(1,1,1,1,3),
     $        dwdx(1,1,1,1,1),itmp)
      endif
      ! curlz
      call sub3(vort(1,1,1,1,3),dvdx(1,1,1,1,1),dudx(1,1,1,1,2),itmp)
      
      ! normalise pressure
      ! in this example I integrate pressure over top faces marked "W"
      ifll = 1     ! I'm interested in velocity bc
      ! relying on mesh structure given by genbox set face number
      jl = 3
      call rzero(vrtmp2,2)  ! zero work array
      itmp = LX1*LZ1
      do il=1,nelv   ! element loop
         if (cbc(jl,il,ifll).eq.'W  ') then
            vrtmp2(1) = vrtmp2(1) + vlsum(area(1,1,jl,il),itmp)
            call ftovec(vrtmp,pres,il,jl,lx1,ly1,lz1)
            call col2(vrtmp,area(1,1,jl,il),itmp)
            vrtmp2(2) = vrtmp2(2) + vlsum(vrtmp,itmp)
         endif
      enddo
      ! global communication
      call gop(vrtmp2,vrtmp,'+  ',2)
      ! missing error check vrtmp2(1) == 0
      vrtmp2(2) = -vrtmp2(2)/vrtmp2(1)
      ! remove mean pressure
      itmp = LX1*LY1*LZ1*NELV
      call cadd(pres,vrtmp2(2),itmp)

      return
      end subroutine
!======================================================================
C     Spectral Error estimator
C                 by Daniele Masarro

      subroutine error_IO
#define INF_NORM
!#undef INF_NORM
      include 'SIZE'
      include 'PARALLEL'        ! LGLEL
      include 'INPUT'           ! [XYZ]C, CBC
!     for testing only
      include 'TSTEP'           ! ISTEP
      include 'SOLN'
!     for 2D mapping
      include 'MAP2D'

!     argument list
      integer ref_mark(LELT)
      integer ref_level(LELT)

!     local variables
      integer il, jl            ! loop index
      integer icall
      save icall
      data icall /0/
      
!     error indicator and averaged slope
      real eindx(LELT), eindy(LELT), eindz(LELT)
      common /rerror_indicator/ eindx, eindy, eindz

!     max values
      real eindmax(LELT)
!     refinement and derefinement thresholds
      real EEST_REFT, EEST_DREFT

!     min and max values of error estimator
      real eest_min, eest_max

!     dummy variable
      real rtmp, rtmpc
      save rtmpc
      data rtmpc /0.0/

!     for position test
      logical ifref

!     wall refinement mark
      integer ifieldl, lwall_max
      logical ifface

!     threshold for given element number
      integer ninterv, niter
      parameter (ninterv=500, niter=50)
      integer work1(ninterv), work2(ninterv)
      logical errl(LELT)
      integer el_max, el_dlt
      real eest_thrsh
      real el_mrat               ! element ratio
      parameter (el_mrat=0.9)


!     to keep 3D mesh as 2D extruded one
      integer gs_handle         ! gather-scatter handle
      integer*8 unodes(LELT)    ! unique local nodes

!     New vectors for the MPI sorting and retrieval of error data
      integer num_row(lelt)

#if 1
!     for testing only
      integer iel,kl
      real erx(lx1,ly1,lz1,lelt),ery(lx1,ly1,lz1,lelt),
     $     erz(lx1,ly1,lz1,lelt),erp(lx2,ly2,lz2,lelt)
#endif
!     functions
      real glmax, glmin
!-----------------------------------------------------------------------
!    count calls
      icall = icall +1

      call rzero(eindmax,nelv)

!     VX
!     stamp the file
       eest_min = glmin(eindx,NELV)
       eest_max = glmax(eindx,NELV)
       if (NID.eq.0) then
          write(*,*) 'Error indicator: vel VX'
          write(*,*) 'eest_min = ',eest_min
          write(*,*) 'eest_max = ',eest_max
       endif

!     VY
!     stamp the file
       eest_min = glmin(eindy,NELV)
       eest_max = glmax(eindy,NELV)
       if (NID.eq.0) then
          write(*,*) 'Error indicator: vel VY'
          write(*,*) 'eest_min = ',eest_min
          write(*,*) 'eest_max = ',eest_max
       endif

!     VZ
!     stamp the file
         eest_min = glmin(eindz,NELV)
         eest_max = glmax(eindz,NELV)
         if (NID.eq.0) then
            write(*,*) 'Error indicator: vel VZ'
            write(*,*) 'eest_min = ',eest_min
            write(*,*) 'eest_max = ',eest_max
         endif

!     find max error indicator; different possible schemes
#ifdef INF_NORM
       do il = 1,NELV
          eindmax(il) = max(eindx(il),eindy(il))
       enddo
       if(if3d) then
          do il = 1,NELV
             eindmax(il) = max(eindmax(il),eindz(il))
          enddo
       endif
#else
       do il = 1,NELV
          eindmax(il) = eindx(il)**2+eindy(il))**2
       enddo
       if(if3d) then
          do il = 1,NELV
             eindmax(il) = eindmax(il)+eindz(il)**2
          enddo
       endif
       do il = 1,NELV
          eindmax(il) = sqrt(eindmax(il))
       enddo
#endif


!     place to apply 2D-3D averaging ....
#if 0
!     Get MEAN  error in 2D plane
!     get local and global 3D=>2D mapping
      call map2d_get
!     set up communicator
      do il = 1,NELV
         unodes(il) = map2d_gmap(map2d_lmap(il))
      enddo
      call fgslib_gs_setup(gs_handle,unodes,NELV,nekcomm,mp)
!     get mean value of error indicator in the uniform direction
      call fgslib_gs_op(gs_handle,eindmax,1,1,0)
      call ione(num_row,nelv)
      call fgslib_gs_op(gs_handle,num_row,2,1,0)
      do il = 1,NELV
         eindmax(il) = eindmax(il)/real(num_row(il))
      enddo
#endif

#if 1
!     for visualisation
      do iel=1,NELV
         do kl = 1,nz1
            do jl=1,ny1
               do il=1,nx1
                  erx(il,jl,kl,iel) = eindmax(iel)
                  ery(il,jl,kl,iel) = ref_level(iel)
                  erz(il,jl,kl,iel) = nid
               enddo
            enddo
         enddo
         do kl = 1,nz2
            do jl=1,ny2
               do il=1,nx2
                  erp(il,jl,kl,iel) = ref_mark(iel)
               enddo
            enddo
         enddo
      enddo
      call outpost2(erx,ery,erz,erp,t,0,'err')
#endif

!     restet error indicators
      call eind_reset
 
!     restet error indicators
      call eind_reset

      return
      end

!======================================================================
      subroutine eind_reset
      implicit none
      include 'SIZE'
      include 'INPUT'    ! if3d
   
!     error indicator and averaged slope
      real eindx(LELT), eindy(LELT), eindz(LELT), time_col
      common /rerror_indicator/ eindx, eindy, eindz, time_col

      time_col = 0.0
      call rzero(eindx,lelt)
      call rzero(eindy,lelt)
      if (if3d) call rzero(eindz,lelt)

      return
      end

!======================================================================

!     collect error indicator
      subroutine eind_collect
      implicit none
      include 'SIZE'
      include 'SOLN'   ! V[XYZ]
      include 'TSTEP'  ! dt
      include 'INPUT'  ! if3d
      include 'SPERRID'

!     error indicator and averaged slope
      real eindx(LELT), eindy(LELT), eindz(LELT), time_col
      common /rerror_indicator/ eindx, eindy, eindz, time_col

!     max values
      real eind(LELT), sigma(LELT)

      real tprev


      tprev = time_col
      time_col = time_col + dt

!     get error estimate
!     VX
      call speri_get(eind,sigma,VX,NELV)
      call add3s2(eindx,eindx,eind,tprev/time_col,dt/time_col,lelt)

!     VY
      call speri_get(eind,sigma,VY,NELV)
      call add3s2(eindy,eindy,eind,tprev/time_col,dt/time_col,lelt)

!     VZ
      if(if3d) then
         call speri_get(eind,sigma,VZ,NELV)
         call add3s2(eindz,eindz,eind,tprev/time_col,dt/time_col,lelt)
      endif

      return
      end

c automatically added by makenek
      subroutine usrdat0() 

      return
      end

c automatically added by makenek
      subroutine usrsetvert(glo_num,nel,nx,ny,nz) ! to modify glo_num
      integer*8 glo_num(1)

      return
      end

c automatically added by makenek
      subroutine userqtl

      call userqtl_scig

      return
      end
