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
    lda $dd00
    ora #3
    sta $dd00
    lda $dd02
    ora #3
    sta $dd02
    ldx #0
fill:
    lda screenMap,x
    sta $0400,x
    lda screenMap+$100,x
    sta $0500,x
    lda screenMap+$200,x
    sta $0600,x
    lda screenMap+$300,x
    sta $0700,x
    lda colors,x
    sta $d800,x
    lda colors+$100,x
    sta $d900,x
    lda colors+$200,x
    sta $da00,x
    lda colors+$300,x
    sta $db00,x
    inx
    bne fill
    lda #$08
    sta $d016
    lda #$18
    sta $d018
    lda #$1b
    sta $d011

waitHigh:
    bit $d011
    bpl waitHigh
frameFlip:
    lda $d018
    eor #2
    sta $d018
waitLow:
    bit $d011
    bmi waitLow
    jmp waitHigh

screenMap:
.import binary "screen.bin"
.fill 24, 0
colors:
.import binary "colors.bin"
.fill 24, 0

*=$2000
.import binary "charset-0.bin"
*=$2800
.import binary "charset-1.bin"
