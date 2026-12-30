; A sasizza - standalone NTSC/PAL 2A03 / MMC3
; Fixed PRG $c000-$ffff. R6 = score, maps or titles. R7 = filter responses.
; The music uses no DPCM, OAM DMA, mapper IRQ or external input.
.setcpu "6502"
.include "layout.inc"
r         = $20
step      = r+10
grain     = r+12
amp       = r+14
src       = r+23
caption   = r+27
cursor    = $40
bank      = $42
phase     = $43
head      = $45
tail      = $47
age1      = $49
age2      = $4a
partial   = $4b
gain      = $4c
prng      = $4e
hi1       = $4f
hi2       = $50
buf       = $0300
.segment "CODE"
volume: .incbin "filters.bin",0,4096
noise:  .incbin "filters.bin",4096,256
ages:
.repeat 64,I
    .byte .min(I+1,63)
.endrepeat
palette: .incbin "palette.bin"

; Padding never modifies registers or carry. Padding in the middle of a
; comparison is avoided because BIT can modify Z, N and V.
.macro wait_cycles cycles
    .assert (cycles)>=0 .and (cycles)<>1, error, "invalid delay"
    .if (cycles) .mod 2
        bit $00
    .endif
    .repeat (cycles)/2-((cycles) .mod 2)
        nop
    .endrepeat
.endmacro

reset:
    sei
    cld
    ldx #$ff
    txs
    inx
    stx $2000
    stx $2001
    stx $4010
    stx $4015
    stx $e000
    stx $a000
    lda #$40
    sta $4017
    sta $4011
    bit $2002
:   bit $2002
    bpl :-
    txa
:   sta $00,x
    sta $0200,x
    lda #64
    sta buf,x
    lda #0
    inx
    bne :-
:   bit $2002
    bpl :-
    lda #7
    sta $8000
    lda #61
    sta $8001
    lda #6
    sta $8000
    lda #(51+START_MAP/8)
    sta $8001
    lda #$3f
    sta $2006
    stx $2006
:   lda palette,x
    sta $2007
    inx
    cpx #16
    bne :-
    lda #$20
    sta $2006
    lda #0
    sta $2006
    tax
    .repeat 2
       .repeat 4,I
:         lda $8000+(START_MAP .mod 8)*1024+256*I,x
          sta $2007
          inx
          bne :-
       .endrepeat
    .endrepeat
    lda #0
    sta $8001
    sta $2005
    sta $2005
    lda #$80
    sta cursor+1
    lda #$a0
    sta head+1
    sta tail+1
    lda #63
    sta age1
    sta age2
    lda #$ff
    sta hi1
    sta hi2
    lda #$0f
    sta $4015
    lda #8
    sta $4001
    sta $4005
    .if START_MAP
        lda #NOISE_START
        sta prng
    .endif
    jsr load_a
    jsr load_b
    jsr advance
    lda r+22
    sta $8001
:   bit $2002
    bpl :-
    lda #$90
    sta $2000
    .if START_MAP = 0
        lda #$0a
        sta $2001
    .endif
idle:
    jmp idle
irq:rti

; 121 clocks including JSR and RTS. X is the write index. Each glottal
; pulse starts an impulse. The previous response keeps ringing underneath.
.align 256
sample:
    clc
    lda phase
    adc step
    sta phase
    lda phase+1
    adc step+1
    sta phase+1
    bcc normal
    lda head
    sta tail
    lda head+1
    sta tail+1
    lda age1
    sta age2
    lda grain
    sta head
    lda grain+1
    sta head+1
    lda #0
    sta age1
mix:
    ldy age1
    lda ages,y
    sta age1
    lda (head),y
    sta partial
    ldy age2
    lda ages,y
    sta age2
    lda (tail),y
    clc
    adc partial
    tay
scale:
    lda (gain),y
    sta buf,x
    inx
    rts
normal:
    lda step+1
    beq fricative
    wait_cycles 26
    jmp mix
fricative:
    ; 3+3+3 cycles already used in normal path. 37+40 before scale.
    ldy prng
    inc prng
    lda noise,y
    tay
    wait_cycles 51
    jmp scale
.assert >sample = >fricative, error, "sample crosses a page"

load_a:
    ldy #0
    .repeat 16,I
        lda (cursor),y
        sta r+I
        iny
    .endrepeat
    rts
load_b:
    ldy #16
    .repeat 16,I
        lda (cursor),y
        sta r+16+I
        iny
    .endrepeat
    rts

.align 256
advance:
    ; 20 cycles to advance the aligned 32 byte pointer, even on carry
    clc
    lda cursor
    adc #32
    sta cursor
    lda cursor+1
    adc #0
    sta cursor+1
    ; rewind at the final score page (the last bank is padded to 8 rows)
    ldx bank
    cpx #LAST_BANK
    beq last
    cmp #$a0
    beq crossbank
    wait_cycles 21
    rts
