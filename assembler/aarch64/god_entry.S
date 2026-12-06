// SOURCE BUILD: GOD Pure Assembler Edition – AArch64 Bare-Metal / POSIX Syscall Entry (REQ-0170)
// Architecture: ARM64 (AArch64 GNU Assembler)
// Standard: POSIX IEEE 1003.1-2024 (Direct svc #0x0, no C / glibc dependency)

.section .data
msg:
    .ascii "GOD Pure Assembler Edition - AArch64\n"
msg_len = . - msg

.section .text
.global _start

_start:
    // POSIX sys_write(1, msg, msg_len)
    mov     x8, 64          // syscall number for sys_write
    mov     x0, 1           // file descriptor (stdout)
    adr     x1, msg         // buffer address
    mov     x2, msg_len     // buffer length
    svc     #0x0            // invoke kernel syscall

    // POSIX sys_exit(0)
    mov     x8, 93          // syscall number for sys_exit
    mov     x0, 0           // exit code 0
    svc     #0x0            // terminate process cleanly