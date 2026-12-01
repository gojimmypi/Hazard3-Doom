# SPDX-License-Identifier: Apache-2.0
set(CMAKE_SYSTEM_NAME Generic)
set(CMAKE_SYSTEM_PROCESSOR riscv32)
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)

set(RISCV_PREFIX "" CACHE STRING "RISC-V GNU tool prefix (or absolute prefix)")
list(APPEND CMAKE_TRY_COMPILE_PLATFORM_VARIABLES RISCV_PREFIX)

# Find a complete pair in one directory; never mix compiler and objcopy
# from different installations. Search host directories, not the target root.
function(hazard3_find_gnu_pair directory prefix result)
    find_program(compiler NAMES "${prefix}gcc" PATHS "${directory}"
        NO_DEFAULT_PATH NO_CMAKE_FIND_ROOT_PATH NO_CACHE)
    find_program(objcopy NAMES "${prefix}objcopy" PATHS "${directory}"
        NO_DEFAULT_PATH NO_CMAKE_FIND_ROOT_PATH NO_CACHE)
    if(compiler AND objcopy)
        get_filename_component(compiler_dir "${compiler}" DIRECTORY)
        set(${result} "${compiler_dir}/${prefix}" PARENT_SCOPE)
    else()
        set(${result} "" PARENT_SCOPE)
    endif()
endfunction()

set(requested_prefix "${RISCV_PREFIX}")
if(requested_prefix STREQUAL "")
    set(requested_prefix "$ENV{TOOLCHAIN_PREFIX}")
endif()

cmake_path(CONVERT "$ENV{PATH}" TO_CMAKE_PATH_LIST host_path NORMALIZE)
set(selected_prefix "")
if(NOT requested_prefix STREQUAL "")
    # An explicit selection must work; do not silently fall back.
    get_filename_component(prefix_dir "${requested_prefix}" DIRECTORY)
    get_filename_component(prefix_name "${requested_prefix}" NAME)
    if(NOT prefix_dir STREQUAL "")
        if(NOT IS_ABSOLUTE "${requested_prefix}")
            message(FATAL_ERROR "Use an absolute RISC-V toolchain path or a bare prefix: ${requested_prefix}")
        endif()
        hazard3_find_gnu_pair("${prefix_dir}" "${prefix_name}" selected_prefix)
    else()
        foreach(directory IN LISTS host_path)
            hazard3_find_gnu_pair("${directory}" "${prefix_name}" selected_prefix)
            if(NOT selected_prefix STREQUAL "")
                break()
            endif()
        endforeach()
    endif()
    if(selected_prefix STREQUAL "")
        message(FATAL_ERROR
            "Incomplete RISC-V toolchain: ${requested_prefix}\n"
            "Both ${prefix_name}gcc and ${prefix_name}objcopy must exist in the same directory.\n"
            "Check RISCV_PREFIX, TOOLCHAIN_PREFIX and PATH; use a fresh build directory when changing toolchains.")
    endif()
else()
    # Match the supported bare-metal prefixes used by Hazard3-Doom.
    foreach(prefix IN ITEMS riscv32-unknown-elf- riscv-none-elf- riscv64-unknown-elf-)
        foreach(directory IN LISTS host_path)
            hazard3_find_gnu_pair("${directory}" "${prefix}" selected_prefix)
            if(NOT selected_prefix STREQUAL "")
                break()
            endif()
        endforeach()
        if(NOT selected_prefix STREQUAL "")
            break()
        endif()
    endforeach()
    if(selected_prefix STREQUAL "")
        hazard3_find_gnu_pair("/opt/riscv/bin" "riscv32-unknown-elf-" selected_prefix)
    endif()
    if(selected_prefix STREQUAL "")
        message(FATAL_ERROR
            "No complete RISC-V GNU toolchain found (gcc and objcopy).\n"
            "Checked riscv32-unknown-elf-, riscv-none-elf-, riscv64-unknown-elf- on PATH and /opt/riscv/bin.\n"
            "Set -DRISCV_PREFIX=/absolute/path/to/riscv32-unknown-elf- or export TOOLCHAIN_PREFIX.")
    endif()
endif()

# Retain the resolved absolute prefix for regeneration and try_compile.
set(RISCV_PREFIX "${selected_prefix}" CACHE STRING "RISC-V GNU tool prefix (or absolute prefix)" FORCE)
get_property(prefix_printed GLOBAL PROPERTY HAZARD3_RISCV_PREFIX_PRINTED)
if(NOT prefix_printed)
    message(STATUS "Hazard3 RISC-V toolchain prefix: ${RISCV_PREFIX}")
    set_property(GLOBAL PROPERTY HAZARD3_RISCV_PREFIX_PRINTED TRUE)
endif()
set(CMAKE_C_COMPILER "${RISCV_PREFIX}gcc")
set(CMAKE_ASM_COMPILER "${RISCV_PREFIX}gcc")
set(CMAKE_OBJCOPY "${RISCV_PREFIX}objcopy")
set(rv_flags "-march=rv32imac_zicsr_zifencei -mabi=ilp32 -msmall-data-limit=0 -mno-relax")
set(CMAKE_C_FLAGS_INIT "${rv_flags} -ffreestanding -fno-builtin -fno-stack-protector -ffunction-sections -fdata-sections")
set(CMAKE_ASM_FLAGS_INIT "${rv_flags}")