crossbank:
    inc bank
    lda #$80
    sta cursor+1
    wait_cycles 10
    rts
last:
    cmp #LAST_PAGE
    bne stay
    lda cursor
    cmp #LAST_OFFSET
    bne nope
    lda #0
    sta bank
    lda #$80
    sta cursor+1
    bit $00
    rts
nope:
    wait_cycles 12
    rts
stay:
    wait_cycles 19
    rts
.assert >advance = >stay, error, "advance crosses a page"

.macro dac pos
    lda buf+pos
    sta $4011
.endmacro
.macro pixels
    .repeat 16
        lda (src),y
        sta $2007
        iny
    .endrepeat
.endmacro
.macro textrow
    .repeat 16
        lda (caption),y
        sta $2007
        iny
    .endrepeat
.endmacro
.macro pulse base,off,old
    .local skip,done
    lda r+off
    sta base
    lda r+off+1
    sta base+2
    lda r+off+2
    cmp old
    beq skip
    sta old
    sta base+3
    jmp done
skip:
    wait_cycles 9
done:
.endmacro

; 118 NTSC or 132 PAL DAC deadlines. First 8 also replace 128 bytes of the hidden
; nametable. Captions occupy row 26 of each nametable.
.align 256
nmi:
    dac 0
    bit $2002
    lda r+25
    sta $2006
    lda r+26
    sta $2006
    ldy #0
    pixels
    wait_cycles 48-ADJUST
    .repeat 3,I
        dac 1+I
        pixels
        wait_cycles 68-ADJUST
    .endrepeat
    dac 4
    lda caption+1
    bne :+
    jmp plain
:
    lda #60
    sta $8001
    ldy #0
    textrow
    wait_cycles 54-ADJUST
    dac 5
    textrow
    lda r+22
    sta $8001
    ldy #96
    wait_cycles 56-ADJUST
    jmp resume
plain:
    pixels
    wait_cycles 60-ADJUST
    dac 5
    pixels
    wait_cycles 68-ADJUST
resume:
    .repeat 2,I
        dac 6+I
        pixels
        wait_cycles 68-ADJUST
    .endrepeat
    dac 8
    .repeat 4,I
        lda #2+I
        sta $8000
        lda r+15+I
        sta $8001
    .endrepeat
    lda #6
    sta $8000
    lda r+19
    sta $2000
    lda r+20
    sta $2005
    lda r+21
    sta $2005
    lda bank
    sta $8001
    .if START_MAP
        ; The store opens with three CHR sets. Enable the picture only
        ; after the first NMI has installed its top set and scroll.
        lda #$0a
        sta $2001
        wait_cycles 152-ADJUST
    .else
        wait_cycles 158-ADJUST
    .endif
    dac 9
    pulse $4000,0,hi1
    pulse $4004,3,hi2
    lda r+6
    sta $400a
    lda r+7
    sta $400b
    asl a
    lda #0
    rol a
    ora #$80
    sta $4008
    lda r+8
    sta $400c
    lda r+9
    sta $400e
    lda #0
    sta $400f
    wait_cycles 134-ADJUST
    dac 10
    jsr load_a
    wait_cycles 70-ADJUST
    dac 11
    jsr load_b
    wait_cycles 70-ADJUST
    dac 12
    jsr advance
    lda amp
    sta gain+1
    lda r+22
    sta $8001
    ldx #0
    wait_cycles 167-ADJUST
single:
    lda buf+13,x
    sta $4011
    jsr sample
    ; Ordinary samples keep the same two-clock instruction cadence.
    cpx #FIRST
    beq to_middle
    cpx #SECOND
    beq to_bottom
    wait_cycles 110
next_sample:
    cpx #(OUTCOUNT-26)
    bne single
    dac OUTCOUNT-13
    jsr sample
    jsr sample
    jmp last_twelve
to_middle:
    jmp middle
to_bottom:
    jmp bottom
last_twelve:
    .repeat 12,I
        dac OUTCOUNT-12+I
        jsr sample
        jsr sample
        wait_cycles 3
    .endrepeat
    rti
; 118 clocks from CPX to next_sample on every path. The original silent
; delay is used to change the pattern dictionaries twice per picture.
; CPU register X is the sample position. Leave the score register selected.
.macro switch_set first
    ldy r+29
    .repeat 3,I
        lda #2+I
        sta $8000
        lda splits+first+I*64,y
        sta $8001
    .endrepeat
    lda #6
    sta $8000
.endmacro
.assert >single = >last_twelve, error, "branch penalty"
middle:
    switch_set 0
    wait_cycles 56
    jmp next_sample
bottom:
    switch_set 192
    lda #5
    sta $8000
    lda #0
    sta $8001
    lda #6
    sta $8000
    wait_cycles 34
    jmp next_sample
.align 256
splits: .incbin "splits.bin"
.segment "VECTORS"
.word nmi,reset,irq
