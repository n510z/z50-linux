1018e300 ldr r0, [pc, #0x1d4] ; 0x24072490
1018e302 ldrd r3, r2, [r1, #0x68]
1018e306 subs r0, #0x38
1018e308 orrs.w r4, r3, r2
1018e30c beq #0x1018e312
1018e30e ldr r4, [r1, #0x10]
1018e310 cbz r4, #0x1018e316
1018e312 movs r2, #0
1018e314 b #0x1018e32c
1018e316 movw r4, #0x200
1018e31a subs r4, r3, r4
1018e31c sbcs r4, r2, #0
1018e320 bhs #0x1018e326
1018e322 movs r2, #1
1018e324 b #0x1018e32c
1018e326 lsls r4, r2, #0x17
1018e328 orr.w r2, r4, r3, lsr #9
1018e32c str r2, [r0]
1018e32e ldrb.w r2, [r1, #0x8c]
1018e332 mov r0, sl
1018e334 ldr.w r3, [r1, #0x88]
1018e338 bfi r0, r2, #0, #3
1018e33c cbz r3, #0x1018e342
1018e33e orr r0, r0, #8
1018e342 ldrb.w r3, [r1, #0x85]
1018e346 ldrb r2, [r1, #0x84]!
1018e34a bfi r0, r3, #4, #2
1018e34e bfi r0, r2, #8, #8
1018e352 ldr r2, [pc, #0x184] ; 0x24072490
1018e354 adds r2, #0x50
1018e356 str r0, [r2]
1018e358 ldr r2, [pc, #0x17c] ; 0x24072490
1018e35a subs r2, #0x6c
1018e35c movs r0, #0
1018e35e str r0, [r2]
1018e360 adds r2, r2, #4
1018e362 str r0, [r2]
1018e364 ldr r2, [pc, #0x174] ; 0x24072000
1018e366 ldr r0, [r1, #0x1c]
1018e368 adds r2, #0x28
1018e36a str r0, [r2]
1018e36c ldr r2, [pc, #0x168] ; 0x24072490
1018e36e ldr r0, [r1, #0x20]
1018e370 subs r2, #0xc
1018e372 str r0, [r2]
1018e374 pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
1018e378 push {r4, lr}
1018e37a ldr r2, [r0, #4]
1018e37c movs r1, #0
1018e37e str.w r1, [r2, #0x90]
1018e382 ldr r0, [r0, #4]
1018e384 str.w r1, [r0, #0x98]
1018e388 ldr r0, [pc, #0x158] ; 0xc1801cd0
1018e38a str r1, [r0]
1018e38c ldr r1, [pc, #0x14c] ; 0x24072000
1018e38e adds r1, r1, #4
1018e390 ldr r0, [r1]
1018e392 orr r0, r0, #1
1018e396 str r0, [r1]
1018e398 bl #0x1018e538
1018e39c pop.w {r4, lr}
1018e3a0 b.w #0x1018e61c
1018e3a4 push {r4, r5, r6, lr}
1018e3a6 str r1, [r0, #8]
1018e3a8 movs r3, #0x39
1018e3aa ldrb r0, [r1, #0x18]
1018e3ac movs r2, #0
1018e3ae bfi r3, r0, #8, #3
1018e3b2 ldr r0, [pc, #0x128] ; 0x24072000
1018e3b4 str r3, [r0]
1018e3b6 mov r0, r2
1018e3b8 ldrb r3, [r1]
1018e3ba bfi r0, r3, #1, #1
1018e3be ldr r3, [pc, #0x11c] ; 0x24072000
1018e3c0 adds r3, #0x24
1018e3c2 str r0, [r3]
1018e3c4 mov r0, r2
1018e3c6 ldrb r6, [r1, #0x10]
1018e3c8 ldrb.w r3, [r1, #0x20]
1018e3cc ldrb r4, [r1, #0x1c]
1018e3ce bfi r0, r6, #0, #1
1018e3d2 ldrb r5, [r1, #8]
1018e3d4 ldrb r6, [r1, #4]
1018e3d6 bfi r0, r3, #0xa, #1
1018e3da ldr r3, [pc, #0xfc] ; 0x24072490
1018e3dc bfi r0, r4, #0xb, #1
1018e3e0 add.w r0, r0, #0x10000
1018e3e4 subs r3, #0x88
1018e3e6 bfi r0, r5, #0x14, #1
1018e3ea bfi r0, r6, #0x1c, #1
1018e3ee str r0, [r3]
1018e3f0 ldrb.w r3, [r1, #0x3c]
1018e3f4 mov r0, r2
1018e3f6 bfi r0, r3, #2, #2
1018e3fa ldr r3, [pc, #0xdc] ; 0x24072490
1018e3fc subs r3, #0x8c
1018e3fe str r0, [r3]
1018e400 mov r0, r2
1018e402 ldrb.w r3, [r1, #0x3b]
1018e406 bfi r0, r3, #2, #2
1018e40a ldr r3, [pc, #0xcc] ; 0x24072490
1018e40c subs r3, #0x90
1018e40e str r0, [r3]
1018e410 ldr r3, [pc, #0xc4] ; 0x24072490
1018e412 ldrh r0, [r1, #0x24]
1018e414 subs r3, #0x40
1018e416 str r0, [r3]
1018e418 adds r3, r3, #4
1018e41a ldr r0, [r1, #0x28]
1018e41c str r0, [r3]
1018e41e mov r0, r2
1018e420 ldrb.w r5, [r1, #0x38]
1018e424 ldrb.w r4, [r1, #0x39]
1018e428 ldrb.w r3, [r1, #0x3a]
1018e42c bfi r0, r5, #0, #8
1018e430 bfi r0, r4, #8, #8
1018e434 bfi r0, r3, #0x10, #8
1018e438 ldr r3, [pc, #0x9c] ; 0x24072490
1018e43a adds r3, #0x20
1018e43c str r0, [r3]
1018e43e ldr r0, [r1, #4]
1018e440 cbz r0, #0x1018e4a0
1018e442 ldrh.w r4, [r1, #0x64]
1018e446 mov r0, r2
1018e448 ldrh.w r3, [r1, #0x66]
1018e44c bfi r0, r4, #0, #0xa
1018e450 bfi r0, r3, #0x10, #0xa
1018e454 ldr r3, [pc, #0x80] ; 0x24072490
1018e456 adds r3, #0x30
1018e458 str r0, [r3]
1018e45a adds r3, r3, #4
1018e45c ldrsh.w r0, [r1, #0x68]
1018e460 str r0, [r3]
1018e462 mov r0, r2
1018e464 ldrh.w r4, [r1, #0x6a]
1018e468 ldrh.w r3, [r1, #0x6c]
1018e46c bfi r0, r4, #0, #0xa
1018e470 bfi r0, r3, #0x10, #0xa
1018e474 ldr r3, [pc, #0x60] ; 0x24072490
1018e476 adds r3, #0x38
1018e478 str r0, [r3]
1018e47a adds r3, r3, #4
1018e47c ldrsh.w r0, [r1, #0x6e]
1018e480 str r0, [r3]
1018e482 ldrh.w r3, [r1, #0x70]
1018e486 ldrh.w r0, [r1, #0x72]
1018e48a bfi r2, r3, #0, #0xa
1018e48e bfi r2, r0, #0x10, #0xa
1018e492 ldr r0, [pc, #0x44] ; 0x24072490
1018e494 adds r0, #0x40
1018e496 str r2, [r0]
1018e498 adds r2, r0, #4
1018e49a ldrsh.w r0, [r1, #0x74]
1018e49e str r0, [r2]
1018e4a0 ldr r2, [pc, #0x34] ; 0x24072490
1018e4a2 ldr r0, [r1, #0x58]
1018e4a4 subs r2, #0x60
1018e4a6 str r0, [r2]
1018e4a8 adds r2, r2, #4
1018e4aa ldr r0, [r1, #0x5c]
1018e4ac str r0, [r2]
1018e4ae ldr r2, [pc, #0x28] ; 0x24072490
1018e4b0 ldr r0, [r1, #0x48]
1018e4b2 subs r2, #0x50
1018e4b4 str r0, [r2]
1018e4b6 ldr r3, [pc, #0x20] ; 0x24072490
1018e4b8 ldrd r2, r0, [r1, #0x30]
1018e4bc subs r3, #0x38
1018e4be orrs.w r4, r2, r0
1018e4c2 beq #0x1018e4d4
1018e4c4 movw r4, #0x200
1018e4c8 subs r4, r2, r4
1018e4ca sbcs r4, r0, #0
1018e4ce bhs #0x1018e4e8
1018e4d0 movs r0, #1
1018e4d2 b #0x1018e4ee
1018e4d4 movs r0, #0
1018e4d6 b #0x1018e4ee
1018e4d8 movs r4, #0x90
1018e4da movs r4, #7
1018e4dc movs r0, #0
1018e4de movs r4, #7
1018e4e0 movs r1, #0
1018e4e2 movs r4, #7
1018e4e4 adds r0, r2, #3
1018e4e6 stm r1!, {r7}
1018e4e8 lsls r4, r0, #0x17
1018e4ea orr.w r0, r4, r2, lsr #9
1018e4ee str r0, [r3]
1018e4f0 ldr r2, [pc, #0x19c] ; 0x240724e0
1018e4f2 movs r0, #0
1018e4f4 str r0, [r2]
1018e4f6 ldr r2, [pc, #0x19c] ; 0x24072028
1018e4f8 ldr.w r0, [r1, #0x84]
1018e4fc str r0, [r2]
1018e4fe ldr r2, [pc, #0x190] ; 0x240724e0
1018e500 ldr.w r0, [r1, #0x88]
1018e504 subs r2, #0x5c
1018e506 str r0, [r2]
1018e508 pop {r4, r5, r6, pc}
1018e50a push {r4, lr}
1018e50c mov r4, r0
1018e50e movs r0, #0
1018e510 ldr r1, [r4, #8]
1018e512 str r0, [r1, #0x78]
1018e514 ldr r1, [pc, #0x180] ; 0xc1801cd0
1018e516 str r0, [r1]
1018e518 bl #0x1018e61c
1018e51c ldr r0, [r4, #8]
1018e51e ldr r0, [r0]
1018e520 cbz r0, #0x1018e526
1018e522 bl #0x1018e538
1018e526 ldr r1, [pc, #0x16c] ; 0x24072028
1018e528 subs r1, #0x24
1018e52a ldr r0, [r1]
1018e52c orr r0, r0, #1
1018e530 str r0, [r1]
1018e532 pop {r4, pc}
1018e534 b.w #0x1018dcbc
1018e538 ldr r1, [pc, #0x154] ; 0x240724e0
1018e53a subs r1, #0xe0
1018e53c ldr r0, [r1]
1018e53e bic r0, r0, #0xc000
1018e542 add.w r0, r0, #0x4000
1018e546 str r0, [r1]
1018e548 bx lr
1018e54a push {r4, lr}
1018e54c ldr r2, [r0]
1018e54e movs r1, #0
1018e550 mov r0, r1
1018e552 lsls r3, r2, #0x1d
1018e554 bpl #0x1018e55a
1018e556 movw r0, #0x4000
1018e55a lsls r3, r2, #0x1e
1018e55c bpl #0x1018e562
1018e55e orr r0, r0, #0x8000
1018e562 lsls r3, r2, #0x1f
1018e564 beq #0x1018e56a
1018e566 orr r0, r0, #0x10000
1018e56a ldr r3, [pc, #0x128] ; 0x24072028
1018e56c adds r3, #0x10
1018e56e ldr r3, [r3]
1018e570 cmp r3, #0
1018e572 beq #0x1018e598
1018e574 lsrs r4, r2, #2
1018e576 lsrs r3, r2, #1
1018e578 bfi r1, r4, #2, #1
1018e57c bfi r1, r3, #1, #1
1018e580 bfi r1, r2, #0, #1
1018e584 ldr r2, [pc, #0x10c] ; 0x24072028
1018e586 adds r2, r2, #4
1018e588 mvns r1, r1
1018e58a str r1, [r2]
1018e58c ldr r2, [pc, #0x104] ; 0x24072028
1018e58e subs r2, #0x24
1018e590 ldr r1, [r2]
1018e592 orr r1, r1, #2
1018e596 str r1, [r2]
1018e598 pop {r4, pc}
1018e59a push {r2, r3, r4, lr}
1018e59c movs r2, #0
1018e59e strh.w r2, [sp]
1018e5a2 strh.w r2, [sp, #4]
1018e5a6 ldr r2, [pc, #0xec] ; 0x24072028
1018e5a8 subs r2, #0xc
1018e5aa ldr r2, [r2]
1018e5ac ldr r3, [r0, #8]
1018e5ae strh.w r2, [r3, #0x60]
1018e5b2 ldr r2, [pc, #0xe0] ; 0x24072028
1018e5b4 adds r2, #0x14
1018e5b6 ldr r3, [r2]
1018e5b8 cbnz r3, #0x1018e5be
1018e5ba ldr r2, [pc, #0xd8] ; 0x24072028
1018e5bc subs r2, #0x10
1018e5be ldr r2, [r2]
1018e5c0 ldr r3, [r0, #8]
1018e5c2 strh.w r2, [r3, #0x62]
1018e5c6 ldr r3, [r0, #8]
1018e5c8 ldrb r1, [r1]
1018e5ca and r2, r1, #7
1018e5ce ldrb.w r4, [r3, #0x54]
1018e5d2 movs r1, #0
1018e5d4 cmp r2, r4
1018e5d6 beq #0x1018e5e0
1018e5d8 movw r1, #0x800
1018e5dc strb.w r2, [r3, #0x54]
1018e5e0 orr r4, r1, #0x2000
1018e5e4 lsls r1, r4, #0x14
1018e5e6 bmi #0x1018e618
1018e5e8 ldr r1, [r0, #8]
1018e5ea movs r2, #0
1018e5ec ldr r3, [r1, #0x14]
1018e5ee cbz r3, #0x1018e5fa
1018e5f0 ldrb.w r3, [r1, #0x54]
1018e5f4 cmp r3, #2
1018e5f6 bne #0x1018e5fa
1018e5f8 lsls r2, r3, #0xb
1018e5fa orrs r4, r2
1018e5fc lsls r2, r4, #0x13
1018e5fe bmi #0x1018e618
1018e600 ldrh.w r2, [r1, #0x60]
1018e604 strh.w r2, [sp]
1018e608 add r2, sp, #4
1018e60a ldrh.w r1, [r1, #0x62]
1018e60e strh.w r1, [sp, #4]
1018e612 mov r1, sp
1018e614 bl #0x1018e62e
1018e618 mov r0, r4
1018e61a pop {r2, r3, r4, pc}
1018e61c ldr r1, [pc, #0x70] ; 0x240724e0
1018e61e subs r1, #0xdc
1018e620 ldr r0, [r1]
1018e622 bic r0, r0, #0xc000
1018e626 add.w r0, r0, #0x4000
1018e62a str r0, [r1]
1018e62c bx lr
1018e62e push {r4, r5, r6, r7, lr}
1018e630 ldr r3, [pc, #0x5c] ; 0x240724e0
1018e632 ldr.w ip, [r0, #8]
1018e636 subs r3, #0xc8
1018e638 adds r6, r3, #4
1018e63a adds r5, r6, #4
1018e63c ldr.w lr, [ip, #0x14]
1018e640 adds r4, r5, #4
1018e642 adds r7, r4, #4
1018e644 cmp.w lr, #0
1018e648 beq #0x1018e66c
1018e64a ldrh.w r2, [ip, #0x3e]
1018e64e str r2, [r3]
1018e650 ldr r2, [r0, #8]
1018e652 ldrh.w r2, [r2, #0x40]
1018e656 str r2, [r6]
1018e658 ldrh r1, [r1]
1018e65a str r1, [r5]
1018e65c ldr r1, [r0, #8]
1018e65e ldrh.w r1, [r1, #0x42]
1018e662 str r1, [r4]
1018e664 ldr r1, [r0, #8]
1018e666 ldrh.w r1, [r1, #0x44]
1018e66a b #0x1018e67a
1018e66c ldrh r1, [r1]
1018e66e str r1, [r3]
1018e670 ldrh r1, [r2]
1018e672 str r1, [r6]
1018e674 movs r1, #0
1018e676 str r1, [r5]
1018e678 str r1, [r4]
1018e67a str r1, [r7]
1018e67c ldr r2, [pc, #0x10] ; 0x240724e0
1018e67e ldr r1, [r0, #8]
1018e680 subs r2, #0xd0
1018e682 ldr r1, [r1, #0x4c]
1018e684 str r1, [r2]
1018e686 adds r1, r2, #4
1018e688 ldr r0, [r0, #8]
1018e68a ldr r0, [r0, #0x50]
1018e68c str r0, [r1]
1018e68e pop {r4, r5, r6, r7, pc}
1018e690 movs r4, #0xe0
1018e692 movs r4, #7
1018e694 movs r0, #0x28
1018e696 movs r4, #7
1018e698 adds r0, r2, #3
1018e69a stm r1!, {r7}
1018e69c ldr r2, [pc, #0x1c8] ; 0x2c01200c
1018e69e movs r1, #0
1018e6a0 push {r4, r5}
1018e6a2 ldr r0, [r2]
1018e6a4 lsrs r5, r0, #1
1018e6a6 lsrs r4, r0, #2
1018e6a8 bfi r1, r5, #1, #1
1018e6ac lsrs r3, r0, #3
1018e6ae bfi r1, r4, #2, #1
1018e6b2 bfi r1, r3, #3, #1
1018e6b6 lsls r3, r0, #0x1e
1018e6b8 bpl #0x1018e6c0
1018e6ba bic r0, r0, #2
1018e6be b #0x1018e6c4
1018e6c0 orr r0, r0, #2
1018e6c4 lsls r3, r0, #0x1d
1018e6c6 bpl #0x1018e6ce
1018e6c8 bic r0, r0, #4
1018e6cc b #0x1018e6d2
1018e6ce orr r0, r0, #4
1018e6d2 lsls r3, r0, #0x1c
1018e6d4 bpl #0x1018e6dc
1018e6d6 bic r0, r0, #8
1018e6da b #0x1018e6e0
1018e6dc orr r0, r0, #8
1018e6e0 str r0, [r2]
1018e6e2 ldr r0, [pc, #0x188] ; 0xc1801e90
1018e6e4 ldr r2, [r0, #4]
1018e6e6 cmp r2, #0
1018e6e8 beq #0x1018e6f2
1018e6ea ldr r2, [r0, #4]
1018e6ec pop {r4, r5}
1018e6ee ldr r0, [pc, #0x180] ; 0x410b2401
1018e6f0 bx r2
1018e6f2 pop {r4, r5}
1018e6f4 bx lr
1018e6f6 ldr r1, [pc, #0x174] ; 0xc1801e90
1018e6f8 movw r0, #0x104
1018e6fc push {r4, lr}
1018e6fe bl #0x101bbf9e
1018e702 pop.w {r4, lr}
1018e706 ldr r1, [pc, #0x16c] ; 0x1018e69d
1018e708 movs r0, #0x9e
1018e70a b.w #0x101aeea6
1018e70e bx lr
1018e710 movs r0, #0x9e
1018e712 mov.w r1, #-1
1018e716 b.w #0x101ab994
1018e71a movs r0, #0xe8
1018e71c push {r4, lr}
1018e71e bl #0x101bbfb4
1018e722 mov r4, r0
1018e724 bl #0x101d91d6
1018e728 movs r1, #0x17
1018e72a mov r0, r4
1018e72c bl #0x101d9250
1018e730 mov r0, r4
1018e732 bl #0x101d91d8
1018e736 ldr r4, [pc, #0x130] ; 0x2c01200c
1018e738 subs r4, #0xc
1018e73a ldr r0, [r4]
1018e73c orr r0, r0, #0x200
1018e740 str r0, [r4]
1018e742 movs r0, #5
1018e744 bl #0x10172d3e
1018e748 ldr r0, [r4]
1018e74a orr r0, r0, #0x1000
1018e74e str r0, [r4]
1018e750 pop {r4, pc}
1018e752 movs r0, #0xe8
1018e754 push {r4, lr}
1018e756 bl #0x101bbfb4
1018e75a mov r4, r0
1018e75c bl #0x101d91d6
1018e760 movs r1, #0x17
1018e762 mov r0, r4
1018e764 bl #0x101d9288
1018e768 mov r0, r4
1018e76a bl #0x101d91d8
1018e76e ldr r1, [pc, #0xf8] ; 0x2c01200c
1018e770 subs r1, #0xc
1018e772 ldr r0, [r1]
1018e774 bic r0, r0, #0x200
1018e778 str r0, [r1]
1018e77a pop {r4, pc}
1018e77c ldr r2, [pc, #0xe8] ; 0x2c01200c
1018e77e subs r2, #0xc
1018e780 ldr r0, [r2]
1018e782 bfi r0, r1, #0xe, #1
1018e786 str r0, [r2]
1018e788 bx lr
1018e78a ldr r2, [pc, #0xdc] ; 0x2c01200c
1018e78c subs r2, #0xc
1018e78e ldr r0, [r2]
1018e790 lsrs r3, r1, #0xa
1018e792 bfi r0, r1, #0, #8
1018e796 bfi r0, r3, #0xa, #1
1018e79a str r0, [r2]
1018e79c bx lr
1018e79e ldr r2, [pc, #0xc8] ; 0x2c01200c
1018e7a0 push {r4, lr}
1018e7a2 subs r2, r2, #4
1018e7a4 ldr r0, [r2]
1018e7a6 lsrs r4, r1, #0xa
1018e7a8 lsrs r3, r1, #0xb
1018e7aa lsrs r1, r1, #0xc
1018e7ac bfi r0, r4, #0xa, #1
1018e7b0 bfi r0, r3, #0xb, #1
1018e7b4 bfi r0, r1, #0xc, #1
1018e7b8 str r0, [r2]
1018e7ba pop {r4, pc}
1018e7bc ldr r0, [pc, #0xa8] ; 0x2c01200c
1018e7be subs r0, #0xc
1018e7c0 ldr r1, [r0]
1018e7c2 bic r1, r1, #0x1000
1018e7c6 str r1, [r0]
1018e7c8 ldr r1, [r0]
1018e7ca orr r1, r1, #0x100
1018e7ce str r1, [r0]
1018e7d0 bx lr
1018e7d2 ldr r0, [pc, #0x94] ; 0x2c01200c
1018e7d4 subs r0, r0, #4
1018e7d6 ldr r1, [r0]
1018e7d8 ldr r2, [pc, #0x8c] ; 0x2c01200c
1018e7da subs r2, #0xc
1018e7dc ldr r0, [r2]
1018e7de tst.w r1, #0x300
1018e7e2 bne #0x1018e7e8
1018e7e4 lsls r1, r0, #0x11
1018e7e6 bpl #0x1018e7ee
1018e7e8 bic r0, r0, #0x100
1018e7ec str r0, [r2]
1018e7ee bx lr
1018e7f0 cmp r1, #9
1018e7f2 bhs #0x1018e802
1018e7f4 ldr r0, [pc, #0x80] ; 0x1062ad80
1018e7f6 ldr.w r0, [r0, r1, lsl #2]
1018e7fa ldr r0, [r0]
1018e7fc ubfx r0, r0, #0, #0xa
1018e800 strh r0, [r2]
1018e802 bx lr
1018e804 str r1, [r0, #4]
1018e806 bx lr
1018e808 ldr r2, [pc, #0x5c] ; 0x2c01200c
1018e80a subs r2, r2, #4
1018e80c ldr r0, [r2]
1018e80e bfi r0, r1, #0, #8
1018e812 str r0, [r2]
1018e814 bx lr
1018e816 ldr r2, [pc, #0x50] ; 0x2c01200c
1018e818 subs r2, r2, #4
1018e81a ldr r0, [r2]
1018e81c bfi r0, r1, #8, #2
1018e820 str r0, [r2]
1018e822 bx lr
1018e824 movs r0, #0
1018e826 bfi r0, r1, #0, #0xa
1018e82a ldr r1, [pc, #0x3c] ; 0x2c01200c
1018e82c adds r1, #0x34
1018e82e str r0, [r1]
1018e830 bx lr
1018e832 movs r0, #0
1018e834 bfi r0, r1, #0, #0xa
1018e838 ldr r1, [pc, #0x2c] ; 0x2c01200c
1018e83a adds r1, #0x38
1018e83c str r0, [r1]
1018e83e bx lr
1018e840 ldr r2, [pc, #0x24] ; 0x2c01200c
1018e842 subs r2, #8
1018e844 ldr r0, [r2]
1018e846 bfi r0, r1, #0xc, #3
1018e84a str r0, [r2]
1018e84c bx lr
1018e84e ldr r0, [pc, #0x18] ; 0x2c01200c
1018e850 ldr r0, [r0]
1018e852 and r0, r0, #1
1018e856 strb r0, [r1]
1018e858 bx lr
1018e85a ldr r0, [pc, #0xc] ; 0x2c01200c
1018e85c ldr r0, [r0]
1018e85e ubfx r0, r0, #4, #4
1018e862 strb r0, [r1]
1018e864 bx lr
1018e866 movs r0, r0
1018e868 movs r0, #0xc
1018e86a cmp r4, #1
1018e86c subs r0, r2, #2
1018e86e stm r1!, {r7}
1018e870 movs r4, #1
1018e872 asrs r3, r1
1018e874 b #0x1018e5b2
1018e876 asrs r0, r3, #0x20
1018e878 add r5, sp, #0x200
1018e87a asrs r2, r4, #1
1018e87c cmp r1, #9
1018e87e sub.w r3, r0, #9
1018e882 bhs #0x1018e8d8
1018e884 tbb [pc, r1]
1018e888 lsrs r5, r0, #0x20
1018e88a lsrs r3, r1, #0x18
1018e88c asrs r1, r2, #0x10
1018e88e adds r1, r3, #0
1018e890 movs r1, r4
1018e892 ldr r2, [pc, #0x60] ; 0x10632dd0
1018e894 movs r1, #2
1018e896 b #0x1018e8d0
1018e898 ldr r2, [pc, #0x58] ; 0x10632dd0
1018e89a adds r2, #8
1018e89c b #0x1018e8c4
1018e89e ldr r2, [pc, #0x54] ; 0x10632dd0
1018e8a0 adds r2, #0x24
1018e8a2 b #0x1018e8b4
1018e8a4 ldr r2, [pc, #0x4c] ; 0x10632dd0
1018e8a6 adds r2, #0x40
1018e8a8 b #0x1018e8c4
1018e8aa ldr r2, [pc, #0x48] ; 0x10632dd0
1018e8ac adds r2, #0x5c
1018e8ae b #0x1018e8c4
1018e8b0 ldr r2, [pc, #0x40] ; 0x10632dd0
1018e8b2 adds r2, #0x78
1018e8b4 mov r0, r3
1018e8b6 movs r1, #7
1018e8b8 b #0x1018e8d0
1018e8ba ldr r2, [pc, #0x38] ; 0x10632dd0
1018e8bc adds r2, #0x94
1018e8be b #0x1018e8c4
1018e8c0 ldr r2, [pc, #0x30] ; 0x10632dd0
1018e8c2 adds r2, #0xb0
1018e8c4 movs r1, #7
1018e8c6 subs r0, r0, #2
1018e8c8 b #0x1018e8d0
1018e8ca ldr r2, [pc, #0x28] ; 0x10632dd0
1018e8cc adds r2, #0xcc
1018e8ce movs r1, #6
1018e8d0 cmp r0, #0
1018e8d2 blt #0x1018e8d8
1018e8d4 cmp r1, r0
1018e8d6 bgt #0x1018e8dc
1018e8d8 movs r0, #0
1018e8da bx lr
1018e8dc ldr.w r0, [r2, r0, lsl #2]
1018e8e0 bx lr
1018e8e2 sub.w r3, r0, #0xf000
1018e8e6 subs r3, #0x10
1018e8e8 movs r0, #0
1018e8ea movs r2, #1
1018e8ec cmp r3, #0xc9
1018e8ee push {r4, lr}
1018e8f0 bhs #0x1018e8f8
1018e8f2 b #0x1018e8fa
1018e8f4 cmp r5, #0xd0
1018e8f6 asrs r3, r4, #1
1018e8f8 b #0x1018ed58
1018e8fa lsls r4, r3, #2
1018e8fc add r4, pc
1018e8fe ldr r4, [r4, #4]
1018e900 add pc, r4
1018e902 movs r0, r0
1018e904 lsls r4, r4, #0xc
1018e906 movs r0, r0
1018e908 lsls r2, r5, #0xc
1018e90a movs r0, r0
1018e90c lsls r0, r6, #0xc
1018e90e movs r0, r0
1018e910 lsls r6, r6, #0xc
1018e912 movs r0, r0
1018e914 lsls r4, r7, #0xc
1018e916 movs r0, r0
1018e918 lsls r2, r0, #0xd
1018e91a movs r0, r0
1018e91c lsls r0, r1, #0xd
1018e91e movs r0, r0
1018e920 lsls r6, r1, #0xd
1018e922 movs r0, r0
1018e924 lsls r4, r2, #0xd
1018e926 movs r0, r0
1018e928 lsls r2, r3, #0xd
1018e92a movs r0, r0
1018e92c lsls r0, r4, #0xd
1018e92e movs r0, r0
1018e930 lsls r6, r4, #0xd
1018e932 movs r0, r0
1018e934 lsls r4, r5, #0xd
1018e936 movs r0, r0
1018e938 lsls r2, r6, #0xd
1018e93a movs r0, r0
1018e93c lsls r0, r7, #0xd
1018e93e movs r0, r0
1018e940 lsls r6, r7, #0xd
1018e942 movs r0, r0
1018e944 lsls r4, r0, #0xe
1018e946 movs r0, r0
1018e948 lsls r2, r1, #0xe
1018e94a movs r0, r0
1018e94c lsls r2, r2, #0xe
1018e94e movs r0, r0
1018e950 lsls r0, r3, #0xe
1018e952 movs r0, r0
1018e954 lsls r6, r3, #0xe
1018e956 movs r0, r0
1018e958 lsls r4, r4, #0xe
1018e95a movs r0, r0
1018e95c lsls r2, r5, #0xe
1018e95e movs r0, r0
1018e960 lsls r0, r6, #0xe
1018e962 movs r0, r0
1018e964 lsls r6, r6, #0xe
1018e966 movs r0, r0
1018e968 lsls r4, r7, #0xe
1018e96a movs r0, r0
1018e96c lsls r2, r0, #0xf
1018e96e movs r0, r0
1018e970 lsls r0, r1, #0xf
1018e972 movs r0, r0
1018e974 lsls r6, r1, #0xf
1018e976 movs r0, r0
1018e978 lsls r4, r2, #0xf
1018e97a movs r0, r0
1018e97c lsls r2, r3, #0xf
1018e97e movs r0, r0
1018e980 lsls r0, r4, #0xf
1018e982 movs r0, r0
1018e984 lsls r6, r4, #0xf
1018e986 movs r0, r0
1018e988 lsls r4, r5, #0xf
1018e98a movs r0, r0
1018e98c lsls r4, r6, #0xf
1018e98e movs r0, r0
1018e990 lsls r2, r7, #0xf
1018e992 movs r0, r0
1018e994 lsls r0, r0, #0x10
1018e996 movs r0, r0
1018e998 lsls r6, r0, #0x10
1018e99a movs r0, r0
1018e99c lsls r4, r1, #0x10
1018e99e movs r0, r0
1018e9a0 lsls r2, r2, #0x10
1018e9a2 movs r0, r0
1018e9a4 lsls r0, r3, #0x10
1018e9a6 movs r0, r0
1018e9a8 lsls r6, r3, #0x10
1018e9aa movs r0, r0
1018e9ac lsls r4, r4, #0x10
1018e9ae movs r0, r0
1018e9b0 lsls r2, r5, #0x10
1018e9b2 movs r0, r0
1018e9b4 lsls r0, r6, #0x10
1018e9b6 movs r0, r0
1018e9b8 lsls r6, r6, #0x10
1018e9ba movs r0, r0
1018e9bc lsls r4, r7, #0x10
1018e9be movs r0, r0
1018e9c0 lsls r2, r0, #0x11
1018e9c2 movs r0, r0
1018e9c4 lsls r0, r1, #0x11
1018e9c6 movs r0, r0
1018e9c8 lsls r6, r1, #0x11
1018e9ca movs r0, r0
1018e9cc lsls r6, r2, #0x11
1018e9ce movs r0, r0
1018e9d0 lsls r4, r3, #0x11
1018e9d2 movs r0, r0
1018e9d4 lsls r2, r4, #0x11
1018e9d6 movs r0, r0
1018e9d8 lsls r0, r5, #0x11
1018e9da movs r0, r0
1018e9dc lsls r6, r5, #0x11
1018e9de movs r0, r0
1018e9e0 lsls r4, r6, #0x11
1018e9e2 movs r0, r0
1018e9e4 lsls r2, r7, #0x11
1018e9e6 movs r0, r0
1018e9e8 lsls r0, r0, #0x12
1018e9ea movs r0, r0
1018e9ec lsls r6, r0, #0x12
1018e9ee movs r0, r0
1018e9f0 lsls r4, r1, #0x12
1018e9f2 movs r0, r0
1018e9f4 lsls r2, r2, #0x12
1018e9f6 movs r0, r0
1018e9f8 lsls r0, r3, #0x12
1018e9fa movs r0, r0
1018e9fc lsls r6, r3, #0x12
1018e9fe movs r0, r0
1018ea00 lsls r4, r4, #0x12
1018ea02 movs r0, r0
1018ea04 lsls r2, r5, #0x12
1018ea06 movs r0, r0
1018ea08 lsls r0, r6, #0x12
1018ea0a movs r0, r0
1018ea0c lsls r0, r7, #0x12
1018ea0e movs r0, r0
1018ea10 lsls r6, r7, #0x12
1018ea12 movs r0, r0
1018ea14 lsls r4, r0, #0x13
1018ea16 movs r0, r0
1018ea18 lsls r2, r1, #0x13
1018ea1a movs r0, r0
1018ea1c lsls r0, r2, #0x13
1018ea1e movs r0, r0
1018ea20 lsls r6, r2, #0x13
1018ea22 movs r0, r0
1018ea24 lsls r4, r3, #0x13
1018ea26 movs r0, r0
1018ea28 lsls r2, r4, #0x13
1018ea2a movs r0, r0
1018ea2c lsls r0, r5, #0x13
1018ea2e movs r0, r0
1018ea30 lsls r6, r5, #0x13
1018ea32 movs r0, r0
1018ea34 lsls r4, r6, #0x13
1018ea36 movs r0, r0
1018ea38 lsls r2, r7, #0x13
1018ea3a movs r0, r0
1018ea3c lsls r0, r0, #0x14
1018ea3e movs r0, r0
1018ea40 lsls r6, r0, #0x14
1018ea42 movs r0, r0
1018ea44 lsls r4, r1, #0x14
1018ea46 movs r0, r0
1018ea48 lsls r2, r2, #0x14
1018ea4a movs r0, r0
1018ea4c lsls r2, r3, #0x14
1018ea4e movs r0, r0
1018ea50 lsls r0, r4, #0x14
1018ea52 movs r0, r0
1018ea54 lsls r6, r4, #0x14
1018ea56 movs r0, r0
1018ea58 lsls r4, r5, #0x14
1018ea5a movs r0, r0
1018ea5c lsls r2, r6, #0x14
1018ea5e movs r0, r0
1018ea60 lsls r0, r7, #0x14
1018ea62 movs r0, r0
1018ea64 lsls r6, r7, #0x14
1018ea66 movs r0, r0
1018ea68 lsls r4, r0, #0x15
1018ea6a movs r0, r0
1018ea6c lsls r2, r1, #0x15
1018ea6e movs r0, r0
1018ea70 lsls r0, r2, #0x15
1018ea72 movs r0, r0
1018ea74 lsls r6, r2, #0x15
1018ea76 movs r0, r0
1018ea78 lsls r4, r3, #0x15
1018ea7a movs r0, r0
1018ea7c lsls r2, r4, #0x15
1018ea7e movs r0, r0
1018ea80 lsls r0, r5, #0x15
1018ea82 movs r0, r0
1018ea84 lsls r6, r5, #0x15
1018ea86 movs r0, r0
1018ea88 lsls r4, r6, #0x15
1018ea8a movs r0, r0
1018ea8c lsls r2, r7, #0x15
1018ea8e movs r0, r0
1018ea90 lsls r0, r0, #0x16
1018ea92 movs r0, r0
1018ea94 lsls r6, r0, #0x16
1018ea96 movs r0, r0
1018ea98 lsls r4, r1, #0x16
1018ea9a movs r0, r0
1018ea9c lsls r2, r2, #0x16
1018ea9e movs r0, r0
1018eaa0 lsls r0, r3, #0x16
1018eaa2 movs r0, r0
1018eaa4 lsls r6, r3, #0x16
1018eaa6 movs r0, r0
1018eaa8 lsls r4, r4, #0x16
1018eaaa movs r0, r0
1018eaac lsls r2, r5, #0x16
1018eaae movs r0, r0
1018eab0 lsls r0, r6, #0x16
1018eab2 movs r0, r0
1018eab4 lsls r6, r6, #0x16
1018eab6 movs r0, r0
1018eab8 lsls r4, r7, #0x16
1018eaba movs r0, r0
1018eabc lsls r2, r0, #0x17
1018eabe movs r0, r0
1018eac0 lsls r0, r1, #0x17
1018eac2 movs r0, r0
1018eac4 lsls r6, r1, #0x17
1018eac6 movs r0, r0
1018eac8 lsls r4, r2, #0x17
1018eaca movs r0, r0
1018eacc lsls r4, r3, #0x17
1018eace movs r0, r0
1018ead0 lsls r2, r4, #0x17
1018ead2 movs r0, r0
1018ead4 lsls r0, r5, #0x17
1018ead6 movs r0, r0
1018ead8 lsls r6, r5, #0x17
1018eada movs r0, r0
1018eadc lsls r4, r6, #0x17
1018eade movs r0, r0
1018eae0 lsls r2, r7, #0x17
1018eae2 movs r0, r0
1018eae4 lsls r0, r0, #0x18
1018eae6 movs r0, r0
1018eae8 lsls r6, r0, #0x18
1018eaea movs r0, r0
1018eaec lsls r4, r1, #0x18
1018eaee movs r0, r0
1018eaf0 lsls r2, r2, #0x18
1018eaf2 movs r0, r0
1018eaf4 lsls r0, r3, #0x18
1018eaf6 movs r0, r0
1018eaf8 lsls r6, r3, #0x18
1018eafa movs r0, r0
1018eafc lsls r4, r4, #0x18
1018eafe movs r0, r0
1018eb00 lsls r2, r5, #0x18
1018eb02 movs r0, r0
1018eb04 lsls r0, r6, #0x18
1018eb06 movs r0, r0
1018eb08 lsls r6, r6, #0x18
1018eb0a movs r0, r0
1018eb0c lsls r6, r7, #0x18
1018eb0e movs r0, r0
1018eb10 lsls r4, r0, #0x19
1018eb12 movs r0, r0
1018eb14 lsls r2, r1, #0x19
1018eb16 movs r0, r0
1018eb18 lsls r0, r2, #0x19
1018eb1a movs r0, r0
1018eb1c lsls r6, r2, #0x19
1018eb1e movs r0, r0
1018eb20 lsls r4, r3, #0x19
1018eb22 movs r0, r0
1018eb24 lsls r2, r4, #0x19
1018eb26 movs r0, r0
1018eb28 lsls r0, r5, #0x19
1018eb2a movs r0, r0
1018eb2c lsls r6, r5, #0x19
1018eb2e movs r0, r0
1018eb30 lsls r4, r6, #0x19
1018eb32 movs r0, r0
1018eb34 lsls r2, r7, #0x19
1018eb36 movs r0, r0
1018eb38 lsls r0, r0, #0x1a
1018eb3a movs r0, r0
1018eb3c lsls r6, r0, #0x1a
1018eb3e movs r0, r0
1018eb40 lsls r4, r1, #0x1a
1018eb42 movs r0, r0
1018eb44 lsls r2, r2, #0x1a
1018eb46 movs r0, r0
1018eb48 lsls r0, r3, #0x1a
1018eb4a movs r0, r0
1018eb4c lsls r0, r4, #0x1a
1018eb4e movs r0, r0
1018eb50 lsls r6, r4, #0x1a
1018eb52 movs r0, r0
1018eb54 lsls r4, r5, #0x1a
1018eb56 movs r0, r0
1018eb58 lsls r2, r6, #0x1a
1018eb5a movs r0, r0
1018eb5c lsls r0, r7, #0x1a
1018eb5e movs r0, r0
1018eb60 lsls r6, r7, #0x1a
1018eb62 movs r0, r0
1018eb64 lsls r4, r0, #0x1b
1018eb66 movs r0, r0
1018eb68 lsls r2, r1, #0x1b
1018eb6a movs r0, r0
1018eb6c lsls r0, r2, #0x1b
1018eb6e movs r0, r0
1018eb70 lsls r6, r2, #0x1b
1018eb72 movs r0, r0
1018eb74 lsls r4, r3, #0x1b
1018eb76 movs r0, r0
1018eb78 lsls r2, r4, #0x1b
1018eb7a movs r0, r0
1018eb7c lsls r0, r5, #0x1b
1018eb7e movs r0, r0
1018eb80 lsls r6, r5, #0x1b
1018eb82 movs r0, r0
1018eb84 lsls r4, r6, #0x1b
1018eb86 movs r0, r0
1018eb88 lsls r2, r7, #0x1b
1018eb8a movs r0, r0
1018eb8c lsls r2, r0, #0x1c
1018eb8e movs r0, r0
1018eb90 lsls r0, r1, #0x1c
1018eb92 movs r0, r0
1018eb94 lsls r6, r1, #0x1c
1018eb96 movs r0, r0
1018eb98 lsls r4, r2, #0x1c
1018eb9a movs r0, r0
1018eb9c lsls r2, r3, #0x1c
1018eb9e movs r0, r0
1018eba0 lsls r0, r4, #0x1c
1018eba2 movs r0, r0
1018eba4 lsls r6, r4, #0x1c
1018eba6 movs r0, r0
1018eba8 lsls r4, r5, #0x1c
1018ebaa movs r0, r0
1018ebac lsls r2, r6, #0x1c
1018ebae movs r0, r0
1018ebb0 lsls r0, r7, #0x1c
1018ebb2 movs r0, r0
1018ebb4 lsls r6, r7, #0x1c
1018ebb6 movs r0, r0
1018ebb8 lsls r4, r0, #0x1d
1018ebba movs r0, r0
1018ebbc lsls r2, r1, #0x1d
1018ebbe movs r0, r0
1018ebc0 lsls r0, r2, #0x1d
1018ebc2 movs r0, r0
1018ebc4 lsls r6, r2, #0x1d
1018ebc6 movs r0, r0
1018ebc8 lsls r4, r7, #0x1d
1018ebca movs r0, r0
1018ebcc lsls r4, r3, #0x1d
1018ebce movs r0, r0
1018ebd0 lsls r4, r7, #0x1d
1018ebd2 movs r0, r0
1018ebd4 lsls r4, r4, #0x1d
1018ebd6 movs r0, r0
1018ebd8 lsls r4, r7, #0x1d
1018ebda movs r0, r0
1018ebdc lsls r2, r5, #0x1d
1018ebde movs r0, r0
1018ebe0 lsls r4, r7, #0x1d
1018ebe2 movs r0, r0
1018ebe4 lsls r4, r7, #0x1d
1018ebe6 movs r0, r0
1018ebe8 lsls r4, r7, #0x1d
1018ebea movs r0, r0
1018ebec lsls r4, r7, #0x1d
1018ebee movs r0, r0
1018ebf0 lsls r4, r7, #0x1d
1018ebf2 movs r0, r0
1018ebf4 lsls r4, r7, #0x1d
1018ebf6 movs r0, r0
1018ebf8 lsls r4, r7, #0x1d
1018ebfa movs r0, r0
1018ebfc lsls r4, r7, #0x1d
1018ebfe movs r0, r0
1018ec00 lsls r4, r7, #0x1d
1018ec02 movs r0, r0
1018ec04 lsls r4, r7, #0x1d
1018ec06 movs r0, r0
1018ec08 lsls r0, r6, #0x1d
1018ec0a movs r0, r0
1018ec0c lsls r6, r6, #0x1d
1018ec0e movs r0, r0
1018ec10 lsls r0, r0, #0x1e
1018ec12 movs r0, r0
1018ec14 lsls r6, r0, #0x1e
1018ec16 movs r0, r0
1018ec18 lsls r4, r1, #0x1e
1018ec1a movs r0, r0
1018ec1c lsls r2, r2, #0x1e
1018ec1e movs r0, r0
1018ec20 lsls r0, r3, #0x1e
1018ec22 movs r0, r0
1018ec24 lsls r6, r3, #0x1e
1018ec26 movs r0, r0
1018ec28 movw r0, #0x69e9
1018ec2c b #0x1018f080
1018ec2e movw r0, #0x69f5
1018ec32 b #0x1018f080
1018ec34 movw r0, #0x6a01
1018ec38 b #0x1018f080
1018ec3a movw r0, #0x6a0d
1018ec3e b #0x1018f080
1018ec40 movw r0, #0x6a19
1018ec44 b #0x1018f080
1018ec46 movw r0, #0x6a25
1018ec4a b #0x1018f080
1018ec4c movw r0, #0x6a31
1018ec50 b #0x1018f080
1018ec52 movw r0, #0x6a3d
1018ec56 b #0x1018f080
1018ec58 movw r0, #0x6a49
1018ec5c b #0x1018f080
1018ec5e movw r0, #0x6a55
1018ec62 b #0x1018f080
1018ec64 movw r0, #0x6a61
1018ec68 b #0x1018f080
1018ec6a movw r0, #0x6a6d
1018ec6e b #0x1018f080
1018ec70 movw r0, #0x6a79
1018ec74 b #0x1018f080
1018ec76 movw r0, #0x6a85
1018ec7a b #0x1018f080
1018ec7c movw r0, #0x6a91
1018ec80 b #0x1018f080
1018ec82 movw r0, #0x6a9d
1018ec86 b #0x1018f080
1018ec88 movw r0, #0x6aa9
1018ec8c b #0x1018ec92
1018ec8e movw r0, #0x6ad3
1018ec92 movs r2, #2
1018ec94 b #0x1018f080
1018ec96 movw r0, #0x6afd
1018ec9a b #0x1018ec92
1018ec9c movw r0, #0x6b27
1018eca0 b #0x1018ec92
1018eca2 movw r0, #0x6b51
1018eca6 b #0x1018ec92
1018eca8 movw r0, #0x6b7b
1018ecac b #0x1018ec92
1018ecae movw r0, #0x6ba5
1018ecb2 b #0x1018ec92
1018ecb4 movw r0, #0x6bcf
1018ecb8 b #0x1018ec92
1018ecba movw r0, #0x6bf9
1018ecbe b #0x1018ec92
1018ecc0 movw r0, #0x6c23
1018ecc4 b #0x1018ec92
1018ecc6 movw r0, #0x6c4d
1018ecca b #0x1018ec92
1018eccc movw r0, #0x6c77
1018ecd0 b #0x1018ec92
1018ecd2 movw r0, #0x6ca1
1018ecd6 b #0x1018ec92
1018ecd8 movw r0, #0x6ccb
1018ecdc b #0x1018ec92
1018ecde movw r0, #0x6cf5
1018ece2 b #0x1018ec92
1018ece4 movw r0, #0x6d1f
1018ece8 b #0x1018ec92
1018ecea movw r0, #0x6d49
1018ecee b #0x1018ecf4
1018ecf0 movw r0, #0x6d4d
1018ecf4 movs r2, #4
1018ecf6 b #0x1018f080
1018ecf8 movw r0, #0x6d51
1018ecfc b #0x1018ecf4
1018ecfe movw r0, #0x6d55
1018ed02 b #0x1018ecf4
1018ed04 movw r0, #0x6d59
1018ed08 b #0x1018ecf4
1018ed0a movw r0, #0x6d5d
1018ed0e b #0x1018ecf4
1018ed10 movw r0, #0x6d61
1018ed14 b #0x1018ecf4
1018ed16 movw r0, #0x6d65
1018ed1a b #0x1018ecf4
1018ed1c movw r0, #0x6d69
1018ed20 b #0x1018ecf4
1018ed22 movw r0, #0x6d6d
1018ed26 b #0x1018ecf4
1018ed28 movw r0, #0x6d71
1018ed2c b #0x1018ecf4
1018ed2e movw r0, #0x6d75
1018ed32 b #0x1018ecf4
1018ed34 movw r0, #0x6d79
1018ed38 b #0x1018ecf4
1018ed3a movw r0, #0x6d7d
1018ed3e b #0x1018ecf4
1018ed40 movw r0, #0x6d81
1018ed44 b #0x1018ecf4
1018ed46 movw r0, #0x6d85
1018ed4a b #0x1018ecf4
1018ed4c movw r0, #0x6d89
1018ed50 b #0x1018ed56
1018ed52 movw r0, #0x6d8d
1018ed56 movs r2, #5
1018ed58 b #0x1018f080
1018ed5a movw r0, #0x6d91
1018ed5e b #0x1018ed56
1018ed60 movw r0, #0x6d95
1018ed64 b #0x1018ed56
1018ed66 movw r0, #0x6d99
1018ed6a b #0x1018ed56
1018ed6c movw r0, #0x6d9d
1018ed70 b #0x1018ed56
1018ed72 movw r0, #0x6da1
1018ed76 b #0x1018ed56
1018ed78 movw r0, #0x6da5
1018ed7c b #0x1018ed56
1018ed7e movw r0, #0x6da9
1018ed82 b #0x1018ed56
1018ed84 movw r0, #0x6dad
1018ed88 b #0x1018ed56
1018ed8a movw r0, #0x6db1
1018ed8e b #0x1018ed56
1018ed90 movw r0, #0x6db5
1018ed94 b #0x1018ed56
1018ed96 movw r0, #0x6db9
1018ed9a b #0x1018ed56
1018ed9c movw r0, #0x6dbd
1018eda0 b #0x1018ed56
1018eda2 movw r0, #0x6dc1
1018eda6 b #0x1018ed56
1018eda8 movw r0, #0x6dc5
1018edac b #0x1018ed56
1018edae movw r0, #0x6dc9
1018edb2 b #0x1018edb8
1018edb4 movw r0, #0x6dcd
1018edb8 movs r2, #6
1018edba b #0x1018f080
1018edbc movw r0, #0x6dd1
1018edc0 b #0x1018edb8
1018edc2 movw r0, #0x6dd5
1018edc6 b #0x1018edb8
1018edc8 movw r0, #0x6dd9
1018edcc b #0x1018edb8
1018edce movw r0, #0x6ddd
1018edd2 b #0x1018edb8
1018edd4 movw r0, #0x6de1
1018edd8 b #0x1018edb8
1018edda movw r0, #0x6de5
1018edde b #0x1018edb8
1018ede0 movw r0, #0x6de9
1018ede4 b #0x1018edb8
1018ede6 movw r0, #0x6ded
1018edea b #0x1018edb8
1018edec movw r0, #0x6df1
1018edf0 b #0x1018edb8
1018edf2 movw r0, #0x6df5
1018edf6 b #0x1018edb8
1018edf8 movw r0, #0x6df9
1018edfc b #0x1018edb8
1018edfe movw r0, #0x6dfd
1018ee02 b #0x1018edb8
1018ee04 movw r0, #0x6e01
1018ee08 b #0x1018edb8
1018ee0a movw r0, #0x6e05
1018ee0e b #0x1018edb8
1018ee10 movw r0, #0x6e09
1018ee14 b #0x1018ee1a
1018ee16 movw r0, #0x6e0d
1018ee1a movs r2, #7
1018ee1c b #0x1018f080
1018ee1e movw r0, #0x6e11
1018ee22 b #0x1018ee1a
1018ee24 movw r0, #0x6e15
1018ee28 b #0x1018ee1a
1018ee2a movw r0, #0x6e19
1018ee2e b #0x1018ee1a
1018ee30 movw r0, #0x6e1d
1018ee34 b #0x1018ee1a
1018ee36 movw r0, #0x6e21
1018ee3a b #0x1018ee1a
1018ee3c movw r0, #0x6e25
1018ee40 b #0x1018ee1a
1018ee42 movw r0, #0x6e29
1018ee46 b #0x1018ee1a
1018ee48 movw r0, #0x6e2d
1018ee4c b #0x1018ee1a
1018ee4e movw r0, #0x6e31
1018ee52 b #0x1018ee1a
1018ee54 movw r0, #0x6e35
1018ee58 b #0x1018ee1a
1018ee5a movw r0, #0x6e39
1018ee5e b #0x1018ee1a
1018ee60 movw r0, #0x6e3d
1018ee64 b #0x1018ee1a
1018ee66 movw r0, #0x6e41
1018ee6a b #0x1018ee1a
1018ee6c movw r0, #0x6e45
1018ee70 b #0x1018ee1a
1018ee72 movw r0, #0x6e49
1018ee76 b #0x1018ee1a
1018ee78 movw r0, #0x6e75
1018ee7c b #0x1018ee1a
1018ee7e movw r0, #0x6ea1
1018ee82 b #0x1018ee1a
1018ee84 movw r0, #0x6ecd
1018ee88 b #0x1018ee1a
1018ee8a movw r0, #0x6ef9
1018ee8e b #0x1018ee1a
1018ee90 movw r0, #0x6f25
1018ee94 b #0x1018ee1a
1018ee96 movw r0, #0x6f51
1018ee9a b #0x1018ee1a
1018ee9c movw r0, #0x6f7d
1018eea0 b #0x1018ee1a
1018eea2 movw r0, #0x6fa9
1018eea6 b #0x1018ee1a
1018eea8 movw r0, #0x6fd5
1018eeac b #0x1018ee1a
1018eeae movw r0, #0x7001
1018eeb2 b #0x1018ee1a
1018eeb4 movw r0, #0x702d
1018eeb8 b #0x1018ee1a
1018eeba movw r0, #0x7059
1018eebe b #0x1018ee1a
1018eec0 movw r0, #0x7085
1018eec4 b #0x1018ee1a
1018eec6 movw r0, #0x70b1
1018eeca b #0x1018ee1a
1018eecc movw r0, #0x70dd
1018eed0 b #0x1018ee1a
1018eed2 movw r0, #0x7109
1018eed6 b #0x1018eedc
1018eed8 movw r0, #0x710d
1018eedc movs r2, #0xa
1018eede b #0x1018f080
1018eee0 movw r0, #0x7111
1018eee4 b #0x1018eedc
1018eee6 movw r0, #0x7115
1018eeea b #0x1018eedc
1018eeec movw r0, #0x7119
1018eef0 b #0x1018eedc
1018eef2 movw r0, #0x711d
1018eef6 b #0x1018eedc
1018eef8 movw r0, #0x7121
1018eefc b #0x1018eedc
1018eefe movw r0, #0x7125
1018ef02 b #0x1018eedc
1018ef04 movw r0, #0x7129
1018ef08 b #0x1018eedc
1018ef0a movw r0, #0x712d
1018ef0e b #0x1018eedc
1018ef10 movw r0, #0x7131
1018ef14 b #0x1018eedc
1018ef16 movw r0, #0x7135
1018ef1a b #0x1018eedc
1018ef1c movw r0, #0x7139
1018ef20 b #0x1018eedc
1018ef22 movw r0, #0x713d
1018ef26 b #0x1018eedc
1018ef28 movw r0, #0x7141
1018ef2c b #0x1018eedc
1018ef2e movw r0, #0x7145
1018ef32 b #0x1018eedc
1018ef34 movw r0, #0x7149
1018ef38 b #0x1018ef3e
1018ef3a movw r0, #0x7191
1018ef3e movs r2, #0xb
1018ef40 b #0x1018f080
1018ef42 movw r0, #0x71d9
1018ef46 b #0x1018ef3e
1018ef48 movw r0, #0x7221
1018ef4c b #0x1018ef3e
1018ef4e movw r0, #0x7269
1018ef52 b #0x1018ef3e
1018ef54 movw r0, #0x72b1
1018ef58 b #0x1018ef3e
1018ef5a movw r0, #0x72f9
1018ef5e b #0x1018ef3e
1018ef60 movw r0, #0x7341
1018ef64 b #0x1018ef3e
1018ef66 movw r0, #0x7389
1018ef6a b #0x1018ef3e
1018ef6c movw r0, #0x73d1
1018ef70 b #0x1018ef3e
1018ef72 movw r0, #0x7419
1018ef76 b #0x1018ef3e
1018ef78 movw r0, #0x7461
1018ef7c b #0x1018ef3e
1018ef7e movw r0, #0x74a9
1018ef82 b #0x1018ef3e
1018ef84 movw r0, #0x74f1
1018ef88 b #0x1018ef3e
1018ef8a movw r0, #0x7539
1018ef8e b #0x1018ef3e
1018ef90 movw r0, #0x7581
1018ef94 b #0x1018ef3e
1018ef96 movw r0, #0x75c9
1018ef9a b #0x1018efa0
1018ef9c movw r0, #0x75e7
1018efa0 movs r2, #0xd
1018efa2 b #0x1018f080
1018efa4 movw r0, #0x7605
1018efa8 b #0x1018efa0
1018efaa movw r0, #0x7623
1018efae b #0x1018efa0
1018efb0 movw r0, #0x7641
1018efb4 b #0x1018efa0
1018efb6 movw r0, #0x765f
1018efba b #0x1018efa0
1018efbc movw r0, #0x767d
1018efc0 b #0x1018efa0
1018efc2 movw r0, #0x769b
1018efc6 b #0x1018efa0
1018efc8 movw r0, #0x76b9
1018efcc b #0x1018efa0
1018efce movw r0, #0x76d7
1018efd2 b #0x1018efa0
1018efd4 movw r0, #0x76f5
1018efd8 b #0x1018efa0
1018efda movw r0, #0x7713
1018efde b #0x1018efa0
1018efe0 movw r0, #0x7731
1018efe4 b #0x1018efa0
1018efe6 movw r0, #0x774f
1018efea b #0x1018efa0
1018efec movw r0, #0x776d
1018eff0 b #0x1018efa0
1018eff2 movw r0, #0x778b
1018eff6 b #0x1018efa0
1018eff8 movw r0, #0x77a9
1018effc b #0x1018f002
1018effe .byte 0x47, 0xf2
