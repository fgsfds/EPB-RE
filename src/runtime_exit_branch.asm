; Watcom runtime code.
bits 32
%ifndef PART
%define PART 0
%endif
%if PART = 2
org START_ADDRESS + 1
%else
org START_ADDRESS
%endif

%if PART = 0 || PART = 1
    db 0x00
%endif
%if PART = 0 || PART = 2
    jmp near LINK_ADDRESS_1
    test eax, eax
    jne near FLUSH
    call LINK_ADDRESS_3
    xor eax, eax
    ret
%endif
