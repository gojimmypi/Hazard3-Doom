# SPDX-License-Identifier: Apache-2.0
cmake_minimum_required(VERSION 3.21)
project(hazard3_wolfboot_blinky LANGUAGES C)

option(HAZARD3_TARGET "Build bare-metal Hazard3 RV32 firmware" OFF)
option(HAZARD3_WOLFBOOT "Build the optional SDRAM wolfBoot verifier" OFF)
set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_library(blinky_pattern STATIC blinky/pattern.c)
target_include_directories(blinky_pattern PUBLIC blinky)

if(HAZARD3_TARGET)
    if(NOT CMAKE_CROSSCOMPILING OR NOT CMAKE_SYSTEM_PROCESSOR STREQUAL "riscv32")
        message(FATAL_ERROR "Use a fresh build directory and the RV32 toolchain file")
    endif()
    enable_language(ASM)
    add_executable(blinky blinky/start.S blinky/hazard3.c)
    target_link_libraries(blinky PRIVATE blinky_pattern)
    set_target_properties(blinky PROPERTIES SUFFIX ".elf")
    set(linker_script "${CMAKE_CURRENT_SOURCE_DIR}/blinky/link.ld")
    set_property(TARGET blinky APPEND PROPERTY LINK_DEPENDS "${linker_script}")
    target_link_options(blinky PRIVATE
        -nostdlib -Wl,--gc-sections -Wl,--build-id=none
        "-T${linker_script}" "-Wl,-Map,$<TARGET_FILE_DIR:blinky>/blinky.map")
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    add_custom_command(TARGET blinky POST_BUILD
        COMMAND "${CMAKE_OBJCOPY}" -O binary "$<TARGET_FILE:blinky>"
                "$<TARGET_FILE_DIR:blinky>/blinky.bin"
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/check_image.py"
                "$<TARGET_FILE:blinky>" "$<TARGET_FILE_DIR:blinky>/blinky.bin"
        VERBATIM)
    if(HAZARD3_WOLFBOOT)
        add_subdirectory(secure)
    endif()
else()
    if(HAZARD3_WOLFBOOT)
        message(FATAL_ERROR "HAZARD3_WOLFBOOT requires HAZARD3_TARGET=ON")
    endif()
    if(CMAKE_CROSSCOMPILING)
        message(FATAL_ERROR "Set HAZARD3_TARGET=ON for a cross build")
    endif()
    include(CTest)
    add_executable(blinky_host blinky/host.c)
    target_link_libraries(blinky_host PRIVATE blinky_pattern)
    if(BUILD_TESTING)
        add_executable(test_blinky tests/test_pattern.c)
        target_link_libraries(test_blinky PRIVATE blinky_pattern)
        add_test(NAME blinky_pattern COMMAND test_blinky)
        add_test(NAME blinky_host COMMAND blinky_host)
        add_executable(test_secure_gate tests/test_secure_gate.c secure/gate.c)
        target_include_directories(test_secure_gate PRIVATE secure)
        add_test(NAME secure_gate COMMAND test_secure_gate)
    endif()
endif()

# Do not assume every non-MSVC compiler uses GCC-compatible flags.
foreach(target blinky_pattern blinky blinky_host test_blinky test_secure_gate)
    if(TARGET ${target})
        if(MSVC)
            target_compile_options(${target} PRIVATE /W4 /WX)
        elseif(CMAKE_C_COMPILER_ID MATCHES "^(GNU|Clang)$")
            target_compile_options(${target} PRIVATE
                $<$<COMPILE_LANGUAGE:C>:-Wall;-Wextra;-Werror>)
        endif()
    endif()
endforeach()
