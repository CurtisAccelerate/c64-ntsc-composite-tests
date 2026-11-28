*=$0801
BasicUpstart2(start)

start:
    sei
    lda #$35
    sta $01
    lda #0
    sta $d01a
    sta $d015
    sta $d020
    sta $d021
    lda $dd02
    ora #3
    sta $dd02
    lda $dd00
    ora #3
    sta $dd00
    lda #$08
    sta $d016
    ldx #0
fill:
    lda #$10
    sta $0400,x
    sta $0500,x
    sta $0600,x
    sta $0700,x
    sta $4400,x
    sta $4500,x
    sta $4600,x
    sta $4700,x
    lda #1
    sta $d800,x
    sta $d900,x
    sta $da00,x
    sta $db00,x
    inx
    bne fill
    lda #$18
    sta $d018
    lda #$3b
    sta $d011

waitHigh:
    bit $d011
    bpl waitHigh
frameFlip:
    lda $dd00
    eor #1
    sta $dd00
waitLow:
    bit $d011
    bmi waitLow
    jmp waitHigh

*=$2000
.import binary "bitmap-0.bin"
*=$6000
.import binary "bitmap-1.bin"
