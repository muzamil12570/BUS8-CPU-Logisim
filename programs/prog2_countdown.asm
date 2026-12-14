; Program 2: count down 5..1 with SUB, JZ and JMP
; addr  bytes    source
; 00:   40 05    LDI 5    ; counter
; 02:   20 80    LDB 0x80 ; B = 1
; 04:   C0       OUT      ; LOOP: show A
; 05:   60       SUB      ; A = A - B
; 06:   90 0A    JZ 0x0A  ; leave when A = 0
; 08:   80 04    JMP 0x04 ; repeat
; 0A:   F0       HALT     ; DONE
; 80:   01       data = 1
; expected: display [5, 4, 3, 2, 1], 78 cycles, 22 instructions, CPI 3.55, A=0 C=0 Z=1 S=0
