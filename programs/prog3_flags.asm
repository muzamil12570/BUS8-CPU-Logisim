; Program 3: Carry and Sign flags with JC and JS
; addr  bytes    source
; 00:   40 C8    LDI 200  ; A = 200
; 02:   20 80    LDB 0x80 ; B = 100
; 04:   50       ADD      ; A = 44, C = 1
; 05:   A0 08    JC 0x08  ; must jump
; 07:   F0       HALT     ; trap
; 08:   60       SUB      ; A = 200, S = 1
; 09:   B0 0C    JS 0x0C  ; must jump
; 0B:   F0       HALT     ; trap
; 0C:   C0       OUT      ; display 200
; 0D:   F0       HALT
; 80:   64       data = 100
; expected: display [200], 29 cycles, 8 instructions, CPI 3.62, A=200 C=1 Z=0 S=1
