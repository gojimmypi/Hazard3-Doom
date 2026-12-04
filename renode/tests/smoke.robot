*** Settings ***
Library          String

*** Variables ***
${PASS_WORD}     0x600d600d
${RESULT}        0x0001ffc0
${GPIO}          0x40008000

*** Keywords ***
Load Script
    [Arguments]    ${name}
    ${path}=    Replace String    ${CURDIR}/../scripts/${name}.resc    \\    /
    ${path}=    Replace String    ${path}    ${SPACE}    \\${SPACE}
    Execute Command    include @${path}

Word Should Equal
    [Arguments]    ${address}    ${expected}
    ${actual}=    Execute Command    sysbus ReadDoubleWord ${address}
    Should Be Equal As Integers    ${actual}    ${expected}    Word at ${address}

Check LED Pattern
    [Arguments]    ${pattern}
    FOR    ${pin}    IN RANGE    8
        ${tester}=    Create LED Tester    sysbus.gpio.led${pin}    defaultTimeout=0
        ${state}=    Evaluate    bool(int($pattern, 0) & (1 << $pin))
        Assert LED State    ${state}    testerId=${tester}
    END

*** Test Cases ***
Reference RISC-V Platform Executes Raw Instructions
    # Reproduce the installation smoke test without a compiler or guest ELF.
    Execute Command    mach create "riscv-reference"
    Execute Command    machine LoadPlatformDescription @platforms/cpus/miv.repl
    Execute Command    sysbus WriteDoubleWord 0x80000000 0x02A00293
    Execute Command    sysbus WriteDoubleWord 0x80000004 0x00128313
    Execute Command    sysbus WriteDoubleWord 0x80000008 0x0000006F
    Execute Command    sysbus.cpu PC 0x80000000
    Execute Command    sysbus.cpu Step
    ${pc}=    Execute Command    sysbus.cpu PC
    Should Be Equal As Integers    ${pc}    0x80000004
    ${t0}=    Execute Command    sysbus.cpu GetRegister "T0"
    Should Be Equal As Integers    ${t0}    42
    Execute Command    sysbus.cpu Step
    ${pc}=    Execute Command    sysbus.cpu PC
    Should Be Equal As Integers    ${pc}    0x80000008
    ${t1}=    Execute Command    sysbus.cpu GetRegister "T1"
    Should Be Equal As Integers    ${t1}    43
    Execute Command    sysbus.cpu Step 3
    ${pc}=    Execute Command    sysbus.cpu PC
    Should Be Equal As Integers    ${pc}    0x80000008
    ${t0}=    Execute Command    sysbus.cpu GetRegister "T0"
    Should Be Equal As Integers    ${t0}    42
    ${t1}=    Execute Command    sysbus.cpu GetRegister "T1"
    Should Be Equal As Integers    ${t1}    43

CPU Executes Selected Standard Instructions
    Load Script    cpu-probe
    Word Should Equal    ${RESULT}    0
    Execute Command    sysbus.cpu Step 128
    Word Should Equal    ${RESULT}    ${PASS_WORD}
    Word Should Equal    0x0001ffc8    0
    Word Should Equal    0x0001ffcc    7
    Word Should Equal    0x0001ffd0    0x12345678
    ${misa}=    Execute Command    sysbus ReadDoubleWord 0x0001ffc4
    Log    Model misa: ${misa}; compare with physical 0x40801106
    # Require RV32, I, M, C; do not spoof or require Hazard3 identity bits.
    ${bits}=    Convert To Integer    ${misa}
    ${selected}=    Evaluate    $bits & 0xc0001105
    Should Be Equal As Integers    ${selected}    0x40001104

GPIO Model Supports Masking And Reset
    Load Script    gpio-platform
    Word Should Equal    ${GPIO}    0
    Execute Command    sysbus WriteDoubleWord ${GPIO} 0xffffffff
    Word Should Equal    ${GPIO}    0xff
    Execute Command    sysbus WriteDoubleWord ${GPIO} 0x123456a5
    Word Should Equal    ${GPIO}    0xa5
    Execute Command    sysbus.gpio Reset
    Word Should Equal    ${GPIO}    0
    Check LED Pattern    0x00

Firmware Drives Eight Virtual LEDs
    Load Script    gpio-probe
    Word Should Equal    ${RESULT}    0
    Execute Command    sysbus.cpu Step 128
    Word Should Equal    ${RESULT}    ${PASS_WORD}
    Word Should Equal    0x0001ffc8    0
    Word Should Equal    0x0001ffcc    3
    Word Should Equal    ${GPIO}    0xa5
    Check LED Pattern    0xa5
