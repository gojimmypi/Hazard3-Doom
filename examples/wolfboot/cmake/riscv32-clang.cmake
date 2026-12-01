# SPDX-License-Identifier: Apache-2.0
# Alternative cross compiler for offline compile/link checks.
set(CMAKE_SYSTEM_NAME Generic)
set(CMAKE_SYSTEM_PROCESSOR riscv32)
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
set(CMAKE_C_COMPILER clang)
set(CMAKE_ASM_COMPILER clang)
set(CMAKE_C_COMPILER_TARGET riscv32-unknown-elf)
set(CMAKE_ASM_COMPILER_TARGET riscv32-unknown-elf)
find_program(CMAKE_OBJCOPY NAMES llvm-objcopy REQUIRED)
set(rv_flags "-march=rv32imac_zicsr_zifencei -mabi=ilp32 -msmall-data-limit=0 -mno-relax")
set(CMAKE_C_FLAGS_INIT "${rv_flags} -ffreestanding -fno-builtin -fno-stack-protector -ffunction-sections -fdata-sections")
set(CMAKE_ASM_FLAGS_INIT "${rv_flags}")
set(CMAKE_EXE_LINKER_FLAGS_INIT "-fuse-ld=lld")
