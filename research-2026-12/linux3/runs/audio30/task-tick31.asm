10037070 mrc p15, #0, r0, c0, c0, #5
10037074 ldr r5, [pc, #0x22c]
10037078 and r0, r0, #3
1003707c ldr r0, [r5, r0, lsl #2]
10037080 cmp r0, #0
10037084 beq #0x100370b0
10037088 ldrb r0, [r0, #0x2b]
1003708c cmp r0, #8
10037090 cmpne r0, #0
10037094 bne #0x100370b0
10037098 mrc p15, #0, r0, c0, c0, #5
1003709c ldr r1, [pc, #0x208]
100370a0 and r0, r0, #3
100370a4 ldr r0, [r1, r0, lsl #2]
100370a8 cmp r0, #0
100370ac blle #0x100341b0
100370b0 ldr sb, [pc, #-0x270]
100370b4 mov sl, #0
100370b8 ldr r0, [sb]
100370bc ldr r2, [sb, #8]
100370c0 ldr r1, [sb, #0xc]
100370c4 adds r0, r0, r2
100370c8 adc r1, r1, #0
100370cc strd r0, r1, [sb, #8]
100370d0 ldr r4, [r5, sl, lsl #2]
100370d4 cmp r4, #0
100370d8 beq #0x1003711c
100370dc ldrsh r0, [r4, #0x26]
100370e0 ldr r1, [sb]
100370e4 cmp r0, #0
100370e8 ldrgt r0, [r4, #0xac]
100370ec ldrle r0, [r4, #0xb0]
100370f0 add r0, r0, r1
100370f4 strgt r0, [r4, #0xac]
100370f8 strle r0, [r4, #0xb0]
100370fc mov r0, r4
10037100 bl #0x10034700
10037104 cmp r0, #0
10037108 beq #0x1003711c
1003710c mov r0, r4
10037110 bl #0x10034668
10037114 cmp r0, #0
10037118 movne fp, #1
1003711c add sl, sl, #1
10037120 cmp sl, #4
10037124 blt #0x100370d0
1003d45c ldr r0, [r4, #0xac]
1003d460 cmp r7, #0
1003d464 str r0, [r6]
1003d468 ldr r0, [r4, #0xb0]
1003d46c str r0, [r6, #4]
1003d470 beq #0x1003d480
1003d474 mov r0, #0
1003d478 str r0, [r4, #0xac]
1003d47c str r0, [r4, #0xb0]
