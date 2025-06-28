# This file will be configured to contain variables for CPack. These variables
# should be set in the CMake list file of the project before CPack module is
# included. The list of available CPACK_xxx variables and their associated
# documentation may be obtained using
#  cpack --help-variable-list
#
# Some variables are common to all generators (e.g. CPACK_PACKAGE_NAME)
# and some are specific to a generator
# (e.g. CPACK_NSIS_EXTRA_INSTALL_COMMANDS). The generator specific variables
# usually begin with CPACK_<GENNAME>_xxxx.


set(CPACK_BUILD_SOURCE_DIRS "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns;/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build")
set(CPACK_CMAKE_GENERATOR "Unix Makefiles")
set(CPACK_COMPONENTS_ALL "")
set(CPACK_COMPONENT_UNSPECIFIED_HIDDEN "TRUE")
set(CPACK_COMPONENT_UNSPECIFIED_REQUIRED "TRUE")
set(CPACK_DEFAULT_PACKAGE_DESCRIPTION_FILE "/apps/SPACK/0.18.0/opt/linux-almalinux8-icelake/gcc-8.5.0/cmake-3.23.1-6cbrtyqtnu4jemh2kz4td5tbalgj5igd/share/cmake-3.23/Templates/CPack.GenericDescription.txt")
set(CPACK_DEFAULT_PACKAGE_DESCRIPTION_SUMMARY "cgns built using CMake")
set(CPACK_GENERATOR "STGZ;TGZ;ZIP")
set(CPACK_IGNORE_FILES "/CVS/;/\\.svn/;/\\.bzr/;/\\.hg/;/\\.git/;\\.swp\$;\\.#;/#")
set(CPACK_INSTALLED_DIRECTORIES "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns;/")
set(CPACK_INSTALL_CMAKE_PROJECTS "")
set(CPACK_INSTALL_PREFIX "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns")
set(CPACK_MODULE_PATH "")
set(CPACK_NSIS_DISPLAY_NAME "cgns-3.3")
set(CPACK_NSIS_INSTALLER_ICON_CODE "")
set(CPACK_NSIS_INSTALLER_MUI_ICON_CODE "")
set(CPACK_NSIS_INSTALL_ROOT "$PROGRAMFILES")
set(CPACK_NSIS_PACKAGE_NAME "cgns-3.3")
set(CPACK_NSIS_UNINSTALL_NAME "Uninstall")
set(CPACK_OUTPUT_CONFIG_FILE "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/CPackConfig.cmake")
set(CPACK_PACKAGE_DEFAULT_LOCATION "/")
set(CPACK_PACKAGE_DESCRIPTION_FILE "/apps/SPACK/0.18.0/opt/linux-almalinux8-icelake/gcc-8.5.0/cmake-3.23.1-6cbrtyqtnu4jemh2kz4td5tbalgj5igd/share/cmake-3.23/Templates/CPack.GenericDescription.txt")
set(CPACK_PACKAGE_DESCRIPTION_SUMMARY "cgns built using CMake")
set(CPACK_PACKAGE_FILE_NAME "cgns-3.3-develop-Source")
set(CPACK_PACKAGE_INSTALL_DIRECTORY "cgns-3.3")
set(CPACK_PACKAGE_INSTALL_REGISTRY_KEY "cgns-3.3")
set(CPACK_PACKAGE_NAME "cgns")
set(CPACK_PACKAGE_RELOCATABLE "true")
set(CPACK_PACKAGE_VENDOR "Humanity")
set(CPACK_PACKAGE_VERSION "3.3-develop")
set(CPACK_PACKAGE_VERSION_MAJOR "0")
set(CPACK_PACKAGE_VERSION_MINOR "1")
set(CPACK_PACKAGE_VERSION_PATCH "1")
set(CPACK_RESOURCE_FILE_LICENSE "/apps/SPACK/0.18.0/opt/linux-almalinux8-icelake/gcc-8.5.0/cmake-3.23.1-6cbrtyqtnu4jemh2kz4td5tbalgj5igd/share/cmake-3.23/Templates/CPack.GenericLicense.txt")
set(CPACK_RESOURCE_FILE_README "/apps/SPACK/0.18.0/opt/linux-almalinux8-icelake/gcc-8.5.0/cmake-3.23.1-6cbrtyqtnu4jemh2kz4td5tbalgj5igd/share/cmake-3.23/Templates/CPack.GenericDescription.txt")
set(CPACK_RESOURCE_FILE_WELCOME "/apps/SPACK/0.18.0/opt/linux-almalinux8-icelake/gcc-8.5.0/cmake-3.23.1-6cbrtyqtnu4jemh2kz4td5tbalgj5igd/share/cmake-3.23/Templates/CPack.GenericWelcome.txt")
set(CPACK_RPM_PACKAGE_SOURCES "ON")
set(CPACK_SET_DESTDIR "OFF")
set(CPACK_SOURCE_GENERATOR "STGZ;TGZ;ZIP")
set(CPACK_SOURCE_IGNORE_FILES "/CVS/;/\\.svn/;/\\.bzr/;/\\.hg/;/\\.git/;\\.swp\$;\\.#;/#")
set(CPACK_SOURCE_INSTALLED_DIRECTORIES "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns;/")
set(CPACK_SOURCE_OUTPUT_CONFIG_FILE "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/CPackSourceConfig.cmake")
set(CPACK_SOURCE_PACKAGE_FILE_NAME "cgns-3.3-develop-Source")
set(CPACK_SOURCE_TOPLEVEL_TAG "Linux-Source")
set(CPACK_STRIP_FILES "")
set(CPACK_SYSTEM_NAME "Linux")
set(CPACK_THREADS "1")
set(CPACK_TOPLEVEL_TAG "Linux-Source")
set(CPACK_WIX_SIZEOF_VOID_P "8")

if(NOT CPACK_PROPERTIES_FILE)
  set(CPACK_PROPERTIES_FILE "/home/hpc/iwst/iwst087h/KTH_Framework/Nek5000/tools/cgns2nek/cgns/cgns/build/CPackProperties.cmake")
endif()

if(EXISTS ${CPACK_PROPERTIES_FILE})
  include(${CPACK_PROPERTIES_FILE})
endif()
