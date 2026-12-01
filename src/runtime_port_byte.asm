; Watcom runtime code.
bits 32
org START_ADDRESS

%ifndef PART
%define PART 0
%endif

%if PART = 0 || PART = 1
    push ebx
    mov ebx, eax
    mov al, dl
    mov edx, ebx
    out dx, al
    pop ebx
    ret
    push edx
    mov edx, eax
    sub eax, eax
    in al, dx
    pop edx
    ret
%endif
%if PART = 0 || PART = 2
    db 0x00
%endif
