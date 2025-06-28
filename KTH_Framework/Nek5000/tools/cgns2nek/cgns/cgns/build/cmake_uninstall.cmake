IF(NOT EXISTS "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/install_manifest.txt")
  MESSAGE(FATAL_ERROR "Cannot find install manifest: \"/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/install_manifest.txt\"")
ENDIF(NOT EXISTS "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/install_manifest.txt")

FILE(READ "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/install_manifest.txt" files)
STRING(REGEX REPLACE "\n" ";" files "${files}")
FOREACH(file ${files})
  MESSAGE(STATUS "Uninstalling \"$ENV{DESTDIR}${file}\"")
  IF(EXISTS "$ENV{DESTDIR}${file}")
    EXEC_PROGRAM(
      "/apps/SPACK/0.18.0/opt/linux-almalinux8-icelake/gcc-8.5.0/cmake-3.23.1-6cbrtyqtnu4jemh2kz4td5tbalgj5igd/bin/cmake" ARGS "-E remove \"$ENV{DESTDIR}${file}\""
      OUTPUT_VARIABLE rm_out
      RETURN_VALUE rm_retval
      )
    IF(NOT "${rm_retval}" STREQUAL 0)
      MESSAGE(FATAL_ERROR "Problem when removing \"$ENV{DESTDIR}${file}\"")
    ENDIF(NOT "${rm_retval}" STREQUAL 0)
  ELSE(EXISTS "$ENV{DESTDIR}${file}")
    MESSAGE(STATUS "File \"$ENV{DESTDIR}${file}\" does not exist.")
  ENDIF(EXISTS "$ENV{DESTDIR}${file}")
ENDFOREACH(file)
