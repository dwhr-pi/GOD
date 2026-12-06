# SOURCE BUILD: GOD Pure Assembler Edition – RISC-V 64 Entry (REQ-0170)
# Architecture: RISC-V RV64GC (GNU Assembler)
# Standard: POSIX IEEE 1003.1-2024 (Direct ecall, no C / glibc dependency)

.section .data
msg:
    .string "GOD Pure Assembler Edition - RISC-V 64\n"
msg_len = . - msg

.section .text
.global _start

_start:
    # POSIX sys_write(1, msg, msg_len)
    li      a7, 64          # syscall number for sys_write
    li      a0, 1           # file descriptor (stdout)
    la      a1, msg         # buffer address
    li      a2, msg_len     # buffer length
    ecall                   # invoke kernel syscall

    # POSIX sys_exit(0)
    li      a7, 93          # syscall number for sys_exit
    li      a0, 0           # exit code 0
    ecall                   # terminate process cleanly