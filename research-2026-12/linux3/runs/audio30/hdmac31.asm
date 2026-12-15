69900 bpl #0x1006990a
69902 ldr r0, [r4]
69904 str r0, [r6]
69906 lsls r1, r0, #0x1f
69908 bne #0x10069902
6990a b #0x10069238
6990c push {r4, r5, r6, lr}
6990e ldrd r2, r1, [r0, #0x2c]
69912 movs r5, #0
69914 mov r3, r5
69916 cmp r2, r1
69918 bhi #0x1006991e
6991a movs r3, #1
6991c b #0x10069960
6991e ldr r4, [r0, #0x1c]
69920 ldr r2, [r4, #0x14]
69922 lsls r6, r2, #0x1d
69924 bpl #0x10069960
69926 lsls r2, r2, #0x1a
69928 bpl #0x10069960
6992a ldr r2, [r0, #0x20]
6992c ldr r6, [r0, #0x28]
6992e subs r2, r2, #1
69930 cbz r6, #0x1006995a
69932 add.w r5, r6, r1, lsl #1
69936 b #0x10069946
69938 ldrh r6, [r5], #2
6993c str r6, [r4]
6993e adds r1, r1, #1
69940 ldr r6, [r0, #0x2c]
69942 cmp r6, r1
69944 bls #0x10069956
69946 subs r2, r2, #1
69948 bhs #0x10069938
6994a b #0x1006995e
6994c str r5, [r4]
6994e adds r1, r1, #1
69950 ldr r6, [r0, #0x2c]
69952 cmp r6, r1
69954 bhi #0x1006995a
69956 movs r3, #1
69958 b #0x1006995e
6995a subs r2, r2, #1
6995c bhs #0x1006994c
6995e str r1, [r0, #0x30]
69960 mov r0, r3
69962 pop {r4, r5, r6, pc}
69964 subs r0, r5, #2
69966 stm r1!, {r7}
69968 subs r0, r1, #7
6996a stm r1!, {r7}
6996c movs r0, #0xe8
6996e stm r1!, {r7}
69970 movs r2, #8
69972 stm r1!, {r7}
69974 ldr r2, [r0, #4]
69976 ldr r0, [r2]
69978 ldr r0, [r0]
6997a ldr r2, [r2, #4]
6997c ldr r2, [r2]
6997e ubfx r3, r0, #0x10, #4
69982 ubfx r2, r2, #0x10, #3
69986 strb r2, [r1]
69988 strb r3, [r1, #1]
6998a strh r0, [r1, #2]
6998c bx lr
6998e add.w r0, r0, r0, lsl #3
69992 add.w r2, r1, r1, lsl #3
69996 ldr r1, [pc, #0x298] ; 0xc18056d0
69998 push {r4, r5, r6, lr}
6999a add.w r0, r1, r0, lsl #5
6999e add.w r4, r0, r2, lsl #2
699a2 add.w r1, r4, #0x18
699a6 mov r0, r4
699a8 mov r5, r1
699aa bl #0x10069974
699ae ldr r0, [r4, #4]
699b0 ldr r0, [r0, #4]
699b2 ldr r1, [r0]
699b4 bic r1, r1, #0x1f0000
699b8 str r1, [r0]
699ba ldr r2, [r4, #0x10]
699bc cmp r2, #0
699be beq #0x100699ca
699c0 ldr r0, [r4, #0x1c]
699c2 mov r1, r5
699c4 pop.w {r4, r5, r6, lr}
699c8 bx r2
699ca pop {r4, r5, r6, pc}
699cc movs r1, #1
699ce movs r0, #0
699d0 b #0x1006998e
699d2 push.w {r4, r5, r6, r7, r8, lr}
699d6 ldr.w r8, [pc, #0x258] ; 0xc18056d0
699da movs r5, #0
699dc movs r4, #0
699de add.w r1, r5, r5, lsl #3
699e2 add.w r7, r8, r1, lsl #5
699e6 add.w r1, r4, r4, lsl #3
699ea add.w r6, r7, r1, lsl #2
699ee ldrh.w r0, [r7, r1, lsl #2]
699f2 mov r1, r6
699f4 uxth r0, r0
699f6 bl #0x101bbf9e
699fa ldrd r0, r1, [r6, #8]
699fe bl #0x101aeea6
69a02 adds r4, r4, #1
69a04 uxtb r4, r4
69a06 cmp r4, #8
69a08 blo #0x100699e6
69a0a adds r5, r5, #1
69a0c uxtb r5, r5
69a0e cmp r5, #2
69a10 blo #0x100699dc
69a12 pop.w {r4, r5, r6, r7, r8, pc}
69a16 bx lr
69a18 bx lr
69a1a cbz r0, #0x10069a28
69a1c ldr r2, [pc, #0x214] ; 0x2c030000
69a1e ldr r0, [r2]
69a20 bfi r0, r1, #0x1c, #1
69a24 str r0, [r2]
69a26 bx lr
69a28 ldr r2, [pc, #0x20c] ; 0x2c020000
69a2a b #0x10069a1e
69a2c push.w {r4, r5, r6, r7, r8, lr}
69a30 movs r4, #0
69a32 movs r0, #0xe8
69a34 bl #0x101bbfb4
69a38 ldr r5, [pc, #0x1f4] ; 0xc18056d0
69a3a subs r5, r5, #4
69a3c str r0, [r5]
69a3e bl #0x101d91d6
69a42 ldr r6, [pc, #0x1f8] ; 0x10017
69a44 ldr r0, [r5]
69a46 mov r1, r6
69a48 bl #0x101d9616
69a4c ldr r0, [r5]
69a4e mov r1, r6
69a50 bl #0x101d961c
69a54 ldr r0, [r5]
69a56 bl #0x101d91d8
69a5a movs r1, #1
69a5c movs r0, #0
69a5e bl #0x10069a1a
69a62 movs r1, #1
69a64 mov r0, r1
69a66 bl #0x10069a1a
69a6a ldr r1, [pc, #0x1cc] ; 0x2c020000
69a6c ldr r0, [r1]
69a6e orr r0, r0, #0x80000000
69a72 str r0, [r1]
69a74 ldr r1, [pc, #0x1bc] ; 0x2c030000
69a76 ldr r0, [r1]
69a78 orr r0, r0, #0x80000000
69a7c str r0, [r1]
69a7e ldr.w r8, [pc, #0x1b0] ; 0xc18056d0
69a82 subs r7, r4, #1
69a84 add.w r1, r4, r4, lsl #3
69a88 movs r5, #0
69a8a add.w r6, r8, r1, lsl #5
69a8e mov r1, r7
69a90 add.w r0, r5, r5, lsl #3
69a94 add.w r0, r6, r0, lsl #2
69a98 ldr r0, [r0, #8]
69a9a bl #0x101ab994
69a9e adds r5, r5, #1
69aa0 uxtb r5, r5
69aa2 cmp r5, #8
69aa4 blo #0x10069a8e
69aa6 adds r4, r4, #1
69aa8 uxtb r4, r4
69aaa cmp r4, #2
69aac blo #0x10069a84
69aae b #0x10069a12
69ab0 bx lr
69ab2 push {r4, r5, r6, r7, lr}
69ab4 str r2, [r0, #0x10]
69ab6 ldr r2, [r0, #4]
69ab8 ldr r3, [r2]
69aba ldr r2, [r3]
69abc ldrb r7, [r1]
69abe bic r2, r2, #0x80000000
69ac2 ldrb r6, [r1, #1]
69ac4 ldrb r5, [r1, #2]
69ac6 bfi r2, r7, #0x18, #5
69aca ldrh r4, [r1, #4]
69acc bfi r2, r6, #0x14, #4
69ad0 bfi r2, r5, #0x10, #4
69ad4 bfi r2, r4, #0, #0x10
69ad8 str r2, [r3]
69ada ldr r2, [r0, #4]
69adc ldr r3, [r2, #4]
69ade ldr r2, [r3]
69ae0 ldrb r4, [r1, #6]
69ae2 ldrb r7, [r1, #7]
69ae4 ldrb.w ip, [r1, #8]
69ae8 bfi r2, r4, #0x1c, #2
69aec ldrb.w lr, [r1, #9]
69af0 ldrb r6, [r1, #0xa]
69af2 bfi r2, r7, #0x1a, #2
69af6 ldrb r5, [r1, #0xb]
69af8 ldrb r4, [r1, #0xc]
69afa bfi r2, ip, #0x19, #1
69afe bfi r2, lr, #0x18, #1
69b02 bfi r2, r6, #0x17, #1
69b06 bfi r2, r5, #0x16, #1
69b0a bfi r2, r4, #0x15, #1
69b0e str r2, [r3]
69b10 ldr r2, [r0, #4]
69b12 ldr r3, [r1, #0x10]
69b14 ldr r2, [r2, #8]
69b16 str r3, [r2]
69b18 ldr r0, [r0, #4]
69b1a ldr r1, [r1, #0x14]
69b1c ldr r0, [r0, #0xc]
69b1e str r1, [r0]
69b20 pop {r4, r5, r6, r7, pc}
69b22 push {r4, r5, r6, lr}
69b24 ldr r2, [r0, #4]
69b26 ldr r2, [r2]
69b28 ldr r2, [r2]
69b2a ubfx r3, r2, #0x18, #5
69b2e strb r3, [r1]
69b30 ubfx r4, r2, #0x14, #4
69b34 strb r4, [r1, #1]
69b36 ubfx r5, r2, #0x10, #4
69b3a strb r5, [r1, #2]
69b3c strh r2, [r1, #4]
69b3e ldr r2, [r0, #4]
69b40 ldr r2, [r2, #4]
69b42 ldr r2, [r2]
69b44 ubfx r6, r2, #0x1c, #2
69b48 strb r6, [r1, #6]
69b4a ubfx r3, r2, #0x1a, #2
69b4e strb r3, [r1, #7]
69b50 ubfx r4, r2, #0x19, #1
69b54 strb r4, [r1, #8]
69b56 ubfx r5, r2, #0x18, #1
69b5a strb r5, [r1, #9]
69b5c ubfx r6, r2, #0x17, #1
69b60 strb r6, [r1, #0xa]
69b62 ubfx r3, r2, #0x16, #1
69b66 strb r3, [r1, #0xb]
69b68 ubfx r2, r2, #0x15, #1
69b6c strb r2, [r1, #0xc]
69b6e ldr r2, [r0, #4]
69b70 ldr r2, [r2, #8]
69b72 ldr r2, [r2]
69b74 str r2, [r1, #0x10]
69b76 ldr r0, [r0, #4]
69b78 ldr r0, [r0, #0xc]
69b7a ldr r0, [r0]
69b7c str r0, [r1, #0x14]
69b7e pop {r4, r5, r6, pc}
69b80 push {r4, lr}
69b82 ldr r2, [r0, #4]
69b84 ldr r3, [r2]
69b86 ldr r3, [r3]
69b88 ldr r2, [r2, #4]
69b8a ldr r4, [r2]
69b8c bic r4, r4, #0x70000
69b90 orr r4, r4, #0x180000
69b94 str r4, [r2]
69b96 cmp r1, #1
69b98 beq #0x10069baa
69b9a bic r1, r3, #0x20000000
69b9e ldr r0, [r0, #4]
69ba0 orr r1, r1, #0x80000000
69ba4 ldr r0, [r0]
69ba6 str r1, [r0]
69ba8 pop {r4, pc}
69baa ldr r2, [r0, #4]
69bac bic r1, r3, #0x1f000000
69bb0 ldr r2, [r2]
69bb2 str r1, [r2]
69bb4 orr r1, r1, #0x20000000
69bb8 b #0x10069b9e
69bba ldrb r2, [r0, #0x18]
69bbc strb r2, [r1]
69bbe ldrb r2, [r0, #0x19]
69bc0 strb r2, [r1, #1]
69bc2 ldrh r0, [r0, #0x1a]
69bc4 strh r0, [r1, #2]
69bc6 bx lr
69bc8 ldr r0, [r0, #4]
69bca ldr r0, [r0]
69bcc ldr r1, [r0]
69bce bic r1, r1, #0x80000000
69bd2 str r1, [r0]
69bd4 bx lr
69bd6 movs r1, #0
69bd8 mov r0, r1
69bda b #0x1006998e
69bdc movs r1, #2
69bde movs r0, #0
69be0 b #0x1006998e
69be2 movs r1, #3
69be4 movs r0, #0
69be6 b #0x1006998e
69be8 movs r1, #4
69bea movs r0, #0
69bec b #0x1006998e
69bee movs r1, #5
69bf0 movs r0, #0
69bf2 b #0x1006998e
69bf4 movs r1, #6
69bf6 movs r0, #0
69bf8 b #0x1006998e
69bfa movs r1, #7
69bfc movs r0, #0
69bfe b #0x1006998e
69c00 movs r1, #0
69c02 movs r0, #1
69c04 b #0x1006998e
69c06 movs r1, #1
69c08 mov r0, r1
69c0a b #0x1006998e
69c0c movs r1, #2
69c0e movs r0, #1
69c10 b #0x1006998e
69c12 movs r1, #3
69c14 movs r0, #1
69c16 b #0x1006998e
69c18 movs r1, #4
69c1a movs r0, #1
69c1c b #0x1006998e
69c1e movs r1, #5
69c20 movs r0, #1
69c22 b #0x1006998e
69c24 movs r1, #6
69c26 movs r0, #1
69c28 b #0x1006998e
69c2a movs r1, #7
69c2c movs r0, #1
69c2e b #0x1006998e
69c30 ldrsb r0, [r2, r3]
69c32 stm r1!, {r7}
69c34 movs r0, r0
69c36 cmp r4, #3
69c38 movs r0, r0
69c3a cmp r4, #2
69c3c movs r7, r2
69c3e movs r1, r0
69c40 ldr r1, [pc, #0x194] ; 0xc180659c
69c42 add.w r0, r0, r0, lsl #3
69c46 add.w r0, r1, r0, lsl #2
69c4a add.w r1, r0, #0x18
69c4e ldr r2, [r0, #4]
69c50 ldr r2, [r2, #0x20]
69c52 ldr r2, [r2]
69c54 and r2, r2, #0xf
69c58 strb r2, [r0, #0x18]
69c5a ldr r2, [r0, #4]
69c5c ldr r2, [r2]
69c5e ldr r2, [r2]
69c60 str r2, [r0, #0x1c]
69c62 ldr r2, [r0, #4]
69c64 ldr r2, [r2, #0x20]
69c66 ldr r3, [r2]
69c68 bic r3, r3, #0xf
69c6c str r3, [r2]
69c6e ldr r2, [r0, #4]
69c70 ldr r2, [r2, #0x18]
69c72 ldr r3, [r2]
69c74 bic r3, r3, #3
69c78 str r3, [r2]
69c7a ldr r2, [r0, #0x10]
69c7c cmp r2, #0
69c7e beq #0x10069c84
69c80 ldr r0, [r0, #0x20]
69c82 bx r2
69c84 bx lr
69c86 movs r0, #0
69c88 b #0x10069c40
69c8a push {r4, r5, r6, lr}
69c8c ldr r6, [pc, #0x148] ; 0xc180659c
69c8e movs r4, #0
69c90 add.w r1, r4, r4, lsl #3
69c94 add.w r5, r6, r1, lsl #2
69c98 ldrh.w r0, [r6, r1, lsl #2]
69c9c mov r1, r5
69c9e uxth r0, r0
69ca0 bl #0x101bbf9e
69ca4 ldrd r0, r1, [r5, #8]
69ca8 bl #0x101aeea6
69cac adds r4, r4, #1
69cae uxtb r4, r4
69cb0 cmp r4, #4
69cb2 blo #0x10069c90
69cb4 pop {r4, r5, r6, pc}
69cb6 bx lr
69cb8 bx lr
69cba ldr r1, [pc, #0x120] ; 0x4251000
69cbc push {r4, r5, r6, lr}
69cbe movs r4, #0
69cc0 ldr r0, [r1]
69cc2 orr r0, r0, #0x10000000
69cc6 str r0, [r1]
69cc8 ldr r5, [pc, #0x10c] ; 0xc180659c
69cca subs r6, r4, #1
69ccc add.w r0, r4, r4, lsl #3
69cd0 mov r1, r6
69cd2 add.w r0, r5, r0, lsl #2
69cd6 ldr r0, [r0, #8]
69cd8 bl #0x101ab994
69cdc adds r4, r4, #1
69cde uxtb r4, r4
69ce0 cmp r4, #4
69ce2 blo #0x10069ccc
69ce4 pop {r4, r5, r6, pc}
69ce6 bx lr
69ce8 push {r4, r5, r6, r7, lr}
69cea str r2, [r0, #0x10]
69cec ldr r2, [r0, #4]
69cee ldr r3, [r2]
69cf0 ldr r2, [r1]
69cf2 str r2, [r3]
69cf4 ldr r2, [r0, #4]
69cf6 ldr r3, [r1, #4]
69cf8 ldr r2, [r2, #4]
69cfa str r3, [r2]
69cfc ldr r2, [r0, #4]
69cfe ldr r3, [r1, #8]
69d00 ldr r2, [r2, #8]
69d02 str r3, [r2]
69d04 ldr r2, [r0, #4]
69d06 ldr r3, [r2, #0xc]
69d08 ldr r2, [r3]
69d0a ldrb r7, [r1, #0xc]
69d0c ldrb r6, [r1, #0xd]
69d0e ldrb r5, [r1, #0xe]
69d10 bfi r2, r7, #0x10, #2
69d14 ldrb r4, [r1, #0xf]
69d16 bfi r2, r6, #8, #4
69d1a bfi r2, r5, #2, #1
69d1e bfi r2, r4, #0, #1
69d22 str r2, [r3]
69d24 ldr r2, [r0, #4]
69d26 ldr r3, [r2, #0x10]
69d28 ldr r2, [r3]
69d2a ldrb r7, [r1, #0x10]
69d2c ldrb r6, [r1, #0x11]
69d2e ldrb r5, [r1, #0x12]
69d30 bfi r2, r7, #0x10, #2
69d34 ldrb r4, [r1, #0x13]
69d36 bfi r2, r6, #8, #4
69d3a bfi r2, r5, #2, #1
69d3e bfi r2, r4, #0, #1
69d42 str r2, [r3]
69d44 ldr r2, [r0, #4]
69d46 ldr r3, [r2, #0x14]
69d48 ldr r2, [r3]
69d4a ldr r5, [r1, #0x14]
69d4c ldrb r4, [r1, #0x18]
69d4e bfi r2, r5, #4, #0x1c
69d52 bfi r2, r4, #0, #1
69d56 str r2, [r3]
69d58 ldr r0, [r0, #4]
69d5a ldr r2, [r0, #0x18]
69d5c ldr r0, [r2]
69d5e ldrb r6, [r1, #0x19]
69d60 ldrb r5, [r1, #0x1a]
69d62 ldrb r4, [r1, #0x1b]
69d64 bfi r0, r6, #0x14, #4
69d68 ldrb r3, [r1, #0x1c]
69d6a ldrb r1, [r1, #0x1d]
69d6c bfi r0, r5, #0xf, #1
69d70 bfi r0, r4, #0xc, #1
69d74 bfi r0, r3, #8, #1
69d78 bfi r0, r1, #4, #1
69d7c str r0, [r2]
69d7e pop {r4, r5, r6, r7, pc}
69d80 ldr r2, [pc, #0x58] ; 0x4251000
69d82 ldr r1, [r2]
69d84 bfi r1, r0, #0x18, #1
69d88 str r1, [r2]
69d8a bx lr
69d8c ldr r2, [pc, #0x4c] ; 0x4251000
69d8e ldr r1, [r2]
69d90 bfi r1, r0, #0x14, #1
69d94 str r1, [r2]
69d96 bx lr
69d98 ldr r0, [r0, #4]
69d9a ldr r0, [r0, #0x18]
69d9c ldr r2, [r0]
69d9e cmp r1, #1
69da0 orr r1, r2, #3
69da4 beq #0x10069db2
69da6 bic r1, r1, #0x1000000
69daa orr r1, r1, #0x10000000
69dae str r1, [r0]
69db0 bx lr
69db2 bic r1, r1, #0xf00000
69db6 orr r1, r1, #0x1000000
69dba add.w r1, r1, #0x100000
69dbe b #0x10069daa
69dc0 ldrb r2, [r0, #0x18]
69dc2 strb r2, [r1]
69dc4 ldr r0, [r0, #0x1c]
69dc6 str r0, [r1, #4]
69dc8 bx lr
69dca movs r0, #1
69dcc b #0x10069c40
69dce movs r0, #2
69dd0 b #0x10069c40
69dd2 movs r0, #3
69dd4 b #0x10069c40
69dd6 movs r0, r0
69dd8 str r4, [r3, #0x58]
69dda stm r1!, {r7}
69ddc asrs r0, r0, #0x20
69dde lsls r5, r4, #0x10
69de0 movs r2, #0
69de2 mov r1, r2
69de4 str.w r2, [r0, r1, lsl #2]
69de8 adds r1, r1, #1
69dea cmp r1, #8
69dec blt #0x10069de4
69dee bx lr
69df0 push.w {r4, r5, r6, r7, r8, lr}
69df4 movs r4, #0
69df6 mov r6, r2
69df8 mov r7, r1
69dfa mov r5, r0
69dfc ldr.w r2, [r5, r4, lsl #2]
69e00 cbz r2, #0x10069e08
69e02 mov r1, r6
69e04 mov r0, r7
69e06 blx r2
69e08 adds r4, r4, #1
69e0a cmp r4, #8
69e0c blt #0x10069dfc
69e0e pop.w {r4, r5, r6, r7, r8, pc}
69e12 movs r2, #0
69e14 ldr.w r3, [r0, r2, lsl #2]
69e18 cbz r3, #0x10069e24
69e1a adds r2, r2, #1
69e1c cmp r2, #8
69e1e blt #0x10069e14
69e20 movs r0, #0
69e22 bx lr
69e24 str.w r1, [r0, r2, lsl #2]
69e28 mov r0, r1
69e2a bx lr
69e2c movs r2, #0
69e2e mov r3, r0
69e30 mov r0, r2
69e32 push {r4, lr}
69e34 ldr.w r4, [r3, r2, lsl #2]
69e38 cmp r4, r1
69e3a bne #0x10069e46
69e3c movs r1, #0
69e3e movs r0, #1
69e40 str.w r1, [r3, r2, lsl #2]
69e44 pop {r4, pc}
69e46 adds r2, r2, #1
69e48 cmp r2, #8
69e4a blt #0x10069e34
69e4c pop {r4, pc}
69e4e movs r0, r0
69e50 ldr r0, [pc, #0x7c] ; 0xc180e9cc
69e52 ldr r0, [r0]
69e54 ldr r1, [r0]
69e56 bx r1
69e58 ldr r0, [pc, #0x74] ; 0xc180e9cc
69e5a ldr r0, [r0]
69e5c ldr r1, [r0, #4]
69e5e bx r1
69e60 ldr r0, [pc, #0x6c] ; 0xc180e9cc
69e62 ldr r0, [r0]
69e64 ldr r1, [r0, #8]
69e66 bx r1
69e68 ldr r0, [pc, #0x64] ; 0xc180e9cc
69e6a ldr r0, [r0]
69e6c ldr r1, [r0, #0xc]
69e6e bx r1
69e70 ldr r1, [pc, #0x5c] ; 0xc180e9cc
69e72 str r0, [r1]
69e74 bx lr
69e76 push {r4, r5}
69e78 mov r4, r0
69e7a ldr r0, [pc, #0x54] ; 0xc180e9cc
69e7c mov r2, r1
69e7e mov r1, r4
69e80 ldr r0, [r0]
69e82 ldr r3, [r0, #0x10]
69e84 pop {r4, r5}
69e86 bx r3
69e88 mov r1, r0
69e8a ldr r0, [pc, #0x44] ; 0xc180e9cc
69e8c ldr r0, [r0]
69e8e ldr r2, [r0, #0x14]
69e90 bx r2
69e92 ldr r0, [pc, #0x3c] ; 0xc180e9cc
69e94 ldr r0, [r0]
69e96 ldr r1, [r0, #0x18]
69e98 bx r1
69e9a push {r4, r5}
69e9c mov r4, r0
69e9e ldr r0, [pc, #0x30] ; 0xc180e9cc
69ea0 mov r2, r1
69ea2 mov r1, r4
69ea4 ldr r0, [r0]
69ea6 ldr r3, [r0, #0x1c]
69ea8 pop {r4, r5}
69eaa bx r3
69eac mov r1, r0
69eae ldr r0, [pc, #0x20] ; 0xc180e9cc
69eb0 ldr r0, [r0]
69eb2 ldr r2, [r0, #0x20]
69eb4 bx r2
69eb6 push {r2, r3, r4, r5, r6, lr}
69eb8 mov r5, r0
69eba ldr r0, [sp, #0x18]
69ebc strd r3, r0, [sp]
69ec0 ldr r0, [pc, #0xc] ; 0xc180e9cc
69ec2 mov r3, r2
69ec4 mov r2, r1
69ec6 mov r1, r5
69ec8 ldr r0, [r0]
69eca ldr r4, [r0, #0x24]
69ecc blx r4
69ece pop {r2, r3, r4, r5, r6, pc}
69ed0 strd ip, r1, [ip, #0x200]
69ed4 ldr r0, [pc, #0x64] ; 0xc1816560
69ed6 ldr r0, [r0]
69ed8 ldr r1, [r0, #0x34]
69eda bx r1
69edc ldr r0, [pc, #0x5c] ; 0xc1816560
69ede ldr r0, [r0]
69ee0 ldr r1, [r0, #0x38]
69ee2 bx r1
69ee4 ldr r0, [pc, #0x54] ; 0xc1816560
69ee6 ldr r0, [r0]
69ee8 ldr r1, [r0, #0x3c]
69eea bx r1
69eec ldr r0, [pc, #0x4c] ; 0xc1816560
69eee ldr r0, [r0]
69ef0 ldr r1, [r0, #0x40]
69ef2 bx r1
69ef4 ldr r1, [pc, #0x44] ; 0xc1816560
69ef6 str r0, [r1]
69ef8 bx lr
69efa ldr r0, [pc, #0x40] ; 0xc1816560
69efc ldr r0, [r0]
69efe ldr r1, [r0, #0x44]
69f00 bx r1
69f02 mov r1, r0
69f04 ldr r0, [pc, #0x34] ; 0xc1816560
69f06 ldr r0, [r0]
69f08 ldr r2, [r0, #0x48]
69f0a bx r2
69f0c mov r1, r0
69f0e ldr r0, [pc, #0x2c] ; 0xc1816560
69f10 ldr r0, [r0]
69f12 ldr r2, [r0, #0x4c]
69f14 bx r2
69f16 mov r1, r0
69f18 ldr r0, [pc, #0x20] ; 0xc1816560
69f1a ldr r0, [r0]
69f1c ldr r2, [r0, #0x50]
69f1e bx r2
69f20 push {r4, r5}
69f22 mov r4, r0
69f24 ldr r0, [pc, #0x14] ; 0xc1816560
69f26 mov r2, r1
69f28 mov r1, r4
69f2a ldr r0, [r0]
69f2c ldr r3, [r0, #0x54]
69f2e pop {r4, r5}
69f30 bx r3
69f32 mov r1, r0
69f34 ldr r0, [pc, #4] ; 0xc1816560
69f36 ldr r0, [r0]
69f38 ldr r2, [r0, #0x58]
69f3a bx r2
69f3c str r0, [r4, #0x54]
69f3e stm r1!, {r0, r7}
69f40 mov r1, r0
69f42 ldr r0, [pc, #0x100] ; 0xc181725c
69f44 ldr r0, [r0]
69f46 ldr r2, [r0, #0x30]
69f48 bx r2
69f4a mov r1, r0
69f4c ldr r0, [pc, #0xf4] ; 0xc181725c
69f4e ldr r0, [r0]
69f50 ldr r2, [r0, #0x34]
69f52 bx r2
69f54 mov r1, r0
69f56 ldr r0, [pc, #0xec] ; 0xc181725c
69f58 ldr r0, [r0]
69f5a ldr r2, [r0, #0x38]
69f5c bx r2
69f5e mov r1, r0
69f60 ldr r0, [pc, #0xe0] ; 0xc181725c
69f62 ldr r0, [r0]
69f64 ldr r2, [r0, #0x3c]
69f66 bx r2
69f68 ldr r1, [pc, #0xd8] ; 0xc181725c
69f6a str r0, [r1]
69f6c bx lr
69f6e push {r4, r5}
69f70 mov r4, r0
69f72 ldr r0, [pc, #0xd0] ; 0xc181725c
69f74 mov r2, r1
69f76 mov r1, r4
69f78 ldr r0, [r0]
69f7a ldr r3, [r0, #0x40]
69f7c pop {r4, r5}
69f7e bx r3
69f80 mov r1, r0
69f82 ldr r0, [pc, #0xc0] ; 0xc181725c
69f84 ldr r0, [r0]
69f86 ldr r2, [r0, #0x44]
69f88 bx r2
69f8a mov r1, r0
69f8c ldr r0, [pc, #0xb4] ; 0xc181725c
69f8e ldr r0, [r0]
69f90 ldr r2, [r0, #0x48]
69f92 bx r2
69f94 mov r1, r0
69f96 ldr r0, [pc, #0xac] ; 0xc181725c
69f98 ldr r0, [r0]
69f9a ldr r2, [r0, #0x4c]
69f9c bx r2
69f9e push {r4, r5}
69fa0 mov r5, r0
69fa2 ldr r0, [pc, #0xa0] ; 0xc181725c
69fa4 mov r3, r2
69fa6 mov r2, r1
69fa8 mov r1, r5
69faa ldr r0, [r0]
69fac ldr r4, [r0, #0x50]
69fae mov ip, r4
69fb0 pop {r4, r5}
69fb2 bx ip
69fb4 mov r1, r0
69fb6 ldr r0, [pc, #0x8c] ; 0xc181725c
69fb8 ldr r0, [r0]
69fba ldr r2, [r0, #0x54]
69fbc bx r2
69fbe mov r1, r0
69fc0 ldr r0, [pc, #0x80] ; 0xc181725c
69fc2 ldr r0, [r0]
69fc4 ldr r2, [r0, #0x58]
69fc6 bx r2
69fc8 push {r4, r5}
69fca mov r5, r0
69fcc ldr r0, [pc, #0x74] ; 0xc181725c
69fce mov r3, r2
69fd0 mov r2, r1
69fd2 mov r1, r5
69fd4 ldr r0, [r0]
69fd6 ldr r4, [r0, #0x5c]
69fd8 mov ip, r4
69fda pop {r4, r5}
69fdc bx ip
69fde mov r1, r0
69fe0 ldr r0, [pc, #0x60] ; 0xc181725c
69fe2 ldr r0, [r0]
69fe4 ldr r2, [r0, #0x60]
69fe6 bx r2
69fe8 mov r1, r0
69fea ldr r0, [pc, #0x58] ; 0xc181725c
69fec ldr r0, [r0]
69fee ldr r2, [r0, #0x64]
69ff0 bx r2
69ff2 mov r1, r0
69ff4 ldr r0, [pc, #0x4c] ; 0xc181725c
69ff6 ldr r0, [r0]
69ff8 ldr r2, [r0, #0x68]
69ffa bx r2
69ffc push {r4, r5}
69ffe mov r4, r0
6a000 ldr r0, [pc, #0x40] ; 0xc181725c
6a002 mov r2, r1
6a004 mov r1, r4
6a006 ldr r0, [r0]
6a008 ldr r3, [r0, #0x6c]
6a00a pop {r4, r5}
6a00c bx r3
6a00e mov r1, r0
6a010 ldr r0, [pc, #0x30] ; 0xc181725c
6a012 ldr r0, [r0]
6a014 ldr r2, [r0, #0x70]
6a016 bx r2
6a018 mov r1, r0
6a01a ldr r0, [pc, #0x28] ; 0xc181725c
6a01c ldr r0, [r0]
6a01e ldr r2, [r0, #0x74]
6a020 bx r2
6a022 mov r1, r0
6a024 ldr r0, [pc, #0x1c] ; 0xc181725c
6a026 ldr r0, [r0]
6a028 ldr r2, [r0, #0x78]
6a02a bx r2
6a02c mov r1, r0
6a02e ldr r0, [pc, #0x14] ; 0xc181725c
6a030 ldr r0, [r0]
6a032 ldr r2, [r0, #0x7c]
6a034 bx r2
6a036 mov r1, r0
6a038 ldr r0, [pc, #8] ; 0xc181725c
6a03a ldr r0, [r0]
6a03c ldr.w r2, [r0, #0x80]
6a040 bx r2
6a042 movs r0, r0
6a044 strb r4, [r3, #9]
6a046 stm r1!, {r0, r7}
6a048 b.w #0x10099ec4
6a04c push {r4, r5, r6, lr}
6a04e movs r3, #0
6a050 str.w r3, [r0, #0xe0]
6a054 strb.w r1, [r0, #0xe4]
6a058 mov r4, r0
6a05a ldr r0, [r0]
6a05c uxtb r6, r2
6a05e mov r5, r3
6a060 ldr.w r0, [r0, #0xc0]
6a064 blx r0
6a066 bl #0x1015c942
6a06a cbz r0, #0x1006a072
6a06c cmp r6, #5
6a06e beq #0x1006a08c
6a070 b #0x1006a09a
6a072 movs r0, #2
6a074 str.w r0, [r4, #0xe0]
6a078 ldr r0, [r4]
6a07a movs r3, #2
6a07c movs r2, #1
6a07e mov r1, r3
6a080 ldr.w r4, [r0, #0x88]
6a084 mov ip, r4
6a086 pop.w {r4, r5, r6, lr}
6a08a bx ip
6a08c cmp r0, #1
6a08e bne #0x1006a092
6a090 movs r5, #0x1e
6a092 movs r0, #0
6a094 mov r1, r5
6a096 bl #0x1015ca86
6a09a ldrb.w r2, [r4, #0xe4]
6a09e movs r1, #1
6a0a0 ldr r0, [r4]
6a0a2 pop.w {r4, r5, r6, lr}
6a0a6 b.w #0x10099ec8
6a0aa push {r4, r5, r6, lr}
6a0ac mov r4, r0
6a0ae ldrh r0, [r1]
6a0b0 mov r5, r1
6a0b2 cmp r0, #0x20
6a0b4 beq #0x1006a0c4
6a0b6 ldr r0, [r4]
6a0b8 ldr.w r1, [r0, #0xa8]
6a0bc blx r1
6a0be cmp r0, #2
6a0c0 beq #0x1006a0ce
6a0c2 mov r1, r5
6a0c4 mov r0, r4
6a0c6 pop.w {r4, r5, r6, lr}
6a0ca b.w #0x1009a0bc
6a0ce ldr r0, [r4]
6a0d0 movs r2, #6
6a0d2 pop.w {r4, r5, r6, lr}
6a0d6 movs r1, #0xa
6a0d8 b.w #0x10099ec8
6a0dc push {r4, r5, r6, lr}
6a0de mov r4, r0
6a0e0 ldrh r0, [r1]
6a0e2 mov r5, r1
6a0e4 cmp r0, #0x20
6a0e6 beq #0x1006a0f6
6a0e8 ldr r0, [r4]
6a0ea ldr.w r1, [r0, #0xa8]
6a0ee blx r1
6a0f0 cmp r0, #2
6a0f2 beq #0x1006a100
6a0f4 mov r1, r5
6a0f6 mov r0, r4
6a0f8 pop.w {r4, r5, r6, lr}
6a0fc b.w #0x1009a114
6a100 ldr r0, [r4]
6a102 movs r2, #0
6a104 pop.w {r4, r5, r6, lr}
6a108 movs r1, #0xb
6a10a b.w #0x10099ec8
6a10e push {r4, lr}
6a110 ldrb r0, [r1, #1]
6a112 cmp r0, #5
6a114 bne #0x1006a140
6a116 ldrb r0, [r1]
6a118 cmp r0, #5
6a11a bhs #0x1006a140
6a11c tbb [pc, r0]
6a120 lsrs r3, r0, #0x10
6a122 lsls r3, r0, #0x18
6a124 movs r1, r1
6a126 movs r1, #0x1b
6a128 movs r0, #1
6a12a b #0x1006a13c
6a12c movs r1, #0x1b
6a12e movs r0, #2
6a130 b #0x1006a13c
6a132 movs r1, #0x1b
6a134 movs r0, #3
6a136 b #0x1006a13c
6a138 movs r1, #0x1b
6a13a movs r0, #0
6a13c bl #0x1015ca86
6a140 movs r0, #0
6a142 pop {r4, pc}
6a144 b.w #0x10099ec4
6a148 push.w {r4, r5, r6, r7, r8, lr}
6a14c strb.w r2, [r0, #0xe4]
6a150 movs r5, #0
6a152 str.w r5, [r0, #0xe0]
6a156 mov r4, r0
6a158 str.w r5, [r0, #0xfc]
6a15c mov r8, r1
6a15e str.w r5, [r0, #0x100]
6a162 movs r1, #4
6a164 str.w r5, [r0, #0x104]
6a168 str.w r5, [r0, #0x108]
6a16c str.w r5, [r0, #0x10c]
6a170 str.w r5, [r0, #0x114]
6a174 str.w r5, [r0, #0x118]
6a178 ldr r0, [r4], #0xc8
6a17c ldr.w r2, [r0, #0x98]
6a180 blx r2
6a182 ldr r0, [r4, #-0xc8]
6a186 movs r3, #8
6a188 movs r2, #0
6a18a movs r1, #2
6a18c ldr.w r6, [r0, #0x88]
6a190 blx r6
6a192 movs r1, #1
6a194 movs r0, #0
6a196 bl #0x1009aab4
6a19a movs r0, #0
6a19c bl #0x1009aa6a
6a1a0 ldrb r0, [r4, #0x1c]
6a1a2 subs r4, #0xc8
6a1a4 cmp r0, #3
6a1a6 beq #0x1006a1c4
6a1a8 cmp r0, #4
6a1aa beq #0x1006a1c4
6a1ac ldr r0, [r4]
6a1ae ldr.w r1, [r0, #0xa0]
6a1b2 blx r1
6a1b4 cmp r0, #1
6a1b6 bne #0x1006a1c4
6a1b8 ldr.w r0, [r4, #0xfc]
6a1bc orr r1, r0, #0x200
6a1c0 str.w r1, [r4, #0xfc]
6a1c4 bl #0x104d2e0c
6a1c8 mov r6, r0
6a1ca movw r0, #0x1801
6a1ce bl #0x1015ca96
6a1d2 mov r7, r0
6a1d4 movw r0, #0x1802
6a1d8 bl #0x1015ca96
6a1dc ldr r2, [pc, #0x3f8] ; 0xc181b6ac
6a1de orrs r0, r7
6a1e0 str r5, [r2]
6a1e2 ldr r3, [r4]
6a1e4 ldr.w r1, [r3, #0x308]
6a1e8 orrs r1, r0
6a1ea bne #0x1006a1f2
6a1ec cbz r6, #0x1006a1f2
6a1ee movs r0, #1
6a1f0 str r0, [r2]
6a1f2 mov r2, r8
6a1f4 mov r0, r3
6a1f6 pop.w {r4, r5, r6, r7, r8, lr}
6a1fa movs r1, #1
6a1fc b.w #0x10099ec8
6a200 push {r4, r5, r6, r7, lr}
6a202 movs r6, #0
6a204 mov r4, r6
6a206 b #0x1006a256
6a208 add.w r5, r4, r4, lsl #1
6a20c ldr.w r7, [r2, r5, lsl #2]
6a210 tst r7, r1
6a212 beq #0x1006a254
6a214 add.w r5, r2, r5, lsl #2
6a218 ldrb.w ip, [r5, #8]
6a21c ldr r7, [r5, #4]
6a21e ldr.w r5, [r0, #0xf0]
6a222 cmp.w ip, #0
6a226 beq #0x1006a23c
6a228 cmp.w ip, #1
6a22c beq #0x1006a24c
6a22e cmp.w ip, #2
6a232 beq #0x1006a242
6a234 cmp.w ip, #3
6a238 bne #0x1006a24c
6a23a b #0x1006a248
6a23c ldr.w r5, [r0, #0xec]
6a240 b #0x1006a24c
6a242 ldr.w r5, [r0, #0xf4]
6a246 b #0x1006a24c
6a248 ldr.w r5, [r0, #0xf8]
6a24c tst r7, r5
6a24e beq #0x1006a254
6a250 movs r6, #1
6a252 b #0x1006a25a
6a254 adds r4, r4, #1
6a256 cmp r4, r3
6a258 blo #0x1006a208
6a25a mov r0, r6
6a25c pop {r4, r5, r6, r7, pc}
6a25e push.w {r4, r5, r6, r7, r8, sb, sl, lr}
6a262 sub sp, #0x18
6a264 mov r4, r0
6a266 mov sl, r1
6a268 mov r0, r1
6a26a bl #0x10091094
6a26e mov r0, sl
6a270 bl #0x1009a9e2
6a274 add r1, sp, #0x10
6a276 mov r2, sp
6a278 mov r0, r4
6a27a bl #0x1006a944
6a27e ldr r0, [sp, #0x10]
6a280 cmp r0, #0
6a282 beq #0x1006a372
6a284 ldr r6, [pc, #0x354] ; 0xc0200
6a286 mov r0, sl
6a288 bl #0x1015c78a
6a28c mov r8, r0
6a28e mov r0, sl
6a290 bl #0x1015c78e
6a294 mov r7, r0
6a296 mov r0, sl
6a298 bl #0x1015c792
6a29c mov sb, r0
6a29e mov r0, sl
6a2a0 bl #0x1015c7ae
6a2a4 ands r0, r6
6a2a6 orr.w r5, r0, r8
6a2aa mov r0, sl
6a2ac bl #0x1015c7b2
6a2b0 mov r0, sl
6a2b2 bl #0x1015c7b6
6a2b6 and r6, r0, #0x20000
6a2ba ldr r2, [pc, #0x324] ; 0x1064644c
6a2bc movs r3, #7
6a2be mov r1, r5
6a2c0 orr.w r6, r6, sb
6a2c4 mov r0, r4
6a2c6 bl #0x1006a200
6a2ca cbz r0, #0x1006a2d6
6a2cc ldr.w r0, [r4, #0xfc]
6a2d0 orrs r0, r5
6a2d2 str.w r0, [r4, #0xfc]
6a2d6 ldr r2, [pc, #0x308] ; 0x1064644c
6a2d8 movs r3, #7
6a2da mov r1, r7
6a2dc mov r0, r4
6a2de adds r2, #0x54
6a2e0 bl #0x1006a200
6a2e4 cbz r0, #0x1006a2f0
6a2e6 ldr.w r0, [r4, #0x100]
6a2ea orrs r0, r7
6a2ec str.w r0, [r4, #0x100]
6a2f0 ldr r2, [pc, #0x2ec] ; 0x1064644c
6a2f2 movs r3, #0xd
6a2f4 mov r1, r6
6a2f6 mov r0, r4
6a2f8 adds r2, #0xa8
6a2fa bl #0x1006a200
6a2fe cbz r0, #0x1006a30a
6a300 ldr.w r0, [r4, #0x104]
6a304 orrs r0, r6
6a306 str.w r0, [r4, #0x104]
6a30a ldr r0, [sp, #4]
6a30c lsls r0, r0, #0x15
6a30e bpl #0x1006a31a
6a310 mov r0, sl
6a312 bl #0x1015c7ca
6a316 str.w r0, [r4, #0x108]
6a31a movs r5, #1
6a31c ldr.w r0, [r4, #0xfc]
6a320 lsls r1, r0, #0x16
6a322 bpl #0x1006a39a
6a324 movw r0, #0x1802
6a328 bl #0x1015ca96
6a32c mov r6, r0
6a32e bl #0x1015cbec
6a332 cbz r0, #0x1006a338
6a334 cmp r6, #0
6a336 beq #0x1006a3d2
6a338 ldr r0, [r4]
6a33a movs r6, #0
6a33c ldr.w r1, [r0, #0xa0]
6a340 blx r1
6a342 cbz r0, #0x1006a374
6a344 ldr r0, [r4]
6a346 ldr.w r0, [r0, #0x308]
6a34a cmp r0, #0
6a34c bne #0x1006a3d2
6a34e movs r1, #1
6a350 movs r0, #0x1a
6a352 bl #0x100915cc
6a356 ldr r0, [r4]
6a358 mov r2, r6
6a35a ldr.w r1, [r0, #0x308]
6a35e orr r1, r1, #4
6a362 str.w r1, [r0, #0x308]
6a366 strb.w r6, [r4, #0x11c]
6a36a str.w r5, [r4, #0x120]
6a36e ldr r0, [r4]
6a370 b #0x1006a3cc
6a372 b #0x1006a3d2
6a374 ldr r1, [r4]
6a376 movs r0, #1
6a378 ldrb.w r1, [r1, #0x308]
6a37c lsls r1, r1, #0x1d
6a37e bmi #0x1006a3d2
6a380 strb.w r0, [r4, #0x11c]
6a384 movs r1, #6
6a386 str.w r5, [r4, #0x120]
6a38a mov r2, r5
6a38c ldr r0, [r4]
6a38e bl #0x10099ec8
6a392 movs r2, #0
6a394 ldr r0, [r4]
6a396 movs r1, #4
6a398 b #0x1006a3ce
6a39a cbnz r0, #0x1006a3b0
6a39c ldr.w r0, [r4, #0x100]
6a3a0 cbnz r0, #0x1006a3b0
6a3a2 ldr.w r0, [r4, #0x104]
6a3a6 cbnz r0, #0x1006a3b0
6a3a8 ldr.w r0, [r4, #0x108]
6a3ac cmp r0, #0
6a3ae beq #0x1006a3d2
6a3b0 ldr r0, [r4]
6a3b2 ldr.w r1, [r0, #0x308]
6a3b6 cmp r1, #0
6a3b8 bne #0x1006a3d2
6a3ba movs r1, #4
6a3bc str.w r1, [r0, #0x308]
6a3c0 strb.w r1, [r4, #0x11c]
6a3c4 mov r2, r1
6a3c6 str.w r5, [r4, #0x120]
6a3ca ldr r0, [r4]
6a3cc movs r1, #6
6a3ce bl #0x10099ec8
6a3d2 add sp, #0x18
6a3d4 pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
6a3d8 push {r4, r5, lr}
6a3da sub sp, #0x14
6a3dc mov r4, r0
6a3de add r1, sp, #0x10
6a3e0 mov r2, sp
6a3e2 bl #0x1006a944
6a3e6 ldr r0, [sp, #0x10]
6a3e8 movs r5, #0
6a3ea cbz r0, #0x1006a438
6a3ec ldr r0, [sp]
6a3ee lsls r0, r0, #0x16
6a3f0 bpl #0x1006a3fe
6a3f2 ldr.w r0, [r4, #0x118]
6a3f6 orr r1, r0, #0x200
6a3fa str.w r1, [r4, #0x118]
6a3fe ldr r0, [r4]
6a400 ldr.w r1, [r0, #0x308]
6a404 cbnz r1, #0x1006a438
6a406 ldr.w r1, [r0, #0xa0]
6a40a blx r1
6a40c cmp r0, #1
6a40e bne #0x1006a438
6a410 ldr.w r0, [r4, #0x118]
6a414 cbz r0, #0x1006a438
6a416 ldr r0, [r4]
6a418 movs r1, #4
6a41a ldr.w r2, [r0, #0x308]
6a41e orr r2, r2, #4
6a422 str.w r2, [r0, #0x308]
6a426 strb.w r1, [r4, #0x11c]
6a42a mov r2, r1
6a42c str.w r5, [r4, #0x120]
6a430 movs r1, #6
6a432 ldr r0, [r4]
6a434 bl #0x10099ec8
6a438 ldrb.w r0, [r4, #0xe4]
6a43c cmp r0, #1
6a43e bne #0x1006a444
6a440 str.w r5, [r4, #0x118]
6a444 add sp, #0x14
6a446 pop {r4, r5, pc}
6a448 push {r4, r5, r6, r7, lr}
6a44a mov r5, r0
6a44c movs r0, #0
6a44e mov r3, r0
6a450 b #0x1006a492
6a452 add.w r7, r3, r3, lsl #1
6a456 movs r4, #0
6a458 add.w r6, r1, r7, lsl #2
6a45c ldrb.w ip, [r6, #8]
6a460 cmp.w ip, #1
6a464 beq #0x1006a474
6a466 cmp.w ip, #2
6a46a beq #0x1006a47a
6a46c cmp.w ip, #3
6a470 bne #0x1006a484
6a472 b #0x1006a480
6a474 ldr.w r4, [r5, #0xf0]
6a478 b #0x1006a484
6a47a ldr.w r4, [r5, #0xf4]
6a47e b #0x1006a484
6a480 ldr.w r4, [r5, #0xf8]
6a484 ldr r6, [r6, #4]
6a486 tst r6, r4
6a488 beq #0x1006a490
6a48a ldr.w r4, [r1, r7, lsl #2]
6a48e orrs r0, r4
6a490 adds r3, r3, #1
6a492 cmp r3, r2
6a494 blo #0x1006a452
6a496 pop {r4, r5, r6, r7, pc}
6a498 push {r0, r1, r2, r3, r4, lr}
6a49a mov r4, r0
6a49c mov r2, r1
6a49e movs r0, #0
6a4a0 movs r1, #1
6a4a2 str r0, [sp]
6a4a4 str r0, [sp, #4]
6a4a6 str r0, [sp, #8]
6a4a8 str r0, [sp, #0xc]
6a4aa mov r0, r4
6a4ac bl #0x1006a956
6a4b0 ldr r1, [pc, #0x12c] ; 0x1064644c
6a4b2 movs r2, #7
6a4b4 mov r0, r4
6a4b6 bl #0x1006a448
6a4ba ldr r1, [pc, #0x124] ; 0x1064644c
6a4bc movs r2, #7
6a4be str r0, [sp]
6a4c0 mov r0, r4
6a4c2 adds r1, #0x54
6a4c4 bl #0x1006a448
6a4c8 ldr r1, [pc, #0x114] ; 0x1064644c
6a4ca movs r2, #0xd
6a4cc str r0, [sp, #4]
6a4ce mov r0, r4
6a4d0 adds r1, #0xa8
6a4d2 bl #0x1006a448
6a4d6 str r0, [sp, #8]
6a4d8 mov r1, sp
6a4da ldr r0, [sp]
6a4dc orr r0, r0, #0xc0000
6a4e0 str r0, [sp]
6a4e2 ldr r0, [sp, #8]
6a4e4 orr r0, r0, #0x20000
6a4e8 str r0, [sp, #8]
6a4ea movs r0, #1
6a4ec bl #0x100910f4
6a4f0 ldrh.w r0, [r4, #0xfc]
6a4f4 lsls r0, r0, #0x16
6a4f6 bpl #0x1006a508
6a4f8 ldr r0, [r4]
6a4fa ldr.w r1, [r0, #0xa4]
6a4fe blx r1
6a500 mov r1, r0
6a502 mov r0, r4
6a504 bl #0x1006a25e
6a508 ldr r0, [pc, #0xcc] ; 0xc181b6ac
6a50a ldr r0, [r0]
6a50c cmp r0, #0
6a50e beq #0x1006a520
6a510 ldr.w r0, [r4, #0x120]
6a514 cmp r0, #0
6a516 bne #0x1006a520
6a518 movs r1, #1
6a51a mov r0, r4
6a51c bl #0x1006a3d8
6a520 pop {r0, r1, r2, r3, r4, pc}
6a522 push {r4, r5, r6, lr}
6a524 movs r0, #0
6a526 ldr r6, [sp, #0x10]
6a528 b #0x1006a54e
6a52a add.w r4, r0, r0, lsl #1
6a52e ldr.w r5, [r3, r4, lsl #2]
6a532 tst r5, r2
6a534 beq #0x1006a54c
6a536 add.w r4, r3, r4, lsl #2
6a53a ldrb r5, [r4, #8]
6a53c ldr r4, [r4, #4]
6a53e cmp r5, #1
6a540 beq #0x1006a554
6a542 cmp r5, #2
6a544 beq #0x1006a55c
6a546 ldr r5, [r1, #0xc]
6a548 orrs r5, r4
6a54a str r5, [r1, #0xc]
6a54c adds r0, r0, #1
6a54e cmp r0, r6
6a550 blo #0x1006a52a
6a552 pop {r4, r5, r6, pc}
6a554 ldr r5, [r1, #4]
6a556 orrs r5, r4
6a558 str r5, [r1, #4]
6a55a b #0x1006a54c
6a55c ldr r5, [r1, #8]
6a55e orrs r5, r4
6a560 str r5, [r1, #8]
6a562 b #0x1006a54c
6a564 push {r4, r5, r6, r7, lr}
6a566 sub sp, #0x14
6a568 mov r4, r0
6a56a movs r5, #0
6a56c mov r6, r1
6a56e str r5, [sp, #4]
6a570 str r5, [sp, #8]
6a572 str r5, [sp, #0xc]
6a574 str r5, [sp, #0x10]
6a576 ldr r0, [r0]
6a578 ldrb.w r0, [r0, #0x308]
6a57c lsls r0, r0, #0x1f
6a57e beq #0x1006a58a
6a580 add r7, sp, #4
6a582 mov r3, r5
6a584 ldm.w r7, {r0, r1, r2}
6a588 b #0x1006a5fa
6a58a movs r7, #7
6a58c str r7, [sp]
6a58e ldr r3, [pc, #0x50] ; 0x1064644c
6a590 add r1, sp, #4
6a592 ldr.w r2, [r4, #0xfc]
6a596 mov r0, r4
6a598 bl #0x1006a522
6a59c ldr r3, [pc, #0x40] ; 0x1064644c
6a59e add r1, sp, #4
6a5a0 str r7, [sp]
6a5a2 mov r0, r4
6a5a4 ldr.w r2, [r4, #0x100]
6a5a8 adds r3, #0x54
6a5aa bl #0x1006a522
6a5ae ldr r3, [pc, #0x30] ; 0x1064644c
6a5b0 movs r0, #0xd
6a5b2 str r0, [sp]
6a5b4 add r1, sp, #4
6a5b6 ldr.w r2, [r4, #0x104]
6a5ba adds r3, #0xa8
6a5bc mov r0, r4
6a5be bl #0x1006a522
6a5c2 ldr.w r1, [r4, #0x108]
6a5c6 ldr r0, [sp, #8]
6a5c8 cbz r1, #0x1006a5ce
6a5ca movw r1, #0x400
6a5ce orrs r0, r1
6a5d0 str r0, [sp, #8]
6a5d2 ldr r0, [sp, #4]
6a5d4 b #0x1006a5e4
6a5d6 movs r0, r0
6a5d8 .byte 0xac, 0xb6
6a5da stm r1!, {r0, r7}
6a5dc lsls r0, r0, #8
6a5de movs r4, r1
6a5e0 str r4, [r1, #0x44]
6a5e2 asrs r4, r4, #1
6a5e4 ldr.w r3, [r4, #0x10c]
6a5e8 add r7, sp, #8
6a5ea ldrd r1, r2, [r4, #0x114]
6a5ee orrs r0, r3
6a5f0 orrs r0, r1
6a5f2 orrs r0, r2
6a5f4 str r0, [sp, #4]
6a5f6 ldm.w r7, {r1, r2, r3}
6a5fa stm.w r6, {r0, r1, r2, r3}
6a5fe movs r2, #0
6a600 mov r0, r4
6a602 mov r1, r2
6a604 bl #0x1006a956
6a608 str.w r5, [r4, #0xfc]
6a60c str.w r5, [r4, #0x100]
6a610 str.w r5, [r4, #0x104]
6a614 str.w r5, [r4, #0x108]
6a618 str.w r5, [r4, #0x10c]
6a61c str.w r5, [r4, #0x114]
6a620 str.w r5, [r4, #0x118]
6a624 add sp, #0x14
6a626 pop {r4, r5, r6, r7, pc}
6a628 push {r4, lr}
6a62a ldr r0, [r0]
6a62c movs r2, #0
6a62e movs r1, #5
6a630 bl #0x10099ec8
6a634 movs r0, #1
6a636 pop {r4, pc}
6a638 push {r4, r5, r6, lr}
6a63a mov r5, r1
6a63c mov r4, r0
6a63e bl #0x1009a000
6a642 cmp r5, #2
6a644 bne #0x1006a67c
6a646 movs r0, #0
6a648 str.w r0, [r4, #0x124]
6a64c ldrb.w r2, [r4, #0x11c]
6a650 movs r1, #7
6a652 ldr r0, [r4]
6a654 bl #0x10099ec8
6a658 bl #0x1009112a
6a65c ldr.w r0, [r4, #0x120]
6a660 cbnz r0, #0x1006a66e
6a662 ldr r0, [r4]
6a664 ldr.w r1, [r0, #0xa4]
6a668 blx r1
6a66a bl #0x10091094
6a66e ldr r0, [r4]
6a670 ldr.w r1, [r0, #0x308]
6a674 bic r1, r1, #4
6a678 str.w r1, [r0, #0x308]
6a67c pop {r4, r5, r6, pc}
6a67e push {r4, r5, r6, lr}
6a680 mov r5, r0
6a682 ldrh r0, [r1]
6a684 mov r4, r1
6a686 cmp r0, #0x20
6a688 beq #0x1006a698
6a68a ldr r0, [r5]
6a68c ldr.w r1, [r0, #0xa8]
6a690 blx r1
6a692 cmp r0, #2
6a694 beq #0x1006a6a2
6a696 mov r1, r4
6a698 mov r0, r5
6a69a pop.w {r4, r5, r6, lr}
6a69e b.w #0x1009a0bc
6a6a2 pop {r4, r5, r6, pc}
6a6a4 push {r4, r5, r6, lr}
6a6a6 mov r5, r0
6a6a8 ldrh r0, [r1]
6a6aa mov r4, r1
6a6ac cmp r0, #0x20
6a6ae beq #0x1006a6c2
6a6b0 ldr r0, [r5]
6a6b2 ldr.w r1, [r0, #0xa8]
6a6b6 blx r1
6a6b8 cmp r0, #2
6a6ba beq #0x1006a6cc
6a6bc cmp r0, #4
6a6be beq #0x1006a6cc
6a6c0 mov r1, r4
6a6c2 mov r0, r5
6a6c4 pop.w {r4, r5, r6, lr}
6a6c8 b.w #0x1009a114
6a6cc pop {r4, r5, r6, pc}
6a6ce push {r4, r5, r6, lr}
6a6d0 mov r4, r0
6a6d2 ldrb.w r0, [r0, #0xe4]
6a6d6 mov r5, r1
6a6d8 cbnz r0, #0x1006a734
6a6da movw r0, #0x115c
6a6de bl #0x1015ca96
6a6e2 uxtb r0, r0
6a6e4 cmp r0, #1
6a6e6 bne #0x1006a734
6a6e8 cbz r5, #0x1006a6f0
6a6ea cmp r5, #1
6a6ec bne #0x1006a706
6a6ee b #0x1006a6fa
6a6f0 ldr.w r0, [r4, #0x124]
6a6f4 orr r1, r0, #1
6a6f8 b #0x1006a702
6a6fa ldr.w r0, [r4, #0x124]
6a6fe orr r1, r0, #2
6a702 str.w r1, [r4, #0x124]
6a706 ldr r0, [r4]
6a708 ldr.w r0, [r0, #0xbc]
6a70c blx r0
6a70e ldr.w r1, [r4, #0x124]
6a712 and.w r6, r0, r1
6a716 ldr r0, [r4]
6a718 ldr.w r0, [r0, #0xbc]
6a71c blx r0
6a71e cmp r6, r0
6a720 bne #0x1006a734
6a722 ldr r0, [r4]
6a724 ldr.w r0, [r0, #0xc0]
6a728 blx r0
6a72a movs r2, #1
6a72c mov r1, r0
6a72e mov r0, r2
6a730 bl #0x1015c9a2
6a734 cbz r5, #0x1006a744
6a736 cmp r5, #1
6a738 bne #0x1006a748
6a73a movs r0, #2
6a73c pop.w {r4, r5, r6, lr}
6a740 b.w #0x1015cb4e
6a744 movs r0, #1
6a746 b #0x1006a73c
6a748 pop {r4, r5, r6, pc}
6a74a push {r4, r5, lr}
6a74c sub sp, #0x14
6a74e mov r5, r1
6a750 add r1, sp, #0x10
6a752 mov r4, r0
6a754 mov r2, sp
6a756 bl #0x1006a944
6a75a ldr r0, [sp, #0x10]
6a75c cmp r0, #0
6a75e beq #0x1006a7ce
6a760 ldr r0, [sp]
6a762 lsls r0, r0, #0x1f
6a764 beq #0x1006a778
6a766 cbz r5, #0x1006a76c
6a768 cmp r5, #1
6a76a bne #0x1006a778
6a76c ldr.w r0, [r4, #0x10c]
6a770 orr r1, r0, #1
6a774 str.w r1, [r4, #0x10c]
6a778 ldr r0, [sp]
6a77a lsls r0, r0, #0x1e
6a77c bpl #0x1006a79a
6a77e cmp r5, #2
6a780 bne #0x1006a79a
6a782 ldr.w r0, [r4, #0x10c]
6a786 orr r1, r0, #2
6a78a str.w r1, [r4, #0x10c]
6a78e movs r0, #1
6a790 bl #0x10090eb0
6a794 movs r0, #2
6a796 bl #0x1015c85e
6a79a ldr r0, [r4]
6a79c ldr.w r1, [r0, #0x308]
6a7a0 cmp r1, #0
6a7a2 bne #0x1006a7ce
6a7a4 ldr.w r1, [r4, #0x10c]
6a7a8 cmp r1, #0
6a7aa beq #0x1006a7ce
6a7ac lsls r1, r1, #0x1f
6a7ae mov.w r2, #4
6a7b2 beq #0x1006a7b6
6a7b4 movs r2, #2
6a7b6 movs r3, #4
6a7b8 str.w r3, [r0, #0x308]
6a7bc strb.w r2, [r4, #0x11c]
6a7c0 movs r1, #0
6a7c2 str.w r1, [r4, #0x120]
6a7c6 movs r1, #6
6a7c8 ldr r0, [r4]
6a7ca bl #0x10099ec8
6a7ce b #0x1006a444
6a7d0 push {r4, lr}
6a7d2 sub sp, #0x18
6a7d4 mov r4, r0
6a7d6 add r1, sp, #0x10
6a7d8 mov r2, sp
6a7da bl #0x1006a944
6a7de ldr r0, [sp, #0x10]
6a7e0 cmp r0, #0
6a7e2 beq #0x1006a834
6a7e4 ldr r0, [sp]
6a7e6 lsls r0, r0, #0x1d
6a7e8 bpl #0x1006a7f6
6a7ea ldr.w r0, [r4, #0x110]
6a7ee orr r1, r0, #4
6a7f2 str.w r1, [r4, #0x110]
6a7f6 ldr r0, [r4]
6a7f8 ldr.w r1, [r0, #0x308]
6a7fc cmp r1, #0
6a7fe bne #0x1006a834
6a800 ldr.w r1, [r0, #0xa0]
6a804 blx r1
6a806 cmp r0, #1
6a808 bne #0x1006a834
6a80a ldr.w r0, [r4, #0x110]
6a80e cmp r0, #0
6a810 beq #0x1006a834
6a812 ldr r0, [r4]
6a814 movs r2, #4
6a816 movs r1, #0
6a818 ldr.w r3, [r0, #0x308]
6a81c orr r3, r3, #4
6a820 str.w r3, [r0, #0x308]
6a824 strb.w r2, [r4, #0x11c]
6a828 str.w r1, [r4, #0x120]
6a82c movs r1, #6
6a82e ldr r0, [r4]
6a830 bl #0x10099ec8
6a834 add sp, #0x18
6a836 pop {r4, pc}
6a838 push {r4, r5, lr}
6a83a sub sp, #0x14
6a83c mov r5, r1
6a83e add r1, sp, #0x10
6a840 mov r4, r0
6a842 mov r2, sp
6a844 bl #0x1006a944
6a848 ldr r0, [sp, #0x10]
6a84a cmp r0, #0
6a84c beq #0x1006a8b6
6a84e ldr r0, [sp]
6a850 lsls r0, r0, #0x18
6a852 bpl #0x1006a862
6a854 cbnz r5, #0x1006a862
6a856 ldr.w r0, [r4, #0x114]
6a85a orr r1, r0, #0x80
6a85e str.w r1, [r4, #0x114]
6a862 ldr r0, [sp]
6a864 lsls r0, r0, #0x17
6a866 bpl #0x1006a878
6a868 cmp r5, #1
6a86a bne #0x1006a878
6a86c ldr.w r0, [r4, #0x114]
6a870 orr r1, r0, #0x100
6a874 str.w r1, [r4, #0x114]
6a878 ldr r0, [r4]
6a87a ldr.w r1, [r0, #0x308]
6a87e cmp r1, #0
6a880 bne #0x1006a8b6
6a882 ldr.w r1, [r0, #0xa0]
6a886 blx r1
6a888 cmp r0, #1
6a88a bne #0x1006a8b6
6a88c ldr.w r0, [r4, #0x114]
6a890 cmp r0, #0
6a892 beq #0x1006a8b6
6a894 ldr r0, [r4]
6a896 movs r2, #4
6a898 movs r1, #0
6a89a ldr.w r3, [r0, #0x308]
6a89e orr r3, r3, #4
6a8a2 str.w r3, [r0, #0x308]
6a8a6 strb.w r2, [r4, #0x11c]
6a8aa str.w r1, [r4, #0x120]
6a8ae movs r1, #6
6a8b0 ldr r0, [r4]
6a8b2 bl #0x10099ec8
6a8b6 b #0x1006a444
6a8b8 push {r4, r5, lr}
6a8ba cmp r1, #1
6a8bc mov r4, r0
6a8be sub sp, #0x14
6a8c0 mov.w r5, #1
6a8c4 bne #0x1006a908
6a8c6 add r1, sp, #0x10
6a8c8 mov r2, sp
6a8ca bl #0x1006a944
6a8ce ldr r0, [sp, #0x10]
6a8d0 cbz r0, #0x1006a908
6a8d2 ldr r0, [r4]
6a8d4 ldr.w r1, [r0, #0x308]
6a8d8 cbnz r1, #0x1006a908
6a8da ldr.w r1, [r0, #0xa0]
6a8de blx r1
6a8e0 cmp r0, #1
6a8e2 bne #0x1006a908
6a8e4 ldr r0, [r4]
6a8e6 movs r2, #4
6a8e8 movs r1, #0
6a8ea ldr.w r3, [r0, #0x308]
6a8ee orr r3, r3, #4
6a8f2 str.w r3, [r0, #0x308]
6a8f6 strb.w r2, [r4, #0x11c]
6a8fa str.w r1, [r4, #0x120]
6a8fe movs r1, #6