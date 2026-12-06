; SOURCE BUILD: GOD Pure Assembler Edition – x86_64 Bare-Metal / POSIX Syscall Entry (REQ-0170)
; Architecture: x86_64 (NASM / FASM syntax)
; Standard: POSIX IEEE 1003.1-2024 (Direct syscall, no C / glibc dependency)

section .data
    msg db "GOD Pure Assembler Edition – Alpha Apollo", 0x0A
    msg_len equ $ - msg

section .text
    global _start

_start:
    ; POSIX sys_write(1, msg, msg_len)
    mov rax, 1          ; syscall number for sys_write
    mov rdi, 1          ; file descriptor (stdout)
    mov rsi, msg        ; buffer address
    mov rdx, msg_len    ; buffer length
    syscall             ; invoke kernel syscall

    ; POSIX sys_exit(0)
    mov rax, 60         ; syscall number for sys_exit
    mov rdi, 0          ; exit code 0
    syscall             ; terminate process cleanly