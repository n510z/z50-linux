1006907e push {r4, r5, r6, lr}
10069080 mov r4, r0
10069082 ldr r0, [pc, #0x330] ; 0xc1d43e90
10069084 movs r6, #1
10069086 subs r0, #0xc
10069088 bl #0x10172f44
1006908c ldr r0, [r4, #8]
1006908e cbnz r0, #0x100690d2
10069090 ldr r5, [pc, #0x31c] ; 0xc1801ea8
10069092 subs r5, #0xc
10069094 ldr r0, [r5, #4]
10069096 bl #0x101d91d6
1006909a ldrb r0, [r4, #0xc]
1006909c cmp r0, #8
1006909e beq #0x100690b6
100690a0 ldr r0, [r5]
100690a2 cbnz r0, #0x100690ac
100690a4 ldr r1, [pc, #0x310] ; 0x10014
100690a6 ldr r0, [r5, #4]
100690a8 bl #0x101d9250
100690ac ldr r0, [r4, #0x10]
100690ae ldr r1, [r5]
100690b0 orrs r0, r1
100690b2 str r0, [r5]
100690b4 b #0x100690c0
100690b6 ldr r1, [pc, #0x300] ; 0x10014
100690b8 ldr r0, [r5, #4]
100690ba subs r1, r1, #1
100690bc bl #0x101d9250
100690c0 ldr r1, [r4, #0x1c]
100690c2 movs r0, #0
100690c4 str r0, [r1, #0x60]
100690c6 movs r0, #1
100690c8 str r0, [r4, #8]
100690ca movs r6, #0
100690cc ldr r0, [r5, #4]
100690ce bl #0x101d91d8
100690d2 ldr r0, [pc, #0x2e0] ; 0xc1d43e90
100690d4 subs r0, #0xc
100690d6 bl #0x10172f3e
100690da mov r0, r6
100690dc pop {r4, r5, r6, pc}
100690de push {r4, r5, r6, lr}
100690e0 mov r5, r0
100690e2 ldr r0, [pc, #0x2d0] ; 0xc1d43e90
100690e4 subs r0, #0xc
100690e6 bl #0x10172f44
100690ea ldr r0, [r5, #8]
100690ec cbz r0, #0x10069120
100690ee ldr r1, [r5, #0x1c]
100690f0 movs r0, #1
100690f2 str r0, [r1, #0x60]
100690f4 ldr r4, [pc, #0x2b8] ; 0xc1801ea8
100690f6 subs r4, #0xc
100690f8 ldr r0, [r4, #4]
100690fa bl #0x101d91d6
100690fe ldrb r0, [r5, #0xc]
10069100 cmp r0, #8
10069102 beq #0x1006912c
10069104 ldr r1, [r5, #0x10]
10069106 ldr r0, [r4]
10069108 bics r0, r1
1006910a str r0, [r4]
1006910c bne #0x10069116
1006910e ldr r1, [pc, #0x2a8] ; 0x10014
10069110 ldr r0, [r4, #4]
10069112 bl #0x101d9288
10069116 movs r0, #0
10069118 str r0, [r5, #8]
1006911a ldr r0, [r4, #4]
1006911c bl #0x101d91d8
10069120 ldr r0, [pc, #0x290] ; 0xc1d43e90
10069122 pop.w {r4, r5, r6, lr}
10069126 subs r0, #0xc
10069128 b.w #0x10172f3e
1006912c ldr r1, [pc, #0x288] ; 0x10014
1006912e subs r1, r1, #1
10069130 b #0x10069110
10069132 ldr r0, [r0, #0x1c]
10069134 ldr r2, [r0, #0x48]
10069136 mov.w r0, #0
1006913a cbz r1, #0x1006914a
1006913c cmp r1, #1
1006913e beq #0x1006914e
10069140 cmp r1, #2
10069142 beq #0x10069152
10069144 cmp r1, #3
10069146 bne #0x10069158
10069148 b #0x10069156
1006914a movs r0, #0xc
1006914c b #0x10069158
1006914e movs r0, #0x19
10069150 b #0x10069158
10069152 movs r0, #0x32
10069154 b #0x10069158
10069156 movs r0, #0x4b
10069158 ubfx r1, r2, #0, #9
1006915c movs r2, #0x64
1006915e smulbb r0, r1, r0
10069162 udiv r0, r0, r2
10069166 uxtb r0, r0
10069168 bx lr
1006916a push.w {r4, r5, r6, r7, r8, sb, sl, lr}
1006916e mov.w sl, #0
10069172 mov r4, r1
10069174 mov r5, r0
10069176 mov sb, sl
10069178 bl #0x10069706
1006917c ldrb r1, [r4, #0xb]
1006917e mov r0, sb
10069180 ldrb.w r8, [r4]
10069184 ldrb r2, [r4, #0x17]
10069186 bfi r0, r1, #0xb, #1
1006918a ldrb r3, [r4, #0x18]
1006918c bic r1, r0, #0x400
10069190 ldrb r6, [r4, #0xd]
10069192 ldrb r7, [r4, #0xe]
10069194 mov r0, sb
10069196 bfi r1, r8, #5, #1
1006919a ldr.w lr, [r5, #0x1c]
1006919e ldrb.w ip, [r4, #0xf]
100691a2 bfi r1, r2, #4, #1
100691a6 bfi r1, r3, #3, #1
100691aa bfi r1, r6, #2, #1
100691ae bfi r1, r7, #1, #1
100691b2 bfi r1, ip, #0, #1
100691b6 str.w r1, [lr, #0xc]
100691ba ldrb r6, [r4, #0x10]
100691bc ldrb.w ip, [r4, #0x11]
100691c0 subs r6, r6, #1
100691c2 ldrb r7, [r4, #0x12]
100691c4 ldrb r2, [r4, #0x13]
100691c6 bfi r0, r6, #8, #5
100691ca ldrb r3, [r4, #0x14]
100691cc ldr r6, [r5, #0x1c]
100691ce bfi r0, ip, #7, #1
100691d2 ldrb r1, [r4, #0x15]
100691d4 bfi r0, r7, #4, #2
100691d8 bfi r0, r2, #3, #1
100691dc bfi r0, r3, #2, #1
100691e0 bfi r0, r1, #0, #2
100691e4 str r0, [r6, #0x10]
100691e6 ldr r1, [r5, #0x1c]
100691e8 ldrb r0, [r4, #8]
100691ea str r0, [r1, #8]
100691ec ldr r1, [r5, #0x1c]
100691ee ldrb r0, [r4, #0xc]
100691f0 str r0, [r1, #0x38]
100691f2 ldr r1, [r5, #0x1c]
100691f4 ldrb r0, [r4, #2]
100691f6 str r0, [r1, #0x18]
100691f8 ldr r1, [r5, #0x1c]
100691fa ldrb r0, [r4, #1]
100691fc str r0, [r1, #0x1c]
100691fe ldr r1, [r5, #0x1c]
10069200 ldr r0, [r4, #4]
10069202 str r0, [r1, #0x34]
10069204 ldrb r0, [r5, #0xc]
10069206 cmp r0, #8
10069208 bne #0x10069214
1006920a ldrb r1, [r4, #0x16]
1006920c mov r0, sb
1006920e bfi r0, r1, #1, #3
10069212 mov sb, r0
10069214 ldr r1, [r5, #0x1c]
10069216 str.w sb, [r1, #0x3c]
1006921a mov r0, r5
1006921c ldrb r1, [r4, #9]
1006921e bl #0x10069132
10069222 mov r6, sl
10069224 ldrb r1, [r4, #0xa]
10069226 bfi r6, r0, #8, #8
1006922a mov r0, r5
1006922c bl #0x10069132
10069230 ldr r1, [r5, #0x1c]
10069232 bfi r6, r0, #0, #8
10069236 str r6, [r1, #0x4c]
10069238 pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
1006923c ldr r0, [r0, #0x1c]
1006923e ldr r0, [r0, #0x48]
10069240 ubfx r0, r0, #0, #9
10069244 bx lr
10069246 push {r4, r5, r6, r7, lr}
10069248 ldrd r7, r1, [r0, #0x38]
1006924c movs r3, #0
1006924e cmp r7, r1
10069250 bhi #0x10069256
10069252 movs r3, #1
10069254 b #0x10069292
10069256 ldr r4, [r0, #0x1c]
10069258 ldr r5, [r0, #0x34]
1006925a adds r6, r4, #4
1006925c ldr r2, [r4, #0x14]!
10069260 cbz r5, #0x1006928c
10069262 add.w r5, r5, r1, lsl #1
10069266 b #0x10069278
10069268 ldr r2, [r6]
1006926a adds r1, r1, #1
1006926c strh r2, [r5], #2
10069270 ldr r2, [r0, #0x38]
10069272 cmp r2, r1
10069274 bls #0x10069286
10069276 ldr r2, [r4]
10069278 lsls r2, r2, #0x1a
1006927a bpl #0x10069268
1006927c b #0x10069290
1006927e ldr r2, [r6]
10069280 adds r1, r1, #1
10069282 cmp r7, r1
10069284 bhi #0x1006928a
10069286 movs r3, #1
10069288 b #0x10069290
1006928a ldr r2, [r4]
1006928c lsls r2, r2, #0x1a
1006928e bpl #0x1006927e
10069290 str r1, [r0, #0x3c]
10069292 mov r0, r3
10069294 pop {r4, r5, r6, r7, pc}
10069296 push.w {r4, r5, r6, r7, r8, lr}
1006929a mov.w lr, #0
1006929e mov r6, r1
100692a0 mov r4, r0
100692a2 mov r5, lr
100692a4 lsls r0, r1, #0x1e
100692a6 mov r7, lr
100692a8 bpl #0x10069310
100692aa ldrd r1, r0, [r4, #0x2c]
100692ae movs r2, #0
100692b0 cmp r1, r0
100692b2 bls #0x10069306
100692b4 ldr r3, [r4, #0x1c]
100692b6 ldr.w ip, [r4, #0x28]
100692ba add.w r1, r3, #0x14
100692be cmp.w ip, #0
100692c2 beq #0x100692e6
100692c4 add.w ip, ip, r0, lsl #1
100692c8 ldrh lr, [ip], #2
100692cc str.w lr, [r3]
100692d0 adds r0, r0, #1
100692d2 ldr.w lr, [r4, #0x2c]
100692d6 cmp lr, r0
100692d8 bls #0x100692f4
100692da ldr.w lr, [r1]
100692de lsls.w lr, lr, #0x1b
100692e2 bpl #0x100692c8
100692e4 b #0x10069302
100692e6 str.w lr, [r3]
100692ea adds r0, r0, #1
100692ec ldr.w ip, [r4, #0x2c]
100692f0 cmp ip, r0
100692f2 bhi #0x100692f8
100692f4 movs r2, #1
100692f6 b #0x10069302
100692f8 ldr.w ip, [r1]
100692fc lsls.w ip, ip, #0x1b
10069300 bpl #0x100692e6
10069302 str r0, [r4, #0x30]
10069304 cbz r2, #0x10069310
10069306 ldrd r0, r1, [r4, #0x38]
1006930a cmp r1, r0
1006930c bne #0x10069310
1006930e movs r5, #1
10069310 lsls r0, r6, #0x1d
10069312 bpl #0x10069358
10069314 mov r0, r4
10069316 bl #0x10069246
1006931a cbz r0, #0x10069320
1006931c movs r5, #1
1006931e b #0x10069336
10069320 ldr r2, [r4, #0x1c]
10069322 ldrd r1, r3, [r4, #0x38]
10069326 ldr r0, [r2, #0x4c]
10069328 subs r1, r1, r3
1006932a uxtb r3, r0
1006932c cmp r3, r1
1006932e bls #0x10069336
10069330 bfi r0, r1, #0, #8
10069334 str r0, [r2, #0x4c]
10069336 ldr r0, [r4, #0x1c]
10069338 ldr r0, [r0, #0x20]
1006933a lsls r0, r0, #0x1e
1006933c bmi #0x10069358
1006933e mov r0, r4
10069340 bl #0x10069728
10069344 cbz r0, #0x10069358
10069346 ldrd r0, r1, [r4, #0x38]
1006934a cmp r1, r0
1006934c bne #0x10069358
1006934e lsls r0, r6, #0x18
10069350 mov.w r5, #1
10069354 bmi #0x1006935c
10069356 b #0x10069364
10069358 lsls r0, r6, #0x18
1006935a bpl #0x10069362
1006935c movs r7, #2
1006935e movs r5, #1
10069360 b #0x10069364
10069362 cbz r5, #0x10069368
10069364 strb.w r7, [r4, #0x50]
10069368 mov r0, r5
1006936a b #0x10069078
1006936c push.w {r4, r5, r6, r7, r8, lr}
10069370 ldr r5, [r0, #0x1c]
10069372 movs r7, #0
10069374 mov r4, r0
10069376 ldrb.w r0, [r0, #0x40]
1006937a adds r5, #0x14
1006937c cbz r0, #0x100693a8
1006937e movs r6, #1
10069380 add.w r0, r4, #0x44
10069384 mov r1, r6
10069386 mov r8, r0
10069388 bl #0x10173186
1006938c ldr r0, [r4, #0x1c]
1006938e str r6, [r0, #0x20]
10069390 ldr r0, [r5]
10069392 lsls r0, r0, #0x1d
10069394 bmi #0x100693a2
10069396 movs r3, #0x28
10069398 mov r1, r6
1006939a movs r2, #0
1006939c mov r0, r8
1006939e bl #0x101731ca
100693a2 ldr r0, [r4, #0x1c]
100693a4 str r7, [r0, #0x20]
100693a6 b #0x10069078
100693a8 ldr r0, [r5]
100693aa lsls r0, r0, #0x1d
100693ac bpl #0x100693a8
100693ae b #0x10069078
100693b0 subs r0, r5, #2
100693b2 stm r1!, {r7}
100693b4 subs r6, #0x90
100693b6 stm r1!, {r2, r4, r6, r7}
100693b8 movs r4, r2
100693ba movs r1, r0
100693bc push.w {r3, r4, r5, r6, r7, r8, sb, lr}
100693c0 movs r6, #0
100693c2 mov r4, r0
100693c4 movs r7, #4
100693c6 mov r5, r6
100693c8 str r7, [sp]
100693ca bl #0x10069706
100693ce ldr r1, [r4, #0x1c]
100693d0 movw r2, #0x1ff
100693d4 ldr r0, [r1, #0xc]
100693d6 bic r0, r0, #0x400
100693da str r0, [r1, #0xc]
100693dc ldr r1, [r4, #0x1c]
100693de str r2, [r1, #0x28]
100693e0 strb.w r6, [r4, #0x50]
100693e4 ldr r1, [r4, #0x2c]
100693e6 cbz r1, #0x100693f4
100693e8 ldr r1, [r4, #0x38]
100693ea cbz r1, #0x100693f0
100693ec lsls r1, r0, #0x1a
100693ee bmi #0x100693f8
100693f0 movs r5, #2
100693f2 str r5, [sp]
100693f4 ldr r1, [r4, #0x38]
100693f6 cbz r1, #0x10069418
100693f8 ldr r1, [r4, #0x1c]
100693fa bic r0, r0, #0x400
100693fe orr r5, r5, #0x84
10069402 str r0, [r1, #0xc]
10069404 ldr r2, [r4, #0x1c]
10069406 ldr r1, [r4, #0x38]
10069408 ldr r0, [r2, #0x4c]
1006940a uxtb r3, r0
1006940c cmp r1, r3
1006940e bhs #0x10069422
10069410 bfi r0, r1, #0, #8
10069414 str r0, [r2, #0x4c]
10069416 b #0x10069422
10069418 ldr r0, [r4, #0x1c]
1006941a ldr r1, [r0, #0x10]
1006941c orr r1, r1, #8
10069420 str r1, [r0, #0x10]
10069422 add.w r0, r4, #0x44
10069426 mov r1, r5
10069428 mov r8, r0
1006942a bl #0x10173186
1006942e ldr r0, [r4, #0x1c]
10069430 str r5, [r0, #0x20]
10069432 ldr r0, [r4, #0x1c]
10069434 ldr r1, [r0, #0x3c]
10069436 orr r1, r1, #1
1006943a str r1, [r0, #0x3c]
1006943c mov r0, r4
1006943e bl #0x1006971a
10069442 b #0x1006945a
10069444 movs r3, #0x28
10069446 mov r2, sp
10069448 mov r1, r5
1006944a mov r0, r8
1006944c bl #0x101731ca
10069450 cbz r0, #0x10069478
10069452 ldr r1, [sp]
10069454 mov r0, r8
10069456 bl #0x10173186
1006945a ldr r1, [sp]
1006945c mov r0, r4
1006945e bl #0x10069296
10069462 cmp r0, #0
10069464 beq #0x10069444
10069466 ldr r0, [r4, #0x1c]
10069468 str r6, [r0, #0x20]
1006946a ldrb.w r5, [r4, #0x50]
1006946e cmp r5, #2
10069470 beq #0x10069484
10069472 ldr r0, [r4, #0x38]
10069474 cbz r0, #0x1006947c
10069476 b #0x1006948a
10069478 str r7, [sp]
1006947a b #0x1006945a
1006947c mov r0, r4
1006947e bl #0x1006936c
10069482 b #0x1006948a
10069484 ldr r0, [r4, #0x54]
10069486 cbz r0, #0x1006948a
10069488 movs r5, #4
1006948a ldr r0, [r4, #0x1c]
1006948c str r6, [r0, #0x64]
1006948e mov r0, r4
10069490 bl #0x10069706
10069494 ldr r0, [r4, #0x1c]
10069496 ldr r1, [r0, #0x10]
10069498 bic r1, r1, #8
1006949c str r1, [r0, #0x10]
1006949e mov r0, r5
100694a0 pop.w {r3, r4, r5, r6, r7, r8, sb, pc}
100694a4 push.w {r4, r5, r6, r7, r8, lr}
100694a8 ldr r3, [r0, #0x1c]
100694aa movs r4, #0
100694ac mov r5, r4
100694ae ldr r6, [r3, #0xc]
100694b0 str r4, [r0, #0x2c]
100694b2 str r4, [r0, #0x38]
100694b4 str r4, [r0, #0x30]
100694b6 str r4, [r0, #0x3c]
100694b8 ldr r2, [r3, #0x10]
100694ba lsls r7, r2, #0x1d
100694bc bpl #0x100694d2
100694be ldr r7, [r1, #8]
100694c0 cbz r7, #0x100694c8
100694c2 orr r2, r2, #8
100694c6 b #0x100694d0
100694c8 ldr r7, [r1, #0xc]
100694ca cbz r7, #0x100694d0
100694cc bic r2, r2, #8
100694d0 str r2, [r3, #0x10]
100694d2 ldr r3, [r1]
100694d4 str r3, [r0, #0x28]
100694d6 cbz r3, #0x100694dc
100694d8 ldr r3, [r1, #8]
100694da b #0x100694e2
100694dc lsls r3, r6, #0x1a
100694de bpl #0x100694e4
100694e0 ldr r3, [r1, #0xc]
100694e2 str r3, [r0, #0x2c]
100694e4 ldr r3, [r1, #4]
100694e6 str r3, [r0, #0x34]
100694e8 cbz r3, #0x100694ee
100694ea ldr r2, [r1, #0xc]
100694ec b #0x100694f8
100694ee lsls r3, r6, #0x1a
100694f0 bpl #0x100694fa
100694f2 lsls r2, r2, #0x1d
100694f4 bmi #0x100694fa
100694f6 ldr r2, [r1, #8]
100694f8 str r2, [r0, #0x38]
100694fa ldrb r1, [r1, #0x10]
100694fc strb.w r1, [r0, #0x40]
10069500 str r4, [r0, #0x54]
10069502 ldr r1, [r0, #0x1c]
10069504 str r4, [r1, #0x20]
10069506 ldrb.w r1, [r0, #0x40]
1006950a cmp r1, #5
1006950c bhs #0x10069570
1006950e tbb [pc, r1]
10069512 lsls r3, r0, #0x18
10069514 lsrs r5, r1, #8
10069516 movs r5, r1
10069518 bl #0x1006982c
1006951c b #0x10069522
1006951e bl #0x100693bc
10069522 mov r5, r0
10069524 b #0x10069570
10069526 bl #0x100697ae
1006952a b #0x10069570
1006952c mov r6, r0
1006952e bl #0x10069706
10069532 ldrb.w r2, [r6, #0x24]
10069536 movs r7, #0x64
10069538 ldrb.w r3, [r6, #0x25]
1006953c ldrd r0, r1, [r6, #0x1c]
10069540 muls r2, r1, r2
10069542 muls r1, r3, r1
10069544 udiv r2, r2, r7
10069548 udiv r1, r1, r7
1006954c bfi r4, r2, #8, #8
10069550 bfi r4, r1, #0, #8
10069554 str r4, [r0, #0x4c]
10069556 ldr r0, [r6, #0x1c]
10069558 ldr r1, [r0, #0xc]
1006955a orr r1, r1, #0x400
1006955e str r1, [r0, #0xc]
10069560 ldr r0, [r6, #0x1c]
10069562 ldr r1, [r0, #0x3c]
10069564 orr r1, r1, #1
10069568 str r1, [r0, #0x3c]
1006956a mov r0, r6
1006956c bl #0x1006971a
10069570 mov r0, r5
10069572 b #0x10069078
10069574 ldr r0, [r0, #0x1c]
10069576 ldr r1, [r0, #0x20]
10069578 cmp r1, #0
1006957a bne #0x10069576
1006957c bx lr
1006957e push {r4, r5, r6, lr}
10069580 mov r4, r0
10069582 ldr r0, [r0, #0x54]
10069584 movs r6, #0
10069586 ldrb.w r5, [r4, #0x50]
1006958a cbz r0, #0x10069590
1006958c movs r5, #4
1006958e b #0x1006959e
10069590 cmp r5, #2
10069592 beq #0x1006959e
10069594 ldr r0, [r4, #0x38]
10069596 cbnz r0, #0x1006959e
10069598 mov r0, r4
1006959a bl #0x1006936c
1006959e ldr r0, [r4, #0x1c]
100695a0 str r6, [r0, #0x64]
100695a2 mov r0, r4
100695a4 bl #0x10069706
100695a8 ldr r0, [r4, #0x1c]
100695aa ldr r1, [r0, #0x10]
100695ac bic r1, r1, #8
100695b0 str r1, [r0, #0x10]
100695b2 mov r0, r5
100695b4 pop {r4, r5, r6, pc}
100695b6 ldr r0, [r0, #0x1c]
100695b8 adds r0, r0, #4
100695ba bx lr
100695bc ldr r0, [r0, #0x1c]
100695be bx lr
100695c0 push {r4, r5, r6, lr}
100695c2 mov r4, r0
100695c4 ldr r0, [r0, #0x1c]
100695c6 movs r5, #0
100695c8 ldr r1, [r4, #0x54]
100695ca ldr r0, [r0, #0x10]
100695cc cbnz r1, #0x100695d8
100695ce lsls r0, r0, #0x1c
100695d0 bpl #0x100695d8
100695d2 mov r0, r4
100695d4 bl #0x100698bc
100695d8 ldr r0, [r4, #0x1c]
100695da str r5, [r0, #0x64]
100695dc mov r0, r4
100695de pop.w {r4, r5, r6, lr}
100695e2 b.w #0x10069706
100695e6 ldrb.w r1, [r0, #0x40]
100695ea movs r2, #0
100695ec movs r3, #1
100695ee str r3, [r0, #0x54]
100695f0 cmp r1, #4
100695f2 bhs #0x1006960c
100695f4 tbb [pc, r1]
100695f8 lsls r2, r1, #8
100695fa lsrs r2, r1, #0x20
100695fc ldr r3, [r0, #0x1c]
100695fe movs r1, #0x80
10069600 str r2, [r3, #0x20]
10069602 adds r0, #0x44
10069604 b.w #0x10173180
10069608 ldr r0, [r0, #0x1c]
1006960a str r2, [r0, #0x20]
1006960c bx lr
1006960e ldr r0, [r0, #0x1c]
10069610 ldr r1, [r0, #0x3c]
10069612 orr r1, r1, #1
10069616 str r1, [r0, #0x3c]
10069618 bic r2, r1, #1
1006961c str r2, [r0, #0x3c]!
10069620 ldr r1, [r0]
10069622 lsls r1, r1, #0x1f
10069624 bne #0x10069620
10069626 bx lr
10069628 push {r4, r5, r6, lr}
1006962a mov r5, r0
1006962c ldr r0, [r0, #0x1c]
1006962e movs r6, #0
10069630 ldr r1, [r0, #0x24]
10069632 str r1, [r0, #0x28]
10069634 ldr r0, [r5, #0x1c]
10069636 ldr r4, [r0, #0x20]
10069638 ands r1, r4
1006963a lsls r2, r1, #0x1e
1006963c bpl #0x1006964a
1006963e ldrd r2, r3, [r5, #0x2c]
10069642 cmp r2, r3
10069644 bne #0x1006964a
10069646 bic r4, r4, #2
1006964a lsls r2, r1, #0x1d
1006964c bpl #0x1006965a
1006964e ldrd r2, r3, [r5, #0x38]
10069652 cmp r2, r3
10069654 bne #0x1006965a
10069656 bic r4, r4, #4
1006965a lsls r2, r1, #0x18
1006965c bpl #0x10069660
1006965e mov r4, r6
10069660 str r4, [r0, #0x20]
10069662 ldrb.w r0, [r5, #0x40]
10069666 cmp r0, #1
10069668 beq #0x10069676
1006966a cmp r0, #2
1006966c beq #0x10069676
1006966e cmp r0, #3
10069670 beq #0x10069682
10069672 cmp r0, #4
10069674 bne #0x10069690
10069676 add.w r0, r5, #0x44
1006967a pop.w {r4, r5, r6, lr}
1006967e b.w #0x10173180
10069682 mov r0, r5
10069684 bl #0x10069296
10069688 cmp r0, #0
1006968a beq #0x10069690
1006968c ldr r0, [r5, #0x1c]
1006968e str r6, [r0, #0x20]
10069690 pop {r4, r5, r6, pc}
10069692 ldr r0, [pc, #0x2d0] ; 0xc1801ea8
10069694 b #0x10069628
10069696 ldr r0, [pc, #0x2cc] ; 0xc1801ea8
10069698 adds r0, #0x60
1006969a b #0x10069628
1006969c ldr r0, [pc, #0x2c4] ; 0xc1801ea8
1006969e adds r0, #0xc0
100696a0 b #0x10069628
100696a2 ldr r0, [pc, #0x2c4] ; 0xc1801fc8
100696a4 b #0x10069628
100696a6 ldr r0, [pc, #0x2c0] ; 0xc1801fc8
100696a8 adds r0, #0x60
100696aa b #0x10069628
100696ac ldr r0, [pc, #0x2b8] ; 0xc1801fc8
100696ae adds r0, #0xc0
100696b0 b #0x10069628
100696b2 ldr r0, [pc, #0x2b8] ; 0xc18020e8
100696b4 b #0x10069628
100696b6 ldr r0, [pc, #0x2b4] ; 0xc18020e8
100696b8 adds r0, #0x60
100696ba b #0x10069628
100696bc ldr r0, [pc, #0x2ac] ; 0xc18020e8
100696be adds r0, #0xc0
100696c0 b #0x10069628
100696c2 ldr r0, [pc, #0x2ac] ; 0xc1802208
100696c4 b #0x10069628
100696c6 ldr r0, [pc, #0x2a8] ; 0xc1802208
100696c8 adds r0, #0x60
100696ca b #0x10069628
100696cc ldr r0, [pc, #0x294] ; 0xc1801ea8
100696ce b #0x10069628
100696d0 ldr r0, [pc, #0x290] ; 0xc1801ea8
100696d2 adds r0, #0x60
100696d4 b #0x10069628
100696d6 ldr r0, [pc, #0x290] ; 0xc1801fc8
100696d8 subs r0, #0x60
100696da b #0x10069628
100696dc ldr r0, [pc, #0x288] ; 0xc1801fc8
100696de b #0x10069628
100696e0 ldr r0, [pc, #0x284] ; 0xc1801fc8
100696e2 adds r0, #0x60
100696e4 b #0x10069628
100696e6 ldr r0, [pc, #0x284] ; 0xc18020e8
100696e8 subs r0, #0x60
100696ea b #0x10069628
100696ec ldr r0, [pc, #0x27c] ; 0xc18020e8
100696ee b #0x10069628
100696f0 ldr r0, [pc, #0x278] ; 0xc18020e8
100696f2 adds r0, #0x60
100696f4 b #0x10069628
100696f6 ldr r0, [pc, #0x278] ; 0xc1802208
100696f8 subs r0, #0x60
100696fa b #0x10069628
100696fc ldr r0, [pc, #0x270] ; 0xc1802208
100696fe b #0x10069628
10069700 ldr r0, [pc, #0x26c] ; 0xc1802208
10069702 adds r0, #0x60
10069704 b #0x10069628
10069706 ldr r0, [r0, #0x1c]
10069708 ldr r1, [r0, #0x3c]
1006970a bic r1, r1, #1
1006970e str r1, [r0, #0x3c]!
10069712 ldr r1, [r0]
10069714 lsls r1, r1, #0x1f
10069716 bne #0x10069712
10069718 bx lr
1006971a ldr r0, [r0, #0x1c]
1006971c ldr r1, [r0, #0xc]
1006971e lsls r1, r1, #0x1a
10069720 bmi #0x10069726
10069722 movs r1, #1
10069724 str r1, [r0, #0x64]
10069726 bx lr
10069728 mov r2, r0
1006972a push {r4, r5, r6, r7, lr}
1006972c ldrd r0, r1, [r2, #0x2c]
10069730 movs r6, #0
10069732 mov r5, r6
10069734 cmp r0, r1
10069736 bhi #0x1006973c
10069738 movs r5, #1
1006973a b #0x100697aa
1006973c mov r0, r2
1006973e bl #0x1006923c
10069742 ldrh r3, [r2, #0x3c]
10069744 uxth r0, r0
10069746 subs r3, r1, r3
10069748 uxth r4, r3
1006974a cmp r0, r4
1006974c bls #0x100697aa
1006974e ldr r3, [r2, #0x1c]
10069750 subs r0, r0, r4
10069752 ldr r7, [r2, #0x28]
10069754 uxth r0, r0
10069756 add.w r4, r3, #0x14
1006975a ldr.w ip, [r3, #0x14]
1006975e cbz r7, #0x1006979e
10069760 add.w r6, r7, r1, lsl #1
10069764 b #0x1006977c
10069766 ldrh r7, [r6], #2
1006976a str r7, [r3]
1006976c subs r0, r0, #1
1006976e ldr r7, [r2, #0x2c]
10069770 adds r1, r1, #1
10069772 uxth r0, r0
10069774 cmp r7, r1
10069776 bls #0x10069796
10069778 ldr.w ip, [r4]
1006977c lsls.w r7, ip, #0x1b
10069780 bmi #0x100697a8
10069782 cmp r0, #0
10069784 bne #0x10069766
10069786 b #0x100697a8
10069788 str r6, [r3]
1006978a subs r0, r0, #1
1006978c ldr r7, [r2, #0x2c]
1006978e adds r1, r1, #1
10069790 uxth r0, r0
10069792 cmp r7, r1
10069794 bhi #0x1006979a
10069796 movs r5, #1
10069798 b #0x100697a8
1006979a ldr.w ip, [r4]
1006979e lsls.w r7, ip, #0x1b
100697a2 bmi #0x100697a8
100697a4 cmp r0, #0
100697a6 bne #0x10069788
100697a8 str r1, [r2, #0x30]
100697aa mov r0, r5
100697ac pop {r4, r5, r6, r7, pc}
100697ae push {r4, r5, r6, lr}
100697b0 movs r5, #0
100697b2 mov r4, r0
100697b4 movs r6, #4
100697b6 bl #0x10069706
100697ba ldr r1, [r4, #0x1c]
100697bc movw r2, #0x1ff
100697c0 ldr r0, [r1, #0xc]
100697c2 bic r0, r0, #0x400
100697c6 str r0, [r1, #0xc]
100697c8 ldr r1, [r4, #0x1c]
100697ca str r2, [r1, #0x28]
100697cc strb.w r5, [r4, #0x50]
100697d0 ldr r1, [r4, #0x2c]
100697d2 cbz r1, #0x100697e0
100697d4 ldr r1, [r4, #0x38]
100697d6 cbz r1, #0x100697dc
100697d8 lsls r1, r0, #0x1a
100697da bmi #0x100697e4
100697dc movs r6, #2
100697de mov r5, r6
100697e0 ldr r1, [r4, #0x38]
100697e2 cbz r1, #0x10069804
100697e4 ldr r1, [r4, #0x1c]
100697e6 bic r0, r0, #0x400
100697ea orr r5, r5, #0x84
100697ee str r0, [r1, #0xc]
100697f0 ldr r1, [r4, #0x1c]
100697f2 ldr r2, [r4, #0x38]
100697f4 ldr r0, [r1, #0x4c]
100697f6 uxtb r3, r0
100697f8 cmp r2, r3
100697fa bhs #0x1006980e
100697fc bfi r0, r2, #0, #8
10069800 str r0, [r1, #0x4c]
10069802 b #0x1006980e
10069804 ldr r0, [r4, #0x1c]
10069806 ldr r1, [r0, #0x10]
10069808 orr r1, r1, #8
1006980c str r1, [r0, #0x10]
1006980e ldr r0, [r4, #0x1c]
10069810 str r5, [r0, #0x20]
10069812 ldr r0, [r4, #0x1c]
10069814 ldr r1, [r0, #0x3c]
10069816 orr r1, r1, #1
1006981a str r1, [r0, #0x3c]
1006981c mov r0, r4
1006981e bl #0x1006971a
10069822 mov r1, r6
10069824 mov r0, r4
10069826 pop.w {r4, r5, r6, lr}
1006982a b #0x10069296
1006982c push.w {r4, r5, r6, r7, r8, sb, sl, lr}
10069830 mov.w sl, #0
10069834 mov r4, r0
10069836 mov r5, sl
10069838 mov r8, sl
1006983a mov r6, sl
1006983c bl #0x10069706
10069840 ldr r0, [r4, #0x1c]
10069842 ldr r1, [r0, #0xc]
10069844 bic r1, r1, #0x400
10069848 str r1, [r0, #0xc]
1006984a mov sb, r1
1006984c ldr r0, [r4, #0x1c]
1006984e ldr r1, [r0, #0x3c]
10069850 orr r1, r1, #1
10069854 str r1, [r0, #0x3c]
10069856 mov r0, r4
10069858 bl #0x1006971a
1006985c ldr r7, [r4, #0x1c]
1006985e adds r7, #0x14
10069860 ldr r0, [r7]
10069862 lsls r0, r0, #0x17
10069864 bpl #0x1006986a
10069866 movs r6, #2
10069868 b #0x100698ac
1006986a cbnz r5, #0x1006987a
1006986c mov r0, r4
1006986e bl #0x1006990c
10069872 movs r5, r0
10069874 beq #0x1006987a
10069876 ldr r0, [r4, #0x38]
10069878 cbz r0, #0x10069890
1006987a cmp.w r8, #0
1006987e bne #0x1006989c
10069880 mov r0, r4
10069882 bl #0x10069246
10069886 movs.w r8, r0
1006988a beq #0x1006989c
1006988c ldr r0, [r4, #0x38]
1006988e cbz r0, #0x1006989c
10069890 lsls.w r0, sb, #0x1a
10069894 bmi #0x100698ac
10069896 ldr r0, [r4, #0x38]
10069898 cbz r0, #0x100698a6
1006989a b #0x100698ac
1006989c ldr r0, [r4, #0x54]
1006989e cmp r0, #0
100698a0 beq #0x10069860
100698a2 movs r6, #4
100698a4 b #0x100698ac
100698a6 mov r0, r4
100698a8 bl #0x1006936c
100698ac ldr r1, [r4, #0x1c]
100698ae str.w sl, [r1, #0x64]
100698b2 mov r0, r4
100698b4 bl #0x10069706
100698b8 mov r0, r6
100698ba b #0x10069238
100698bc push.w {r4, r5, r6, r7, r8, sb, sl, lr}
100698c0 ldr r4, [r0, #0x1c]
100698c2 mov r5, r0
100698c4 mov.w r8, #1
100698c8 mov.w sb, #0
100698cc ldr r7, [r4, #0xc]
100698ce adds r0, #0x44
100698d0 adds r4, #0x14
100698d2 mov r1, r8
100698d4 mov sl, r0
100698d6 bl #0x10173186
100698da ldr r0, [r5, #0x1c]
100698dc ldr r6, [pc, #0x84] ; 0xc1801ea8
100698de subs r6, r6, #4
100698e0 str.w r8, [r0, #0x20]
100698e4 ldr r0, [r4]
100698e6 str r0, [r6]
100698e8 lsls r1, r0, #0x1d
100698ea bmi #0x100698f8
100698ec movs r3, #0x28
100698ee mov r1, r8
100698f0 movs r2, #0
100698f2 mov r0, sl
100698f4 bl #0x101731ca
100698f8 ldr r1, [r5, #0x1c]
100698fa lsls r2, r7, #0x1a
100698fc str.w sb, [r1, #0x20]
10069900 bpl #0x1006990a
10069902 ldr r0, [r4]
10069904 str r0, [r6]
10069906 lsls r1, r0, #0x1f
10069908 bne #0x10069902
1006990a b #0x10069238
1006990c push {r4, r5, r6, lr}
1006990e ldrd r2, r1, [r0, #0x2c]
10069912 movs r5, #0
10069914 mov r3, r5
10069916 cmp r2, r1
10069918 bhi #0x1006991e
1006991a movs r3, #1
1006991c b #0x10069960
1006991e ldr r4, [r0, #0x1c]
10069920 ldr r2, [r4, #0x14]
10069922 lsls r6, r2, #0x1d
10069924 bpl #0x10069960
10069926 lsls r2, r2, #0x1a
10069928 bpl #0x10069960
1006992a ldr r2, [r0, #0x20]
1006992c ldr r6, [r0, #0x28]
1006992e subs r2, r2, #1
10069930 cbz r6, #0x1006995a
10069932 add.w r5, r6, r1, lsl #1
10069936 b #0x10069946
10069938 ldrh r6, [r5], #2
1006993c str r6, [r4]
1006993e adds r1, r1, #1
10069940 ldr r6, [r0, #0x2c]
10069942 cmp r6, r1
10069944 bls #0x10069956
10069946 subs r2, r2, #1
10069948 bhs #0x10069938
1006994a b #0x1006995e
1006994c str r5, [r4]
1006994e adds r1, r1, #1
10069950 ldr r6, [r0, #0x2c]
10069952 cmp r6, r1
10069954 bhi #0x1006995a
10069956 movs r3, #1
10069958 b #0x1006995e
1006995a subs r2, r2, #1
1006995c bhs #0x1006994c
1006995e str r1, [r0, #0x30]
10069960 mov r0, r3
10069962 pop {r4, r5, r6, pc}
10069964 subs r0, r5, #2
10069966 stm r1!, {r7}
10069968 subs r0, r1, #7
1006996a stm r1!, {r7}
1006996c movs r0, #0xe8
1006996e stm r1!, {r7}
10069970 movs r2, #8
10069972 stm r1!, {r7}
10069974 ldr r2, [r0, #4]
10069976 ldr r0, [r2]
10069978 ldr r0, [r0]
1006997a ldr r2, [r2, #4]
1006997c ldr r2, [r2]
1006997e ubfx r3, r0, #0x10, #4
10069982 ubfx r2, r2, #0x10, #3
10069986 strb r2, [r1]
10069988 strb r3, [r1, #1]
1006998a strh r0, [r1, #2]
1006998c bx lr
1006998e add.w r0, r0, r0, lsl #3
10069992 add.w r2, r1, r1, lsl #3
10069996 ldr r1, [pc, #0x298] ; 0xc18056d0
10069998 push {r4, r5, r6, lr}
1006999a add.w r0, r1, r0, lsl #5
1006999e add.w r4, r0, r2, lsl #2
100699a2 add.w r1, r4, #0x18
100699a6 mov r0, r4
100699a8 mov r5, r1
100699aa bl #0x10069974
100699ae ldr r0, [r4, #4]
100699b0 ldr r0, [r0, #4]
100699b2 ldr r1, [r0]
100699b4 bic r1, r1, #0x1f0000
100699b8 str r1, [r0]
100699ba ldr r2, [r4, #0x10]
100699bc cmp r2, #0
100699be beq #0x100699ca
100699c0 ldr r0, [r4, #0x1c]
100699c2 mov r1, r5
100699c4 pop.w {r4, r5, r6, lr}
100699c8 bx r2
100699ca pop {r4, r5, r6, pc}
100699cc movs r1, #1
100699ce movs r0, #0
100699d0 b #0x1006998e
100699d2 push.w {r4, r5, r6, r7, r8, lr}
100699d6 ldr.w r8, [pc, #0x258] ; 0xc18056d0
100699da movs r5, #0
100699dc movs r4, #0
100699de add.w r1, r5, r5, lsl #3
100699e2 add.w r7, r8, r1, lsl #5
100699e6 add.w r1, r4, r4, lsl #3
100699ea add.w r6, r7, r1, lsl #2
100699ee ldrh.w r0, [r7, r1, lsl #2]
100699f2 mov r1, r6
100699f4 uxth r0, r0
100699f6 bl #0x101bbf9e
100699fa ldrd r0, r1, [r6, #8]
100699fe bl #0x101aeea6
10069a02 adds r4, r4, #1
10069a04 uxtb r4, r4
10069a06 cmp r4, #8
10069a08 blo #0x100699e6
10069a0a adds r5, r5, #1
10069a0c uxtb r5, r5
10069a0e cmp r5, #2
10069a10 blo #0x100699dc
10069a12 pop.w {r4, r5, r6, r7, r8, pc}
10069a16 bx lr
10069a18 bx lr
10069a1a cbz r0, #0x10069a28
10069a1c ldr r2, [pc, #0x214] ; 0x2c030000
10069a1e ldr r0, [r2]
10069a20 bfi r0, r1, #0x1c, #1
10069a24 str r0, [r2]
10069a26 bx lr
10069a28 ldr r2, [pc, #0x20c] ; 0x2c020000
10069a2a b #0x10069a1e
10069a2c push.w {r4, r5, r6, r7, r8, lr}
10069a30 movs r4, #0
10069a32 movs r0, #0xe8
10069a34 bl #0x101bbfb4
10069a38 ldr r5, [pc, #0x1f4] ; 0xc18056d0
10069a3a subs r5, r5, #4
10069a3c str r0, [r5]
10069a3e bl #0x101d91d6
10069a42 ldr r6, [pc, #0x1f8] ; 0x10017
10069a44 ldr r0, [r5]
10069a46 mov r1, r6
10069a48 bl #0x101d9616
10069a4c ldr r0, [r5]
10069a4e mov r1, r6
10069a50 bl #0x101d961c
10069a54 ldr r0, [r5]
10069a56 bl #0x101d91d8
10069a5a movs r1, #1
10069a5c movs r0, #0
10069a5e bl #0x10069a1a
10069a62 movs r1, #1
10069a64 mov r0, r1
10069a66 bl #0x10069a1a
10069a6a ldr r1, [pc, #0x1cc] ; 0x2c020000
10069a6c ldr r0, [r1]
10069a6e orr r0, r0, #0x80000000
10069a72 str r0, [r1]
10069a74 ldr r1, [pc, #0x1bc] ; 0x2c030000
10069a76 ldr r0, [r1]
10069a78 orr r0, r0, #0x80000000
10069a7c str r0, [r1]
10069a7e ldr.w r8, [pc, #0x1b0] ; 0xc18056d0
10069a82 subs r7, r4, #1
10069a84 add.w r1, r4, r4, lsl #3
10069a88 movs r5, #0
10069a8a add.w r6, r8, r1, lsl #5
10069a8e mov r1, r7
10069a90 add.w r0, r5, r5, lsl #3
10069a94 add.w r0, r6, r0, lsl #2
10069a98 ldr r0, [r0, #8]
10069a9a bl #0x101ab994
10069a9e adds r5, r5, #1
10069aa0 uxtb r5, r5
10069aa2 cmp r5, #8
10069aa4 blo #0x10069a8e
10069aa6 adds r4, r4, #1
10069aa8 uxtb r4, r4
10069aaa cmp r4, #2
10069aac blo #0x10069a84
10069aae b #0x10069a12
10069ab0 bx lr
10069ab2 push {r4, r5, r6, r7, lr}
10069ab4 str r2, [r0, #0x10]
10069ab6 ldr r2, [r0, #4]
10069ab8 ldr r3, [r2]
10069aba ldr r2, [r3]
10069abc ldrb r7, [r1]
10069abe bic r2, r2, #0x80000000
10069ac2 ldrb r6, [r1, #1]
10069ac4 ldrb r5, [r1, #2]
10069ac6 bfi r2, r7, #0x18, #5
10069aca ldrh r4, [r1, #4]
10069acc bfi r2, r6, #0x14, #4
10069ad0 bfi r2, r5, #0x10, #4
10069ad4 bfi r2, r4, #0, #0x10
10069ad8 str r2, [r3]
10069ada ldr r2, [r0, #4]
10069adc ldr r3, [r2, #4]
10069ade ldr r2, [r3]
10069ae0 ldrb r4, [r1, #6]
10069ae2 ldrb r7, [r1, #7]
10069ae4 ldrb.w ip, [r1, #8]
10069ae8 bfi r2, r4, #0x1c, #2
10069aec ldrb.w lr, [r1, #9]
10069af0 ldrb r6, [r1, #0xa]
10069af2 bfi r2, r7, #0x1a, #2
10069af6 ldrb r5, [r1, #0xb]
10069af8 ldrb r4, [r1, #0xc]
10069afa bfi r2, ip, #0x19, #1
10069afe bfi r2, lr, #0x18, #1
10069b02 bfi r2, r6, #0x17, #1
10069b06 bfi r2, r5, #0x16, #1
10069b0a bfi r2, r4, #0x15, #1
10069b0e str r2, [r3]
10069b10 ldr r2, [r0, #4]
10069b12 ldr r3, [r1, #0x10]
10069b14 ldr r2, [r2, #8]
10069b16 str r3, [r2]
10069b18 ldr r0, [r0, #4]
10069b1a ldr r1, [r1, #0x14]
10069b1c ldr r0, [r0, #0xc]
10069b1e str r1, [r0]
10069b20 pop {r4, r5, r6, r7, pc}
10069b22 push {r4, r5, r6, lr}
10069b24 ldr r2, [r0, #4]
10069b26 ldr r2, [r2]
10069b28 ldr r2, [r2]
10069b2a ubfx r3, r2, #0x18, #5
10069b2e strb r3, [r1]
10069b30 ubfx r4, r2, #0x14, #4
10069b34 strb r4, [r1, #1]
10069b36 ubfx r5, r2, #0x10, #4
10069b3a strb r5, [r1, #2]
10069b3c strh r2, [r1, #4]
10069b3e ldr r2, [r0, #4]
10069b40 ldr r2, [r2, #4]
10069b42 ldr r2, [r2]
10069b44 ubfx r6, r2, #0x1c, #2
10069b48 strb r6, [r1, #6]
10069b4a ubfx r3, r2, #0x1a, #2
10069b4e strb r3, [r1, #7]
10069b50 ubfx r4, r2, #0x19, #1
10069b54 strb r4, [r1, #8]
10069b56 ubfx r5, r2, #0x18, #1
10069b5a strb r5, [r1, #9]
10069b5c ubfx r6, r2, #0x17, #1
10069b60 strb r6, [r1, #0xa]
10069b62 ubfx r3, r2, #0x16, #1
10069b66 strb r3, [r1, #0xb]
10069b68 ubfx r2, r2, #0x15, #1
10069b6c strb r2, [r1, #0xc]
10069b6e ldr r2, [r0, #4]
10069b70 ldr r2, [r2, #8]
10069b72 ldr r2, [r2]
10069b74 str r2, [r1, #0x10]
10069b76 ldr r0, [r0, #4]
10069b78 ldr r0, [r0, #0xc]
10069b7a ldr r0, [r0]
10069b7c str r0, [r1, #0x14]
10069b7e pop {r4, r5, r6, pc}
10069b80 push {r4, lr}
10069b82 ldr r2, [r0, #4]
10069b84 ldr r3, [r2]
10069b86 ldr r3, [r3]
10069b88 ldr r2, [r2, #4]
10069b8a ldr r4, [r2]
10069b8c bic r4, r4, #0x70000
10069b90 orr r4, r4, #0x180000
10069b94 str r4, [r2]
10069b96 cmp r1, #1
10069b98 beq #0x10069baa
10069b9a bic r1, r3, #0x20000000
10069b9e ldr r0, [r0, #4]
10069ba0 orr r1, r1, #0x80000000
10069ba4 ldr r0, [r0]
10069ba6 str r1, [r0]
10069ba8 pop {r4, pc}
10069baa ldr r2, [r0, #4]
10069bac bic r1, r3, #0x1f000000
10069bb0 ldr r2, [r2]
10069bb2 str r1, [r2]
10069bb4 orr r1, r1, #0x20000000
10069bb8 b #0x10069b9e
10069bba ldrb r2, [r0, #0x18]
10069bbc strb r2, [r1]
10069bbe ldrb r2, [r0, #0x19]
10069bc0 strb r2, [r1, #1]
10069bc2 ldrh r0, [r0, #0x1a]
10069bc4 strh r0, [r1, #2]
10069bc6 bx lr
10069bc8 ldr r0, [r0, #4]
10069bca ldr r0, [r0]
10069bcc ldr r1, [r0]
10069bce bic r1, r1, #0x80000000
10069bd2 str r1, [r0]
10069bd4 bx lr
10069bd6 movs r1, #0
10069bd8 mov r0, r1
10069bda b #0x1006998e
10069bdc movs r1, #2
10069bde movs r0, #0
10069be0 b #0x1006998e
10069be2 movs r1, #3
10069be4 movs r0, #0
10069be6 b #0x1006998e
10069be8 movs r1, #4
10069bea movs r0, #0
10069bec b #0x1006998e
10069bee movs r1, #5
10069bf0 movs r0, #0
10069bf2 b #0x1006998e
10069bf4 movs r1, #6
10069bf6 movs r0, #0
10069bf8 b #0x1006998e
10069bfa movs r1, #7
10069bfc movs r0, #0
10069bfe b #0x1006998e
10069c00 movs r1, #0
10069c02 movs r0, #1
10069c04 b #0x1006998e
10069c06 movs r1, #1
10069c08 mov r0, r1
10069c0a b #0x1006998e
10069c0c movs r1, #2
10069c0e movs r0, #1
10069c10 b #0x1006998e
10069c12 movs r1, #3
10069c14 movs r0, #1
10069c16 b #0x1006998e
10069c18 movs r1, #4
10069c1a movs r0, #1
10069c1c b #0x1006998e
10069c1e movs r1, #5
10069c20 movs r0, #1
10069c22 b #0x1006998e
10069c24 movs r1, #6
10069c26 movs r0, #1
10069c28 b #0x1006998e
10069c2a movs r1, #7
10069c2c movs r0, #1
10069c2e b #0x1006998e
10069c30 ldrsb r0, [r2, r3]
10069c32 stm r1!, {r7}
10069c34 movs r0, r0
10069c36 cmp r4, #3
10069c38 movs r0, r0
10069c3a cmp r4, #2
10069c3c movs r7, r2
10069c3e movs r1, r0
10069c40 ldr r1, [pc, #0x194] ; 0xc180659c
10069c42 add.w r0, r0, r0, lsl #3
10069c46 add.w r0, r1, r0, lsl #2
10069c4a add.w r1, r0, #0x18
10069c4e ldr r2, [r0, #4]
10069c50 ldr r2, [r2, #0x20]
10069c52 ldr r2, [r2]
10069c54 and r2, r2, #0xf
10069c58 strb r2, [r0, #0x18]
10069c5a ldr r2, [r0, #4]
10069c5c ldr r2, [r2]
10069c5e ldr r2, [r2]
10069c60 str r2, [r0, #0x1c]
10069c62 ldr r2, [r0, #4]
10069c64 ldr r2, [r2, #0x20]
10069c66 ldr r3, [r2]
10069c68 bic r3, r3, #0xf
10069c6c str r3, [r2]
10069c6e ldr r2, [r0, #4]
10069c70 ldr r2, [r2, #0x18]
10069c72 ldr r3, [r2]
10069c74 bic r3, r3, #3
10069c78 str r3, [r2]
10069c7a ldr r2, [r0, #0x10]
10069c7c cmp r2, #0
10069c7e beq #0x10069c84
10069c80 ldr r0, [r0, #0x20]
10069c82 bx r2
10069c84 bx lr
10069c86 movs r0, #0
10069c88 b #0x10069c40
10069c8a push {r4, r5, r6, lr}
10069c8c ldr r6, [pc, #0x148] ; 0xc180659c
10069c8e movs r4, #0
10069c90 add.w r1, r4, r4, lsl #3
10069c94 add.w r5, r6, r1, lsl #2
10069c98 ldrh.w r0, [r6, r1, lsl #2]
10069c9c mov r1, r5
10069c9e uxth r0, r0
10069ca0 bl #0x101bbf9e
10069ca4 ldrd r0, r1, [r5, #8]
10069ca8 bl #0x101aeea6
10069cac adds r4, r4, #1
10069cae uxtb r4, r4
10069cb0 cmp r4, #4
10069cb2 blo #0x10069c90
10069cb4 pop {r4, r5, r6, pc}
10069cb6 bx lr
10069cb8 bx lr
10069cba ldr r1, [pc, #0x120] ; 0x4251000
10069cbc push {r4, r5, r6, lr}
10069cbe movs r4, #0
10069cc0 ldr r0, [r1]
10069cc2 orr r0, r0, #0x10000000
10069cc6 str r0, [r1]
10069cc8 ldr r5, [pc, #0x10c] ; 0xc180659c
10069cca subs r6, r4, #1
10069ccc add.w r0, r4, r4, lsl #3
10069cd0 mov r1, r6
10069cd2 add.w r0, r5, r0, lsl #2
10069cd6 ldr r0, [r0, #8]
10069cd8 bl #0x101ab994
10069cdc adds r4, r4, #1
10069cde uxtb r4, r4
10069ce0 cmp r4, #4
10069ce2 blo #0x10069ccc
10069ce4 pop {r4, r5, r6, pc}
10069ce6 bx lr
10069ce8 push {r4, r5, r6, r7, lr}
10069cea str r2, [r0, #0x10]
10069cec ldr r2, [r0, #4]
10069cee ldr r3, [r2]
10069cf0 ldr r2, [r1]
10069cf2 str r2, [r3]
10069cf4 ldr r2, [r0, #4]
10069cf6 ldr r3, [r1, #4]
10069cf8 ldr r2, [r2, #4]
10069cfa str r3, [r2]
10069cfc ldr r2, [r0, #4]
10069cfe ldr r3, [r1, #8]
10069d00 ldr r2, [r2, #8]
10069d02 str r3, [r2]
10069d04 ldr r2, [r0, #4]
10069d06 ldr r3, [r2, #0xc]
10069d08 ldr r2, [r3]
10069d0a ldrb r7, [r1, #0xc]
10069d0c ldrb r6, [r1, #0xd]
10069d0e ldrb r5, [r1, #0xe]
10069d10 bfi r2, r7, #0x10, #2
10069d14 ldrb r4, [r1, #0xf]
10069d16 bfi r2, r6, #8, #4
10069d1a bfi r2, r5, #2, #1
10069d1e bfi r2, r4, #0, #1
10069d22 str r2, [r3]
10069d24 ldr r2, [r0, #4]
10069d26 ldr r3, [r2, #0x10]
10069d28 ldr r2, [r3]
10069d2a ldrb r7, [r1, #0x10]
10069d2c ldrb r6, [r1, #0x11]
10069d2e ldrb r5, [r1, #0x12]
10069d30 bfi r2, r7, #0x10, #2
10069d34 ldrb r4, [r1, #0x13]
10069d36 bfi r2, r6, #8, #4
10069d3a bfi r2, r5, #2, #1
10069d3e bfi r2, r4, #0, #1
10069d42 str r2, [r3]
10069d44 ldr r2, [r0, #4]
10069d46 ldr r3, [r2, #0x14]
10069d48 ldr r2, [r3]
10069d4a ldr r5, [r1, #0x14]
10069d4c ldrb r4, [r1, #0x18]
10069d4e bfi r2, r5, #4, #0x1c
10069d52 bfi r2, r4, #0, #1
10069d56 str r2, [r3]
10069d58 ldr r0, [r0, #4]
10069d5a ldr r2, [r0, #0x18]
10069d5c ldr r0, [r2]
10069d5e ldrb r6, [r1, #0x19]
10069d60 ldrb r5, [r1, #0x1a]
10069d62 ldrb r4, [r1, #0x1b]
10069d64 bfi r0, r6, #0x14, #4
10069d68 ldrb r3, [r1, #0x1c]
10069d6a ldrb r1, [r1, #0x1d]
10069d6c bfi r0, r5, #0xf, #1
10069d70 bfi r0, r4, #0xc, #1
10069d74 bfi r0, r3, #8, #1
10069d78 bfi r0, r1, #4, #1
10069d7c str r0, [r2]
10069d7e pop {r4, r5, r6, r7, pc}
10069d80 ldr r2, [pc, #0x58] ; 0x4251000
10069d82 ldr r1, [r2]
10069d84 bfi r1, r0, #0x18, #1
10069d88 str r1, [r2]
10069d8a bx lr
10069d8c ldr r2, [pc, #0x4c] ; 0x4251000
10069d8e ldr r1, [r2]
10069d90 bfi r1, r0, #0x14, #1
10069d94 str r1, [r2]
10069d96 bx lr
10069d98 ldr r0, [r0, #4]
10069d9a ldr r0, [r0, #0x18]
10069d9c ldr r2, [r0]
10069d9e cmp r1, #1
10069da0 orr r1, r2, #3
10069da4 beq #0x10069db2
10069da6 bic r1, r1, #0x1000000
10069daa orr r1, r1, #0x10000000
10069dae str r1, [r0]
10069db0 bx lr
10069db2 bic r1, r1, #0xf00000
10069db6 orr r1, r1, #0x1000000
10069dba add.w r1, r1, #0x100000
10069dbe b #0x10069daa
10069dc0 ldrb r2, [r0, #0x18]
10069dc2 strb r2, [r1]
10069dc4 ldr r0, [r0, #0x1c]
10069dc6 str r0, [r1, #4]
10069dc8 bx lr
10069dca movs r0, #1
10069dcc b #0x10069c40
10069dce movs r0, #2
10069dd0 b #0x10069c40
10069dd2 movs r0, #3
10069dd4 b #0x10069c40
10069dd6 movs r0, r0
10069dd8 str r4, [r3, #0x58]
10069dda stm r1!, {r7}
10069ddc asrs r0, r0, #0x20
10069dde lsls r5, r4, #0x10
10069de0 movs r2, #0
10069de2 mov r1, r2
10069de4 str.w r2, [r0, r1, lsl #2]
10069de8 adds r1, r1, #1
10069dea cmp r1, #8
10069dec blt #0x10069de4
10069dee bx lr
10069df0 push.w {r4, r5, r6, r7, r8, lr}
10069df4 movs r4, #0
10069df6 mov r6, r2
10069df8 mov r7, r1
10069dfa mov r5, r0
10069dfc ldr.w r2, [r5, r4, lsl #2]
10069e00 cbz r2, #0x10069e08
10069e02 mov r1, r6
10069e04 mov r0, r7
10069e06 blx r2
10069e08 adds r4, r4, #1
10069e0a cmp r4, #8
10069e0c blt #0x10069dfc
10069e0e pop.w {r4, r5, r6, r7, r8, pc}
10069e12 movs r2, #0
10069e14 ldr.w r3, [r0, r2, lsl #2]
10069e18 cbz r3, #0x10069e24
10069e1a adds r2, r2, #1
10069e1c cmp r2, #8
10069e1e blt #0x10069e14
10069e20 movs r0, #0
10069e22 bx lr
10069e24 str.w r1, [r0, r2, lsl #2]
10069e28 mov r0, r1
10069e2a bx lr
10069e2c movs r2, #0
10069e2e mov r3, r0
10069e30 mov r0, r2
10069e32 push {r4, lr}
10069e34 ldr.w r4, [r3, r2, lsl #2]
10069e38 cmp r4, r1
10069e3a bne #0x10069e46
10069e3c movs r1, #0
10069e3e movs r0, #1
10069e40 str.w r1, [r3, r2, lsl #2]
10069e44 pop {r4, pc}
10069e46 adds r2, r2, #1
10069e48 cmp r2, #8
10069e4a blt #0x10069e34
10069e4c pop {r4, pc}
10069e4e movs r0, r0
10069e50 ldr r0, [pc, #0x7c] ; 0xc180e9cc
10069e52 ldr r0, [r0]
10069e54 ldr r1, [r0]
10069e56 bx r1
10069e58 ldr r0, [pc, #0x74] ; 0xc180e9cc
10069e5a ldr r0, [r0]
10069e5c ldr r1, [r0, #4]
10069e5e bx r1
10069e60 ldr r0, [pc, #0x6c] ; 0xc180e9cc
10069e62 ldr r0, [r0]
10069e64 ldr r1, [r0, #8]
10069e66 bx r1
10069e68 ldr r0, [pc, #0x64] ; 0xc180e9cc
10069e6a ldr r0, [r0]
10069e6c ldr r1, [r0, #0xc]
10069e6e bx r1
10069e70 ldr r1, [pc, #0x5c] ; 0xc180e9cc
10069e72 str r0, [r1]
10069e74 bx lr
10069e76 push {r4, r5}
10069e78 mov r4, r0
10069e7a ldr r0, [pc, #0x54] ; 0xc180e9cc
10069e7c mov r2, r1
10069e7e mov r1, r4
10069e80 ldr r0, [r0]
10069e82 ldr r3, [r0, #0x10]
10069e84 pop {r4, r5}
10069e86 bx r3
10069e88 mov r1, r0
10069e8a ldr r0, [pc, #0x44] ; 0xc180e9cc
10069e8c ldr r0, [r0]
10069e8e ldr r2, [r0, #0x14]
10069e90 bx r2
10069e92 ldr r0, [pc, #0x3c] ; 0xc180e9cc
10069e94 ldr r0, [r0]
10069e96 ldr r1, [r0, #0x18]
10069e98 bx r1
10069e9a push {r4, r5}
10069e9c mov r4, r0
10069e9e ldr r0, [pc, #0x30] ; 0xc180e9cc
10069ea0 mov r2, r1
10069ea2 mov r1, r4
10069ea4 ldr r0, [r0]
10069ea6 ldr r3, [r0, #0x1c]
10069ea8 pop {r4, r5}
10069eaa bx r3
10069eac mov r1, r0
10069eae ldr r0, [pc, #0x20] ; 0xc180e9cc
10069eb0 ldr r0, [r0]
10069eb2 ldr r2, [r0, #0x20]
10069eb4 bx r2
10069eb6 push {r2, r3, r4, r5, r6, lr}
10069eb8 mov r5, r0
10069eba ldr r0, [sp, #0x18]
10069ebc strd r3, r0, [sp]
10069ec0 ldr r0, [pc, #0xc] ; 0xc180e9cc
10069ec2 mov r3, r2
10069ec4 mov r2, r1
10069ec6 mov r1, r5
10069ec8 ldr r0, [r0]
10069eca ldr r4, [r0, #0x24]
10069ecc blx r4
10069ece pop {r2, r3, r4, r5, r6, pc}
10069ed0 strd ip, r1, [ip, #0x200]
10069ed4 ldr r0, [pc, #0x64] ; 0xc1816560
10069ed6 ldr r0, [r0]
10069ed8 ldr r1, [r0, #0x34]
10069eda bx r1
10069edc ldr r0, [pc, #0x5c] ; 0xc1816560
10069ede ldr r0, [r0]
10069ee0 ldr r1, [r0, #0x38]
10069ee2 bx r1
10069ee4 ldr r0, [pc, #0x54] ; 0xc1816560
10069ee6 ldr r0, [r0]
10069ee8 ldr r1, [r0, #0x3c]
10069eea bx r1
10069eec ldr r0, [pc, #0x4c] ; 0xc1816560
10069eee ldr r0, [r0]
10069ef0 ldr r1, [r0, #0x40]
10069ef2 bx r1
10069ef4 ldr r1, [pc, #0x44] ; 0xc1816560
10069ef6 str r0, [r1]
10069ef8 bx lr
10069efa ldr r0, [pc, #0x40] ; 0xc1816560
10069efc ldr r0, [r0]
10069efe ldr r1, [r0, #0x44]
10069f00 bx r1
10069f02 mov r1, r0
10069f04 ldr r0, [pc, #0x34] ; 0xc1816560
10069f06 ldr r0, [r0]
10069f08 ldr r2, [r0, #0x48]
10069f0a bx r2
10069f0c mov r1, r0
10069f0e ldr r0, [pc, #0x2c] ; 0xc1816560
10069f10 ldr r0, [r0]
10069f12 ldr r2, [r0, #0x4c]
10069f14 bx r2
10069f16 mov r1, r0
10069f18 ldr r0, [pc, #0x20] ; 0xc1816560
10069f1a ldr r0, [r0]
10069f1c ldr r2, [r0, #0x50]
10069f1e bx r2
10069f20 push {r4, r5}
10069f22 mov r4, r0
10069f24 ldr r0, [pc, #0x14] ; 0xc1816560
10069f26 mov r2, r1
10069f28 mov r1, r4
10069f2a ldr r0, [r0]
10069f2c ldr r3, [r0, #0x54]
10069f2e pop {r4, r5}
10069f30 bx r3
10069f32 mov r1, r0
10069f34 ldr r0, [pc, #4] ; 0xc1816560
10069f36 ldr r0, [r0]
10069f38 ldr r2, [r0, #0x58]
10069f3a bx r2
10069f3c str r0, [r4, #0x54]
10069f3e stm r1!, {r0, r7}
10069f40 mov r1, r0
10069f42 ldr r0, [pc, #0x100] ; 0xc181725c
10069f44 ldr r0, [r0]
10069f46 ldr r2, [r0, #0x30]
10069f48 bx r2
10069f4a mov r1, r0
10069f4c ldr r0, [pc, #0xf4] ; 0xc181725c
10069f4e ldr r0, [r0]
10069f50 ldr r2, [r0, #0x34]
10069f52 bx r2
10069f54 mov r1, r0
10069f56 ldr r0, [pc, #0xec] ; 0xc181725c
10069f58 ldr r0, [r0]
10069f5a ldr r2, [r0, #0x38]
10069f5c bx r2
10069f5e mov r1, r0
10069f60 ldr r0, [pc, #0xe0] ; 0xc181725c
10069f62 ldr r0, [r0]
10069f64 ldr r2, [r0, #0x3c]
10069f66 bx r2
10069f68 ldr r1, [pc, #0xd8] ; 0xc181725c
10069f6a str r0, [r1]
10069f6c bx lr
10069f6e push {r4, r5}
10069f70 mov r4, r0
10069f72 ldr r0, [pc, #0xd0] ; 0xc181725c
10069f74 mov r2, r1
10069f76 mov r1, r4
10069f78 ldr r0, [r0]
10069f7a ldr r3, [r0, #0x40]
10069f7c pop {r4, r5}
10069f7e bx r3
10069f80 mov r1, r0
10069f82 ldr r0, [pc, #0xc0] ; 0xc181725c
10069f84 ldr r0, [r0]
10069f86 ldr r2, [r0, #0x44]
10069f88 bx r2
10069f8a mov r1, r0
10069f8c ldr r0, [pc, #0xb4] ; 0xc181725c
10069f8e ldr r0, [r0]
10069f90 ldr r2, [r0, #0x48]
10069f92 bx r2
10069f94 mov r1, r0
10069f96 ldr r0, [pc, #0xac] ; 0xc181725c
10069f98 ldr r0, [r0]
10069f9a ldr r2, [r0, #0x4c]
10069f9c bx r2
10069f9e push {r4, r5}
10069fa0 mov r5, r0
10069fa2 ldr r0, [pc, #0xa0] ; 0xc181725c
10069fa4 mov r3, r2
10069fa6 mov r2, r1
10069fa8 mov r1, r5
10069faa ldr r0, [r0]
10069fac ldr r4, [r0, #0x50]
10069fae mov ip, r4
10069fb0 pop {r4, r5}
10069fb2 bx ip
10069fb4 mov r1, r0
10069fb6 ldr r0, [pc, #0x8c] ; 0xc181725c
10069fb8 ldr r0, [r0]
10069fba ldr r2, [r0, #0x54]
10069fbc bx r2
10069fbe mov r1, r0
10069fc0 ldr r0, [pc, #0x80] ; 0xc181725c
10069fc2 ldr r0, [r0]
10069fc4 ldr r2, [r0, #0x58]
10069fc6 bx r2
10069fc8 push {r4, r5}
10069fca mov r5, r0
10069fcc ldr r0, [pc, #0x74] ; 0xc181725c
10069fce mov r3, r2
10069fd0 mov r2, r1
10069fd2 mov r1, r5
10069fd4 ldr r0, [r0]
10069fd6 ldr r4, [r0, #0x5c]
10069fd8 mov ip, r4
10069fda pop {r4, r5}
10069fdc bx ip
10069fde mov r1, r0
10069fe0 ldr r0, [pc, #0x60] ; 0xc181725c
10069fe2 ldr r0, [r0]
10069fe4 ldr r2, [r0, #0x60]
10069fe6 bx r2
10069fe8 mov r1, r0
10069fea ldr r0, [pc, #0x58] ; 0xc181725c
10069fec ldr r0, [r0]
10069fee ldr r2, [r0, #0x64]
10069ff0 bx r2
10069ff2 mov r1, r0
10069ff4 ldr r0, [pc, #0x4c] ; 0xc181725c
10069ff6 ldr r0, [r0]
10069ff8 ldr r2, [r0, #0x68]
10069ffa bx r2
10069ffc push {r4, r5}
10069ffe mov r4, r0
1006a000 ldr r0, [pc, #0x40] ; 0xc181725c
1006a002 mov r2, r1
1006a004 mov r1, r4
1006a006 ldr r0, [r0]
1006a008 ldr r3, [r0, #0x6c]
1006a00a pop {r4, r5}
1006a00c bx r3
1006a00e mov r1, r0
1006a010 ldr r0, [pc, #0x30] ; 0xc181725c
1006a012 ldr r0, [r0]
1006a014 ldr r2, [r0, #0x70]
1006a016 bx r2
1006a018 mov r1, r0
1006a01a ldr r0, [pc, #0x28] ; 0xc181725c
1006a01c ldr r0, [r0]
1006a01e ldr r2, [r0, #0x74]
1006a020 bx r2
1006a022 mov r1, r0
1006a024 ldr r0, [pc, #0x1c] ; 0xc181725c
1006a026 ldr r0, [r0]
1006a028 ldr r2, [r0, #0x78]
1006a02a bx r2
1006a02c mov r1, r0
1006a02e ldr r0, [pc, #0x14] ; 0xc181725c
1006a030 ldr r0, [r0]
1006a032 ldr r2, [r0, #0x7c]
1006a034 bx r2
1006a036 mov r1, r0
1006a038 ldr r0, [pc, #8] ; 0xc181725c
1006a03a ldr r0, [r0]
1006a03c ldr.w r2, [r0, #0x80]
1006a040 bx r2
1006a042 movs r0, r0
1006a044 strb r4, [r3, #9]
1006a046 stm r1!, {r0, r7}
1006a048 b.w #0x10099ec4
1006a04c push {r4, r5, r6, lr}
1006a04e movs r3, #0
