; Program 1: add 25 + 17, display and store the sum
; addr  bytes    source
; 00:   10 80    LDA 0x80 ; A = 25
; 02:   20 81    LDB 0x81 ; B = 17
; 04:   50       ADD      ; A = 42
; 05:   C0       OUT      ; display 42
; 06:   30 82    STA 0x82 ; M[0x82] = 42
; 08:   F0       HALT
; 80:   19       data = 25
; 81:   11       data = 17
; expected: display [42], 24 cycles, 6 instructions, CPI 4.00, A=42 C=0 Z=0 S=0
