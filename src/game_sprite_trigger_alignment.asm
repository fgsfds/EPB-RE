; Retained compiler alignment after the sprite-trigger routines.
bits 32
%ifndef GAME_UPDATE
%define GAME_UPDATE 1
%endif
    lea eax, [dword eax + 0]
%if !GAME_UPDATE
    lea edx, [dword edx + 0]
%endif
