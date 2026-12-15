100d7900 bne #0x100d78d4
100d7902 ldr r0, [r4, #0x2c]
100d7904 cbnz r0, #0x100d7910
100d7906 ldr r0, [r4, #0xc]
100d7908 ldr r1, [r0]
100d790a bic r1, r1, #0x10
100d790e str r1, [r0]
100d7910 ldr r0, [r4, #0xc]
100d7912 ldr r1, [r0, #0x28]
100d7914 orr r1, r1, #2
100d7918 str r1, [r0, #0x28]
100d791a b #0x100d78d4
100d791c ldr r1, [r4, #0x2c]
100d791e cmp r1, #0
100d7920 bne #0x100d78d4
100d7922 ldr r1, [r0]
100d7924 bic r1, r1, #0x10
100d7928 str r1, [r0]
100d792a b #0x100d78d4
100d792c lsls r0, r5, #0x1f
100d792e beq #0x100d7974
100d7930 ldr r1, [r4, #0xc]
100d7932 ldrb r3, [r4, #0x14]
100d7934 ldr r0, [r1]
100d7936 cmp r3, #1
100d7938 beq #0x100d7948
100d793a ldr r3, [r4, #0x1c]
100d793c cmp r3, #0
100d793e bne #0x100d7974
100d7940 str r2, [r1, #0x28]
100d7942 ldr r1, [r4, #0x2c]
100d7944 cbz r1, #0x100d796a
100d7946 b #0x100d7958
100d7948 bic r0, r0, #0x10
100d794c str r2, [r1, #0x28]
100d794e ldr r1, [r4, #0xc]
100d7950 str r0, [r1]
100d7952 mov r0, r4
100d7954 bl #0x100d784e
100d7958 ldr r2, [r4, #0x28]
100d795a cmp r2, #0
100d795c beq #0x100d7974
100d795e ldr r0, [r4, #0x20]
100d7960 mov r1, r5
100d7962 add r0, r6
100d7964 pop.w {r4, r5, r6, lr}
100d7968 bx r2
100d796a ldr r1, [r4, #0xc]
100d796c bic r0, r0, #0x10
100d7970 str r0, [r1]
100d7972 b #0x100d7958
100d7974 pop {r4, r5, r6, pc}
100d7976 ldr r0, [pc, #0x14] ; 0xc180591c
100d7978 b #0x100d78b6
100d797a ldr r0, [pc, #0x10] ; 0xc180591c
100d797c adds r0, #0x30
100d797e b #0x100d78b6
100d7980 ldr r0, [pc, #8] ; 0xc180591c
100d7982 adds r0, #0x60
100d7984 b #0x100d78b6
100d7986 ldr r0, [pc, #4] ; 0xc180591c
100d7988 adds r0, #0x90
100d798a b #0x100d78b6
100d798c ldr r4, [r3, r4]
100d798e stm r1!, {r7}
100d7990 movs r4, r3
100d7992 movs r1, r0
100d7994 lsrs r3, r5, #0x1c
100d7996 asrs r3, r1
100d7998 push {r4, lr}
100d799a movs r4, #0
100d799c bl #0x100d86f6
100d79a0 mov r2, r0
100d79a2 ldr r0, [pc, #0x3dc] ; 0x2c080110
100d79a4 adds r1, r2, r0
100d79a6 ldr r0, [r1]
100d79a8 ldr r3, [pc, #0x3d4] ; 0x2c080110
100d79aa subs r3, #8
100d79ac ldr r2, [r2, r3]
100d79ae lsls r3, r2, #0x17
100d79b0 bpl #0x100d79b4
100d79b2 movs r4, #1
100d79b4 lsls r2, r2, #0x16
100d79b6 bpl #0x100d79bc
100d79b8 orr r4, r4, #8
100d79bc lsls r2, r0, #7
100d79be bpl #0x100d79c4
100d79c0 orr r4, r4, #2
100d79c4 lsls r2, r0, #0xf
100d79c6 bpl #0x100d79d2
100d79c8 orr r4, r4, #4
100d79cc bic r0, r0, #0x10000
100d79d0 b #0x100d79d6
100d79d2 orr r0, r0, #0x10000
100d79d6 lsls r2, r0, #6
100d79d8 bpl #0x100d79de
100d79da orr r4, r4, #0x10
100d79de lsls r2, r0, #0xe
100d79e0 bpl #0x100d79ec
100d79e2 orr r4, r4, #0x20
100d79e6 bic r0, r0, #0x20000
100d79ea b #0x100d79f0
100d79ec orr r0, r0, #0x20000
100d79f0 str r0, [r1]
100d79f2 mov r0, r4
100d79f4 pop {r4, pc}
100d79f6 movs r0, #1
100d79f8 push {r4, lr}
100d79fa bl #0x100d7998
100d79fe mov r1, r0
100d7a00 ldr r0, [pc, #0x380] ; 0xc1805a4c
100d7a02 ldr r2, [r0, #0x18]
100d7a04 cmp r2, #0
100d7a06 beq #0x100d7a14
100d7a08 cmp r1, #0
100d7a0a beq #0x100d7a14
100d7a0c pop.w {r4, lr}
100d7a10 ldr r0, [pc, #0x374] ; 0x410b1500
100d7a12 bx r2
100d7a14 pop {r4, pc}
100d7a16 movs r0, #0
100d7a18 push {r4, lr}
100d7a1a bl #0x100d7998
100d7a1e mov r1, r0
100d7a20 ldr r0, [pc, #0x360] ; 0xc1805a4c
100d7a22 subs r0, #0x34
100d7a24 ldr r2, [r0, #0x18]
100d7a26 cmp r2, #0
100d7a28 beq #0x100d7a38
100d7a2a cmp r1, #0
100d7a2c beq #0x100d7a38
100d7a2e ldr r0, [pc, #0x358] ; 0x410b1500
100d7a30 pop.w {r4, lr}
100d7a34 subs r0, #0xff
100d7a36 bx r2
100d7a38 pop {r4, pc}
100d7a3a ldr r1, [pc, #0x348] ; 0xc1805a4c
100d7a3c movw r0, #0x108
100d7a40 push {r4, lr}
100d7a42 subs r1, #0x34
100d7a44 bl #0x101bbf9e
100d7a48 ldr r1, [pc, #0x338] ; 0xc1805a4c
100d7a4a movw r0, #0x109
100d7a4e bl #0x101bbf9e
100d7a52 ldr r1, [pc, #0x338] ; 0x100d7a17
100d7a54 movs r0, #0xa7
100d7a56 bl #0x101aeea6
100d7a5a pop.w {r4, lr}
100d7a5e ldr r1, [pc, #0x330] ; 0x100d79f7
100d7a60 movs r0, #0xa8
100d7a62 b.w #0x101aeea6
100d7a66 bx lr
100d7a68 ldr r0, [pc, #0x318] ; 0xc1805a4c
100d7a6a subs r0, #0x70
100d7a6c ldr r1, [r0, #0x18]
100d7a6e bic r1, r1, #2
100d7a72 str r1, [r0, #0x18]
100d7a74 bx lr
100d7a76 ldr r0, [pc, #0x30c] ; 0xc1805a4c
100d7a78 subs r0, #0x70
100d7a7a ldr r1, [r0, #0x18]
100d7a7c bic r1, r1, #1
100d7a80 str r1, [r0, #0x18]
100d7a82 bx lr
100d7a84 ldr r0, [pc, #0x30c] ; 0x2c080000
100d7a86 movs r1, #0
100d7a88 push {r4, lr}
100d7a8a ldr r2, [r0]
100d7a8c lsls r2, r2, #0x1f
100d7a8e beq #0x100d7a98
100d7a90 ldr r2, [r0]
100d7a92 bic r2, r2, #1
100d7a96 str r2, [r0]
100d7a98 ldr r2, [r0]
100d7a9a lsls r2, r2, #0x1e
100d7a9c bpl #0x100d7aa6
100d7a9e ldr r2, [r0]
100d7aa0 bic r2, r2, #2
100d7aa4 str r2, [r0]
100d7aa6 ldr r0, [pc, #0x2dc] ; 0xc1805a4c
100d7aa8 subs r0, #0x54
100d7aaa add.w r2, r0, #8
100d7aae add.w r3, r0, #0x10
100d7ab2 str r1, [r0]
100d7ab4 str r1, [r0, #4]
100d7ab6 str r1, [r2]
100d7ab8 str r1, [r2, #4]
100d7aba str r1, [r3]
100d7abc str r1, [r3, #4]
100d7abe bl #0x100d7a76
100d7ac2 bl #0x100d7a68
100d7ac6 mov.w r4, #-1
100d7aca movs r0, #0xa7
100d7acc mov r1, r4
100d7ace bl #0x101ab994
100d7ad2 mov r1, r4
100d7ad4 pop.w {r4, lr}
100d7ad8 movs r0, #0xa8
100d7ada b.w #0x101ab994
100d7ade push.w {r4, r5, r6, r7, r8, lr}
100d7ae2 ldrb r2, [r0, #4]
100d7ae4 movs r7, #1
100d7ae6 ldrh r0, [r1]
100d7ae8 mov r5, r1
100d7aea ldr r4, [pc, #0x298] ; 0xc1805a4c
100d7aec sub.w r1, r0, #0x132
100d7af0 subs r4, #0x70
100d7af2 cbz r2, #0x100d7b30
100d7af4 cmp r1, #7
100d7af6 add.w r6, r4, #0x2c
100d7afa bhi #0x100d7b16
100d7afc bl #0x101bbfb4
100d7b00 str r0, [r4, #0x10]
100d7b02 str r7, [r6]
100d7b04 ldrh r0, [r5, #2]
100d7b06 sub.w r1, r0, #0x132
100d7b0a cmp r1, #7
100d7b0c bhi #0x100d7b1a
100d7b0e bl #0x101bbfb4
100d7b12 str r0, [r4, #0x14]
100d7b14 str r7, [r6, #4]
100d7b16 ldr r0, [r6]
100d7b18 cbz r0, #0x100d7b2a
100d7b1a ldr r0, [r4, #0x10]
100d7b1c bl #0x10069a16
100d7b20 ldr r0, [r6, #4]
100d7b22 cbz r0, #0x100d7b2a
100d7b24 ldr r0, [r4, #0x14]
100d7b26 bl #0x10069a16
100d7b2a movs r0, #0
100d7b2c pop.w {r4, r5, r6, r7, r8, pc}
100d7b30 ldr.w r8, [pc, #0x250] ; 0xc1805a4c
100d7b34 cmp r1, #7
100d7b36 sub.w r8, r8, #0x54
100d7b3a bhi #0x100d7b5a
100d7b3c bl #0x101bbfb4
100d7b40 str r0, [r4]
100d7b42 mov r6, r8
100d7b44 str.w r7, [r8]
100d7b48 ldrh r0, [r5, #2]
100d7b4a sub.w r1, r0, #0x132
100d7b4e cmp r1, #7
100d7b50 bhi #0x100d7b5a
100d7b52 bl #0x101bbfb4
100d7b56 str r0, [r4, #4]
100d7b58 str r7, [r6, #4]
100d7b5a ldrh r0, [r5, #4]
100d7b5c ldr r6, [pc, #0x224] ; 0xc1805a4c
100d7b5e sub.w r1, r0, #0x132
100d7b62 subs r6, #0x4c
100d7b64 cmp r1, #7
100d7b66 bhi #0x100d7b82
100d7b68 bl #0x101bbfb4
100d7b6c str r0, [r4, #8]
100d7b6e str r7, [r6]
100d7b70 ldrh r0, [r5, #6]
100d7b72 sub.w r1, r0, #0x132
100d7b76 cmp r1, #7
100d7b78 bhi #0x100d7b82
100d7b7a bl #0x101bbfb4
100d7b7e str r0, [r4, #0xc]
100d7b80 str r7, [r6, #4]
100d7b82 mov r5, r8
100d7b84 ldr.w r0, [r8]
100d7b88 cbz r0, #0x100d7b9a
100d7b8a ldr r0, [r4]
100d7b8c bl #0x10069a16
100d7b90 ldr r0, [r5, #4]
100d7b92 cbz r0, #0x100d7b9a
100d7b94 ldr r0, [r4, #4]
100d7b96 bl #0x10069a16
100d7b9a ldr r0, [r6]
100d7b9c cmp r0, #0
100d7b9e beq #0x100d7b2a
100d7ba0 ldr r0, [r4, #8]
100d7ba2 bl #0x10069a16
100d7ba6 ldr r0, [r6, #4]
100d7ba8 cmp r0, #0
100d7baa beq #0x100d7b2a
100d7bac ldr r0, [r4, #0xc]
100d7bae b #0x100d7b26
100d7bb0 push {r4, r5, r6, lr}
100d7bb2 movs r4, #0
100d7bb4 mov r5, r0
100d7bb6 ldrb r0, [r0, #4]
100d7bb8 bl #0x100d86f6
100d7bbc ldr r1, [pc, #0x1c0] ; 0x2c080110
100d7bbe adds r1, r1, #4
100d7bc0 add r1, r0
100d7bc2 ldr r0, [r1]
100d7bc4 bic r0, r0, #0x80000000
100d7bc8 str r0, [r1]
100d7bca ldrb r0, [r5, #4]
100d7bcc ldr r5, [pc, #0x1b4] ; 0xc1805a4c
100d7bce subs r5, #0x70
100d7bd0 cbz r0, #0x100d7bf2
100d7bd2 add.w r6, r5, #0x2c
100d7bd6 ldr r0, [r6]
100d7bd8 cbz r0, #0x100d7bee
100d7bda ldr r0, [r5, #0x10]
100d7bdc bl #0x10069a18
100d7be0 str r4, [r6]
100d7be2 ldr r0, [r6, #4]
100d7be4 cbz r0, #0x100d7bee
100d7be6 ldr r0, [r5, #0x14]
100d7be8 bl #0x10069a18
100d7bec str r4, [r6, #4]
100d7bee movs r0, #0
100d7bf0 pop {r4, r5, r6, pc}
100d7bf2 ldr r6, [pc, #0x190] ; 0xc1805a4c
100d7bf4 subs r6, #0x54
100d7bf6 ldr r0, [r6]
100d7bf8 cbz r0, #0x100d7c0e
100d7bfa ldr r0, [r5]
100d7bfc bl #0x10069a18
100d7c00 str r4, [r6]
100d7c02 ldr r0, [r6, #4]
100d7c04 cbz r0, #0x100d7c0e
100d7c06 ldr r0, [r5, #4]
100d7c08 bl #0x10069a18
100d7c0c str r4, [r6, #4]
100d7c0e ldr r6, [pc, #0x174] ; 0xc1805a4c
100d7c10 subs r6, #0x4c
100d7c12 ldr r0, [r6]
100d7c14 cmp r0, #0
100d7c16 beq #0x100d7bee
100d7c18 ldr r0, [r5, #8]
100d7c1a bl #0x10069a18
100d7c1e str r4, [r6]
100d7c20 ldr r0, [r6, #4]
100d7c22 cmp r0, #0
100d7c24 beq #0x100d7bee
100d7c26 ldr r0, [r5, #0xc]
100d7c28 b #0x100d7be8
100d7c2a push {r4, lr}
100d7c2c ldrb r0, [r0, #4]
100d7c2e mov r4, r1
100d7c30 bl #0x100d86f6
100d7c34 ldr r1, [pc, #0x148] ; 0x2c080110
100d7c36 adds r1, r1, #4
100d7c38 adds r2, r0, r1
100d7c3a ldr r0, [r2]
100d7c3c bfi r0, r4, #0x1f, #1
100d7c40 str r0, [r2]
100d7c42 movs r0, #0
100d7c44 pop {r4, pc}
100d7c46 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
100d7c4a ldrb r0, [r0, #4]
100d7c4c mov r4, r1
100d7c4e bl #0x100d86f6
100d7c52 ldr r1, [pc, #0x12c] ; 0x2c080110
100d7c54 subs r1, #8
100d7c56 adds r5, r0, r1
100d7c58 mov sb, r5
100d7c5a ldr.w sl, [r5]
100d7c5e adds r1, r1, #4
100d7c60 adds r2, r0, r1
100d7c62 ldr.w r8, [r2]
100d7c66 ldr r1, [pc, #0x118] ; 0x2c080110
100d7c68 adds r1, #8
100d7c6a adds r3, r0, r1
100d7c6c ldr r0, [r3]
100d7c6e ldrb r6, [r4, #2]
100d7c70 ldrb r5, [r4, #6]
100d7c72 ldrb r1, [r4, #7]
100d7c74 bfi r8, r6, #0x19, #1
100d7c78 ldrb r7, [r4, #4]
100d7c7a ldrb.w lr, [r4]
100d7c7e bfi r8, r5, #0x13, #1
100d7c82 ldrb r6, [r4, #1]
100d7c84 ldrb r5, [r4, #5]
100d7c86 bfi r0, r7, #0x11, #1
100d7c8a bfi r8, r1, #0x12, #1
100d7c8e mov r1, sl
100d7c90 ldrb.w ip, [r4, #9]
100d7c94 ldrb r7, [r4, #3]
100d7c96 bfi r1, lr, #0x1f, #1
100d7c9a ldrb r4, [r4, #8]
100d7c9c bfi r0, r5, #0, #1
100d7ca0 bfi r1, r6, #0x18, #7
100d7ca4 bfi r8, ip, #0x1b, #1
100d7ca8 bfi r0, r4, #0x18, #2
100d7cac orr r4, r8, #0x4800000
100d7cb0 bfi r1, r7, #1, #1
100d7cb4 str.w r1, [sb]
100d7cb8 str r4, [r2]
100d7cba str r0, [r3]
100d7cbc movs r0, #0
100d7cbe pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
100d7cc2 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
100d7cc6 mov r4, r1
100d7cc8 mov r5, r0
100d7cca ldrb r0, [r0, #4]
100d7ccc bl #0x100d86f6
100d7cd0 ldrb r1, [r5, #4]
100d7cd2 cbnz r1, #0x100d7d40
100d7cd4 ldr r1, [pc, #0xa8] ; 0x2c080110
100d7cd6 subs r1, #8
100d7cd8 add r1, r0
100d7cda mov sb, r1
100d7cdc ldr.w r8, [r1]
100d7ce0 ldr r1, [pc, #0x9c] ; 0x2c080110
100d7ce2 subs r1, r1, #4
100d7ce4 adds r2, r0, r1
100d7ce6 ldr r1, [r2]
100d7ce8 ldr r3, [pc, #0x94] ; 0x2c080110
100d7cea adds r3, #8
100d7cec add r3, r0
100d7cee ldr r0, [r3]
100d7cf0 ldrb.w lr, [r4, #2]
100d7cf4 ldrb.w ip, [r4, #6]
100d7cf8 ldrb r6, [r4, #7]
100d7cfa bfi r1, lr, #0x18, #1
100d7cfe ldrb r5, [r4]
100d7d00 ldrb.w lr, [r4, #3]
100d7d04 bfi r1, ip, #0x11, #1
100d7d08 ldrb.w ip, [r4, #1]
100d7d0c bfi r8, r5, #0x17, #1
100d7d10 ldrb r7, [r4, #9]
100d7d12 bfi r1, r6, #0x10, #1
100d7d16 ldrb r6, [r4, #5]
100d7d18 bfi r0, lr, #0x10, #1
100d7d1c ldrb r5, [r4, #4]
100d7d1e ldrb r4, [r4, #8]
100d7d20 bfi r8, ip, #0x10, #4
100d7d24 bfi r0, r6, #8, #1
100d7d28 bfi r1, r7, #0x1b, #1
100d7d2c bfi r0, r4, #0x1c, #2
100d7d30 orr r4, r1, #0x4800000
100d7d34 bfi r8, r5, #0, #1
100d7d38 str.w r8, [sb]
100d7d3c str r4, [r2]
100d7d3e str r0, [r3]
100d7d40 movs r0, #0
100d7d42 b #0x100d7cbe
100d7d44 push {r4, r5, r6, lr}
100d7d46 ldrb r0, [r0, #4]
100d7d48 mov r4, r1
100d7d4a bl #0x100d86f6
100d7d4e ldr r1, [pc, #0x30] ; 0x2c080110
100d7d50 adds r1, r1, #4
100d7d52 add r0, r1
100d7d54 ldr r1, [r0]
100d7d56 bic r1, r1, #0x40000000
100d7d5a str r1, [r0]
100d7d5c ldr r2, [r0]
100d7d5e ldrb r5, [r4]
100d7d60 ldrb r1, [r4, #1]
100d7d62 ldrb r3, [r4, #2]
100d7d64 bfi r2, r5, #0x18, #5
100d7d68 bfi r2, r1, #0x12, #3
100d7d6c bfi r2, r3, #0x10, #2
100d7d70 str r2, [r0]
100d7d72 ldr r1, [r0]
100d7d74 orr r1, r1, #0x40000000
100d7d78 str r1, [r0]
100d7d7a movs r0, #0
100d7d7c pop {r4, r5, r6, pc}
100d7d7e movs r0, r0
100d7d80 lsls r0, r2, #4
100d7d82 cmp r4, #8
100d7d84 ldrh r4, [r1, r1]
100d7d86 stm r1!, {r7}
100d7d88 asrs r0, r0, #0x14
100d7d8a asrs r3, r1
100d7d8c ldrb r7, [r2, #8]
100d7d8e asrs r5, r1, #0x20
100d7d90 ldrb r7, [r6, #7]
100d7d92 asrs r5, r1, #0x20
100d7d94 movs r0, r0
100d7d96 cmp r4, #8
100d7d98 push.w {r4, r5, r6, r7, r8, lr}
100d7d9c sub sp, #0x18
100d7d9e mov r4, r1
100d7da0 movs r6, #0
100d7da2 mov r8, r0
100d7da4 add r7, sp, #0x10
100d7da6 str r6, [sp]
100d7da8 str r6, [sp, #4]
100d7daa str r6, [sp, #8]
100d7dac str r6, [sp, #0xc]
100d7dae strb.w r6, [sp, #0x10]
100d7db2 ldr r5, [pc, #0x3f8] ; 0xc1805a80
100d7db4 mov r0, r6
100d7db6 ldrb r3, [r1]
100d7db8 rsb r2, r0, r0, lsl #3
100d7dbc ldrb r1, [r5, r2]
100d7dbe cmp r1, r3
100d7dc0 bne #0x100d7e56
100d7dc2 add r2, r5
100d7dc4 ldrb.w ip, [r4, #1]
100d7dc8 ldrb.w lr, [r2, #1]
100d7dcc cmp lr, ip
100d7dce bne #0x100d7e56
100d7dd0 ldrb r2, [r2, #2]
100d7dd2 ldrb.w ip, [r4, #2]
100d7dd6 cmp r2, ip
100d7dd8 bne #0x100d7e56
100d7dda strb r0, [r7]
100d7ddc ldrb.w r0, [sp, #0x10]
100d7de0 rsb r0, r0, r0, lsl #3
100d7de4 add r0, r5
100d7de6 ldrb r1, [r0, #3]
100d7de8 strb.w r1, [sp, #0xc]
100d7dec ldrb r1, [r0, #4]
100d7dee strb.w r1, [sp, #0xd]
100d7df2 add r1, sp, #0xc
100d7df4 ldrb r0, [r0, #5]
100d7df6 strb.w r0, [sp, #0xe]
100d7dfa mov r0, r8
100d7dfc bl #0x100d7d44
100d7e00 ldrb.w r1, [sp, #0x10]
100d7e04 movs r0, #1
100d7e06 rsb r1, r1, r1, lsl #3
100d7e0a add r1, r5
100d7e0c ldrb r2, [r1, #1]
100d7e0e cmp r2, #1
100d7e10 beq #0x100d7e64
100d7e12 strb.w r6, [sp, #3]
100d7e16 ldrb r2, [r4, #3]
100d7e18 strb.w r2, [sp]
100d7e1c ldrb r1, [r1, #6]
100d7e1e strb.w r1, [sp, #1]
100d7e22 mov r1, sp
100d7e24 strb.w r0, [sp, #2]
100d7e28 ldrb r0, [r4, #4]
100d7e2a strb.w r0, [sp, #4]
100d7e2e ldrb r0, [r4, #5]
100d7e30 strb.w r0, [sp, #5]
100d7e34 ldrb r0, [r4, #6]
100d7e36 strb.w r0, [sp, #6]
100d7e3a ldrb r0, [r4, #7]
100d7e3c strb.w r0, [sp, #7]
100d7e40 ldrb r0, [r4, #8]
100d7e42 strb.w r0, [sp, #8]
100d7e46 ldrb r0, [r4, #9]
100d7e48 strb.w r0, [sp, #9]
100d7e4c mov r0, r8
100d7e4e bl #0x100d7c46
100d7e52 add sp, #0x18
100d7e54 b #0x100d7b2c
100d7e56 cmp r1, #0xd
100d7e58 beq #0x100d7e60
100d7e5a adds r0, r0, #1
100d7e5c uxtb r0, r0
100d7e5e b #0x100d7db8
100d7e60 movs r0, #1
100d7e62 b #0x100d7e52
100d7e64 strb.w r0, [sp, #3]
100d7e68 b #0x100d7e16
100d7e6a push.w {r4, r5, r6, r7, r8, lr}
100d7e6e sub sp, #0x18
100d7e70 mov r8, r0
100d7e72 movs r6, #0
100d7e74 mov r4, r1
100d7e76 movs r0, #1
100d7e78 str r6, [sp]
100d7e7a str r6, [sp, #4]
100d7e7c str r6, [sp, #8]
100d7e7e str r6, [sp, #0xc]
100d7e80 strb.w r6, [sp, #0x10]
100d7e84 ldrb.w r1, [r8, #4]
100d7e88 cmp r1, #0
100d7e8a bne #0x100d7e52
100d7e8c ldr r5, [pc, #0x320] ; 0xc1805c24
100d7e8e movs r0, #0
100d7e90 ldrb r3, [r4]
100d7e92 add r7, sp, #0x10
100d7e94 rsb r2, r0, r0, lsl #3
100d7e98 ldrb r1, [r5, r2]
100d7e9a cmp r1, r3
100d7e9c bne #0x100d7f30
100d7e9e add r2, r5
100d7ea0 ldrb.w ip, [r4, #1]
100d7ea4 ldrb.w lr, [r2, #1]
100d7ea8 cmp lr, ip
100d7eaa bne #0x100d7f30
100d7eac ldrb r2, [r2, #2]
100d7eae ldrb.w ip, [r4, #2]
100d7eb2 cmp r2, ip
100d7eb4 bne #0x100d7f30
100d7eb6 strb r0, [r7]
100d7eb8 ldrb.w r0, [sp, #0x10]
100d7ebc rsb r0, r0, r0, lsl #3
100d7ec0 add r0, r5
100d7ec2 ldrb r1, [r0, #3]
100d7ec4 strb.w r1, [sp, #0xc]
100d7ec8 ldrb r1, [r0, #4]
100d7eca strb.w r1, [sp, #0xd]
100d7ece add r1, sp, #0xc
100d7ed0 ldrb r0, [r0, #5]
100d7ed2 strb.w r0, [sp, #0xe]
100d7ed6 mov r0, r8
100d7ed8 bl #0x100d7d44
100d7edc ldrb.w r1, [sp, #0x10]
100d7ee0 movs r0, #1
100d7ee2 rsb r1, r1, r1, lsl #3
100d7ee6 add r1, r5
100d7ee8 ldrb r2, [r1, #1]
100d7eea cmp r2, #1
100d7eec beq #0x100d7f3e
100d7eee strb.w r6, [sp, #4]
100d7ef2 ldrb r2, [r4, #3]
100d7ef4 strb.w r2, [sp]
100d7ef8 ldrb r1, [r1, #6]
100d7efa strb.w r1, [sp, #1]
100d7efe mov r1, sp
100d7f00 strb.w r0, [sp, #2]
100d7f04 ldrb r0, [r4, #4]
100d7f06 strb.w r0, [sp, #3]
100d7f0a ldrb r0, [r4, #5]
100d7f0c strb.w r0, [sp, #5]
100d7f10 ldrb r0, [r4, #6]
100d7f12 strb.w r0, [sp, #6]
100d7f16 ldrb r0, [r4, #7]
100d7f18 strb.w r0, [sp, #7]
100d7f1c ldrb r0, [r4, #8]
100d7f1e strb.w r0, [sp, #8]
100d7f22 ldrb r0, [r4, #9]
100d7f24 strb.w r0, [sp, #9]
100d7f28 mov r0, r8
100d7f2a bl #0x100d7cc2
100d7f2e b #0x100d7e52
100d7f30 cmp r1, #0xd
100d7f32 beq #0x100d7f3a
100d7f34 adds r0, r0, #1
100d7f36 uxtb r0, r0
100d7f38 b #0x100d7e94
100d7f3a movs r0, #1
100d7f3c b #0x100d7e52
100d7f3e strb.w r0, [sp, #4]
100d7f42 b #0x100d7ef2
100d7f44 push {r4, lr}
100d7f46 ldrb r0, [r0, #4]
100d7f48 bl #0x100d86f6
100d7f4c ldr r1, [pc, #0x264] ; 0x2c080108
100d7f4e add r0, r1
100d7f50 ldr r1, [r0]
100d7f52 orr r1, r1, #0x2000
100d7f56 str r1, [r0]
100d7f58 movs r0, #0
100d7f5a pop {r4, pc}
100d7f5c push {r4, lr}
100d7f5e ldrb r0, [r0, #4]
100d7f60 bl #0x100d86f6
100d7f64 ldr r1, [pc, #0x24c] ; 0x2c080108
100d7f66 add r0, r1
100d7f68 ldr r1, [r0]
100d7f6a bic r1, r1, #0x2000
100d7f6e str r1, [r0]
100d7f70 ldr r1, [r0]
100d7f72 lsls r1, r1, #0x12
100d7f74 bmi #0x100d7f70
100d7f76 movs r0, #0
100d7f78 pop {r4, pc}
100d7f7a push {r4, lr}
100d7f7c mov r4, r0
100d7f7e ldrb r0, [r0, #4]
100d7f80 bl #0x100d86f6
100d7f84 ldrb r1, [r4, #4]
100d7f86 cbnz r1, #0x100d7f94
100d7f88 ldr r1, [pc, #0x228] ; 0x2c080108
100d7f8a add r0, r1
100d7f8c ldr r1, [r0]
100d7f8e orr r1, r1, #0x1000
100d7f92 str r1, [r0]
100d7f94 movs r0, #0
100d7f96 pop {r4, pc}
100d7f98 push {r4, lr}
100d7f9a mov r4, r0
100d7f9c ldrb r0, [r0, #4]
100d7f9e bl #0x100d86f6
100d7fa2 ldrb r1, [r4, #4]
100d7fa4 cbnz r1, #0x100d7fb8
100d7fa6 ldr r1, [pc, #0x20c] ; 0x2c080108
100d7fa8 add r0, r1
100d7faa ldr r1, [r0]
100d7fac bic r1, r1, #0x1000
100d7fb0 str r1, [r0]
100d7fb2 ldr r1, [r0]
100d7fb4 lsls r1, r1, #0x13
100d7fb6 bmi #0x100d7fb2
100d7fb8 movs r0, #0
100d7fba pop {r4, pc}
100d7fbc push.w {r4, r5, r6, r7, r8, lr}
100d7fc0 mov r4, r1
100d7fc2 mov r5, r0
100d7fc4 ldrb r0, [r0, #4]
100d7fc6 bl #0x100d86f6
100d7fca ldr r1, [pc, #0x1e8] ; 0x2c080108
100d7fcc adds r1, #8
100d7fce adds r6, r0, r1
100d7fd0 ldr r2, [r6]
100d7fd2 ldr r1, [pc, #0x1e0] ; 0x2c080108
100d7fd4 adds r1, #0x38
100d7fd6 add r1, r0
100d7fd8 ldr r3, [r1]
100d7fda ldr r7, [pc, #0x1d8] ; 0x2c080108
100d7fdc adds r7, #0x40
100d7fde add r7, r0
100d7fe0 mov r8, r7
100d7fe2 ldr r0, [r7]
100d7fe4 ldrb.w lr, [r4]
100d7fe8 ldrb.w ip, [r4, #1]
100d7fec ldrh r7, [r4, #0xc]
100d7fee bfi r2, lr, #0x1e, #2
100d7ff2 str r2, [r6]
100d7ff4 bfi r3, ip, #8, #1
100d7ff8 bfi r0, r7, #0, #0x10
100d7ffc str r3, [r1]
100d7ffe str.w r0, [r8]
100d8002 ldr r0, [r4, #4]
100d8004 str r0, [r5, #0x1c]
100d8006 ldr r0, [r4, #8]
100d8008 cbz r0, #0x100d8012
100d800a ldrb r1, [r4, #1]
100d800c cmp r1, #1
100d800e bne #0x100d8012
100d8010 str r0, [r5, #0x20]
100d8012 movs r0, #0
100d8014 b #0x100d7b2c
100d8016 push.w {r4, r5, r6, r7, r8, lr}
100d801a mov r4, r1
100d801c mov r5, r0
100d801e ldrb r0, [r0, #4]
100d8020 bl #0x100d86f6
100d8024 ldrb r1, [r5, #4]
100d8026 cbnz r1, #0x100d8060
100d8028 ldr r1, [pc, #0x188] ; 0x2c080108
100d802a adds r1, #8
100d802c adds r6, r0, r1
100d802e ldr r2, [r6]
100d8030 ldr r1, [pc, #0x180] ; 0x2c080108
100d8032 adds r1, #0x38
100d8034 add r1, r0
100d8036 ldr r3, [r1]
100d8038 ldr r7, [pc, #0x178] ; 0x2c080108
100d803a adds r7, #0x3c
100d803c add r7, r0
100d803e mov r8, r7
100d8040 ldr r0, [r7]
100d8042 ldrb.w lr, [r4]
100d8046 ldrb.w ip, [r4, #1]
100d804a ldrh r7, [r4, #0xc]
100d804c bfi r2, lr, #0x1e, #2
100d8050 str r2, [r6]
100d8052 bfi r3, ip, #0, #1
100d8056 bfi r0, r7, #0, #0x10
100d805a str r3, [r1]
100d805c str.w r0, [r8]
100d8060 ldr r0, [r4, #4]
100d8062 str r0, [r5, #0x24]
100d8064 ldr r0, [r4, #8]
100d8066 cbz r0, #0x100d8070
100d8068 ldrb r1, [r4, #1]
100d806a cmp r1, #1
100d806c bne #0x100d8070
100d806e str r0, [r5, #0x28]
100d8070 movs r0, #0
100d8072 b #0x100d7b2c
100d8074 ldr r2, [pc, #0x134] ; 0xc1805a80
100d8076 subs r2, #0x34
100d8078 ldr r2, [r2, #0x1c]
100d807a cmp r2, #0
100d807c beq #0x100d8080
100d807e bx r2
100d8080 bx lr
100d8082 ldr r2, [pc, #0x128] ; 0xc1805a80
100d8084 subs r2, #0x68
100d8086 ldr r2, [r2, #0x1c]
100d8088 cmp r2, #0
100d808a beq #0x100d808e
100d808c bx r2
100d808e bx lr
100d8090 push {r4, r5, r6, r7, lr}
100d8092 movs r5, #0
100d8094 mov.w r6, #-1
100d8098 ldr.w ip, [sp, #0x14]
100d809c ldrd lr, r4, [sp, #0x18]
100d80a0 strb r1, [r0]
100d80a2 strb r5, [r0, #1]
100d80a4 strb r5, [r0, #2]
100d80a6 add.w r7, r6, r4, lsr #2
100d80aa strh r7, [r0, #4]
100d80ac movs r6, #2
100d80ae strb r6, [r0, #6]
100d80b0 strb r6, [r0, #7]
100d80b2 movs r4, #1
100d80b4 strb r2, [r0, #8]
100d80b6 strb r3, [r0, #9]
100d80b8 strb r4, [r0, #0xa]
100d80ba strb r4, [r0, #0xb]
100d80bc strb r4, [r0, #0xc]
100d80be strd ip, lr, [r0, #0x10]
100d80c2 pop {r4, r5, r6, r7, pc}
100d80c4 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
100d80c8 movs r7, #0
100d80ca mov r5, r3
100d80cc mov r8, r2
100d80ce mov sb, r1
100d80d0 mov r6, r0
100d80d2 ldrb r0, [r0, #4]
100d80d4 mov r4, r7
100d80d6 bl #0x100d86f6
100d80da ldr r1, [pc, #0xd8] ; 0x2c080108
100d80dc str r7, [r5]
100d80de ldr r1, [r0, r1]
100d80e0 ldr r2, [pc, #0xd0] ; 0x2c080108
100d80e2 adds r2, #8
100d80e4 ldr r0, [r0, r2]
100d80e6 lsls r1, r1, #0x10
100d80e8 bmi #0x100d80ee
100d80ea lsls r0, r0, #2
100d80ec bpl #0x100d80fc
100d80ee mov r3, r5
100d80f0 mov r2, r8
100d80f2 mov r1, sb
100d80f4 mov r0, r6
100d80f6 bl #0x100d8782
100d80fa b #0x100d8108
100d80fc mov r3, r5
100d80fe mov r2, r8
100d8100 mov r1, sb
100d8102 mov r0, r6
100d8104 bl #0x100d8704
100d8108 mov r0, r4
100d810a b #0x100d7cbe
100d810c ldr r2, [pc, #0x9c] ; 0xc1805a80
100d810e subs r2, #0x68
100d8110 ldr r2, [r2, #0x24]
100d8112 cmp r2, #0
100d8114 beq #0x100d8118
100d8116 bx r2
100d8118 bx lr
100d811a push.w {r4, r5, r6, r7, r8, sb, sl, lr}
100d811e movs r7, #0
100d8120 mov r6, r3
100d8122 mov r8, r2
100d8124 mov sb, r1
100d8126 mov r4, r0
100d8128 ldrb r0, [r0, #4]
100d812a mov r5, r7
100d812c bl #0x100d86f6
100d8130 ldrb r1, [r4, #4]
100d8132 cbnz r1, #0x100d8162
100d8134 ldr r1, [pc, #0x7c] ; 0x2c080108
100d8136 str r7, [r6]
100d8138 ldr r1, [r0, r1]
100d813a ldr r2, [pc, #0x78] ; 0x2c080108
100d813c adds r2, #8
100d813e ldr r0, [r0, r2]
100d8140 lsls r1, r1, #0x11
100d8142 bmi #0x100d8148
100d8144 lsls r0, r0, #3
100d8146 bpl #0x100d8156
100d8148 mov r3, r6
100d814a mov r2, r8
100d814c mov r1, sb
100d814e mov r0, r4
100d8150 bl #0x100d8890
100d8154 b #0x100d8162
100d8156 mov r3, r6
100d8158 mov r2, r8
100d815a mov r1, sb
100d815c mov r0, r4
100d815e bl #0x100d880c
100d8162 mov r0, r5
100d8164 b #0x100d7cbe
100d8166 push {r4, r5, r6, r7, lr}
100d8168 sub sp, #0x24
100d816a mov r5, r3
100d816c mov r6, r2
100d816e mov r7, r1
100d8170 movs r1, #0x18
100d8172 mov r4, r0
100d8174 add r0, sp, #0xc
100d8176 bl #0x10173018
100d817a ldrb r0, [r4, #4]
100d817c movs r1, #3
100d817e str r5, [r4, #8]
100d8180 cbz r0, #0x100d8184
100d8182 movs r1, #7
100d8184 str r7, [sp]
100d8186 movs r3, #1
100d8188 movs r2, #0
100d818a strd r6, r5, [sp, #4]
100d818e add r0, sp, #0xc
100d8190 bl #0x100d8090
100d8194 ldrb r0, [r4, #4]
100d8196 ldr r4, [pc, #0x14] ; 0xc1805a80
100d8198 subs r4, #0xa4
100d819a cbz r0, #0x100d81c4
100d819c ldr r2, [pc, #0x18] ; 0x100d8075
100d819e add r1, sp, #0xc
100d81a0 ldr r0, [r4, #0x10]
100d81a2 bl #0x10069ab2
100d81a6 ldr r0, [r4, #0x10]
100d81a8 movs r1, #0
100d81aa b #0x100d81bc
100d81ac ldrh r0, [r0, r2]
100d81ae stm r1!, {r7}
100d81b0 ldrb r4, [r4, r0]
100d81b2 stm r1!, {r7}
100d81b4 lsls r0, r1, #4
100d81b6 cmp r4, #8
100d81b8 strh r5, [r6, #2]
100d81ba asrs r5, r1, #0x20
100d81bc bl #0x10069b80
100d81c0 add sp, #0x24
100d81c2 pop {r4, r5, r6, r7, pc}
100d81c4 ldr r2, [pc, #0x3dc] ; 0x100d8083
100d81c6 add r1, sp, #0xc
100d81c8 ldr r0, [r4]
100d81ca bl #0x10069ab2
100d81ce ldr r0, [r4]
100d81d0 movs r1, #0
100d81d2 b #0x100d81aa
100d81d4 ldr r2, [pc, #0x3d0] ; 0xc1805a4c
100d81d6 ldr r2, [r2, #0x20]
100d81d8 cmp r2, #0
100d81da beq #0x100d81de
100d81dc bx r2
100d81de bx lr
100d81e0 ldr r2, [pc, #0x3c4] ; 0xc1805a4c
100d81e2 subs r2, #0x34
100d81e4 ldr r2, [r2, #0x20]
100d81e6 cmp r2, #0
100d81e8 beq #0x100d81ec
100d81ea bx r2
100d81ec bx lr
100d81ee push {r4, r5, r6, r7, lr}
100d81f0 sub sp, #0x24
100d81f2 mov r5, r3
100d81f4 mov r6, r2
100d81f6 mov r7, r1
100d81f8 movs r1, #0x18
100d81fa mov r4, r0
100d81fc add r0, sp, #0xc
100d81fe bl #0x10173018
100d8202 ldrb r0, [r4, #4]
100d8204 str r5, [r4, #0xc]
100d8206 cbz r0, #0x100d823c
100d8208 movs r1, #8
100d820a str r7, [sp]
100d820c movs r3, #1
100d820e movs r2, #0
100d8210 strd r6, r5, [sp, #4]
100d8214 add r0, sp, #0xc
100d8216 bl #0x100d8090
100d821a ldrb r0, [r4, #4]
100d821c ldr r4, [pc, #0x388] ; 0xc1805a4c
100d821e subs r4, #0x70
100d8220 cbz r0, #0x100d8240
100d8222 movs r0, #8
100d8224 strb.w r0, [sp, #0xc]
100d8228 ldr r2, [pc, #0x380] ; 0x100d81d5
100d822a add r1, sp, #0xc
100d822c ldr r0, [r4, #0x14]
100d822e bl #0x10069ab2
100d8232 ldr r0, [r4, #0x14]
100d8234 movs r1, #0
100d8236 bl #0x10069b80
100d823a b #0x100d81c0
100d823c movs r1, #4
100d823e b #0x100d820a
100d8240 movs r0, #4
100d8242 strb.w r0, [sp, #0xc]
100d8246 ldr r2, [pc, #0x368] ; 0x100d81e1
100d8248 add r1, sp, #0xc
100d824a ldr r0, [r4, #4]
100d824c bl #0x10069ab2
100d8250 ldr r0, [r4, #4]
100d8252 movs r1, #0
100d8254 b #0x100d8236
100d8256 push {r4, r5, r6, r7, lr}
100d8258 sub sp, #0x24
100d825a mov r4, r3
100d825c mov r6, r2
100d825e mov r7, r1
100d8260 movs r1, #0x18
100d8262 mov r5, r0
100d8264 add r0, sp, #0xc
100d8266 bl #0x10173018
100d826a ldrb r0, [r5, #4]
100d826c str r4, [r5, #0x10]
100d826e cmp r0, #0
100d8270 bne #0x100d81c0
100d8272 str r7, [sp]
100d8274 movs r1, #5
100d8276 movs r3, #0
100d8278 movs r2, #1
100d827a strd r6, r4, [sp, #4]
100d827e add r0, sp, #0xc
100d8280 bl #0x100d8090
100d8284 ldr r4, [pc, #0x320] ; 0xc1805a4c
100d8286 add r1, sp, #0xc
100d8288 ldr r2, [pc, #0x328] ; 0x100d810d
100d828a subs r4, #0x70
100d828c ldr r0, [r4, #8]
100d828e bl #0x10069ab2
100d8292 ldr r0, [r4, #8]
100d8294 movs r1, #0
100d8296 bl #0x10069b80
100d829a b #0x100d81c0
100d829c ldr r2, [pc, #0x308] ; 0xc1805a4c
100d829e subs r2, #0x34
100d82a0 ldr r2, [r2, #0x28]
100d82a2 cmp r2, #0
100d82a4 beq #0x100d82a8
100d82a6 bx r2
100d82a8 bx lr
100d82aa push {r4, r5, r6, r7, lr}
100d82ac sub sp, #0x24
100d82ae mov r4, r3
100d82b0 mov r6, r2
100d82b2 mov r7, r1
100d82b4 movs r1, #0x18
100d82b6 mov r5, r0
100d82b8 add r0, sp, #0xc
100d82ba bl #0x10173018
100d82be ldrb r0, [r5, #4]
100d82c0 str r4, [r5, #0x14]
100d82c2 cmp r0, #0
100d82c4 bne #0x100d82ee
100d82c6 str r7, [sp]
100d82c8 movs r1, #6
100d82ca movs r3, #0
100d82cc movs r2, #1
100d82ce strd r6, r4, [sp, #4]
100d82d2 add r0, sp, #0xc
100d82d4 bl #0x100d8090
100d82d8 ldr r4, [pc, #0x2cc] ; 0xc1805a4c
100d82da add r1, sp, #0xc
100d82dc ldr r2, [pc, #0x2d8] ; 0x100d829d
100d82de subs r4, #0x70
100d82e0 ldr r0, [r4, #0xc]
100d82e2 bl #0x10069ab2
100d82e6 ldr r0, [r4, #0xc]
100d82e8 movs r1, #0
100d82ea bl #0x10069b80
100d82ee b #0x100d81c0
100d82f0 push.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, lr}
100d82f4 movs r7, #0
100d82f6 mov r4, r0
100d82f8 str r7, [sp]
100d82fa str r7, [sp, #4]
100d82fc ldrb r0, [r0, #4]
100d82fe bl #0x100d86f6
100d8302 mov r5, r0
100d8304 ldrb r0, [r4, #4]
100d8306 str r7, [r4, #0x1c]
100d8308 ldr r6, [r4, #8]
100d830a str r7, [r4, #0x20]
100d830c ldr r7, [r4, #0xc]
100d830e ldr r4, [pc, #0x298] ; 0xc1805a4c
100d8310 ldr.w r8, [pc, #0x2a8] ; 0x2c080108
100d8314 ldr.w sb, [pc, #0x2a8] ; 0x2c080110
100d8318 subs r4, #0x70
100d831a cbz r0, #0x100d835c
100d831c ldr r0, [r4, #0x10]
100d831e bl #0x10069bc8
100d8322 ldr r0, [r4, #0x14]
100d8324 bl #0x10069bc8
100d8328 add.w r0, r5, r8
100d832c ldr r2, [r0]
100d832e add.w r1, r5, sb
100d8332 ldr r3, [r1]
100d8334 bic r5, r2, #0x2000
100d8338 bic r2, r3, #0x20000000
100d833c bic r3, r5, #0x8000
100d8340 str r3, [r0]
100d8342 str r2, [r1]
100d8344 mov r1, sp
100d8346 ldr r0, [r4, #0x10]
100d8348 bl #0x10069bba
100d834c ldr r0, [r4, #0x14]
100d834e add r1, sp, #4
100d8350 bl #0x10069bba
100d8354 ldrb.w r0, [sp, #1]
100d8358 cbnz r0, #0x100d8398
100d835a b #0x100d8392
100d835c ldr r0, [r4]
100d835e bl #0x10069bc8
100d8362 ldr r0, [r4, #4]
100d8364 bl #0x10069bc8
100d8368 add.w r0, r5, r8
100d836c ldr r2, [r0]
100d836e add.w r1, r5, sb
100d8372 ldr r3, [r1]
100d8374 bic r5, r2, #0x2000
100d8378 bic r2, r3, #0x20000000
100d837c bic r3, r5, #0x8000
100d8380 str r3, [r0]
100d8382 str r2, [r1]
100d8384 mov r1, sp
100d8386 ldr r0, [r4]
100d8388 bl #0x10069bba
100d838c ldr r0, [r4, #4]
100d838e add r1, sp, #4
100d8390 b #0x100d8350
100d8392 ldrh.w r1, [sp, #2]
100d8396 cbz r1, #0x100d83a8
100d8398 ldrh.w r1, [sp, #2]
100d839c adds r0, r0, #1
100d839e adds r1, r1, #1
100d83a0 muls r0, r1, r0
100d83a2 rsbs r0, r0, #0
100d83a4 add.w r6, r6, r0, lsl #2
100d83a8 ldrb.w r0, [sp, #5]
100d83ac cbnz r0, #0x100d83b4
100d83ae ldrh.w r1, [sp, #6]
100d83b2 cbz r1, #0x100d83c4
100d83b4 ldrh.w r1, [sp, #6]
100d83b8 adds r0, r0, #1
100d83ba adds r1, r1, #1
100d83bc muls r0, r1, r0
100d83be rsbs r0, r0, #0
100d83c0 add.w r7, r7, r0, lsl #2
100d83c4 adds r0, r6, r7
100d83c6 pop.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, pc}
100d83ca push.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, lr}
100d83ce mov.w sb, #0
100d83d2 ldr.w r8, [pc, #0x1ec] ; 0x2c080110
100d83d6 mov r4, r0
100d83d8 mov r6, sb
100d83da str.w sb, [sp]
100d83de add.w r8, r8, #0xc
100d83e2 str.w sb, [sp, #4]
100d83e6 mov r5, sb
100d83e8 ldrb r0, [r0, #4]
100d83ea bl #0x100d86f6
100d83ee mov r7, r0
100d83f0 ldrb r0, [r4, #4]
100d83f2 cbnz r0, #0x100d8452
100d83f4 add.w r0, r8, r7
100d83f8 ldr r1, [r0]
100d83fa cmp r1, #0
100d83fc bne #0x100d83f8
100d83fe ldr.w r8, [pc, #0x1a8] ; 0xc1805a4c
100d8402 sub.w r8, r8, #0x70
100d8406 ldr.w r0, [r8, #8]
100d840a bl #0x10069bc8
100d840e ldr.w r0, [r8, #0xc]
100d8412 bl #0x10069bc8
100d8416 ldr r0, [pc, #0x1a4] ; 0x2c080108
100d8418 str.w sb, [r4, #0x24]
100d841c add r0, r7
100d841e str.w sb, [r4, #0x28]
100d8422 ldrd r6, r5, [r4, #0x10]
100d8426 ldr r2, [r0]
100d8428 ldr r1, [pc, #0x194] ; 0x2c080110
100d842a add r1, r7
100d842c ldr r3, [r1]
100d842e bic r4, r2, #0x1000
100d8432 bic r2, r3, #0x10000000
100d8436 bic r3, r4, #0x4000
100d843a str r3, [r0]
100d843c str r2, [r1]
100d843e mov r1, sp
100d8440 ldr.w r0, [r8, #8]
100d8444 bl #0x10069bba
100d8448 ldr.w r0, [r8, #0xc]
100d844c add r1, sp, #4
100d844e bl #0x10069bba
100d8452 ldrb.w r0, [sp, #1]
100d8456 cbnz r0, #0x100d845e
100d8458 ldrh.w r1, [sp, #2]
100d845c cbz r1, #0x100d846e
100d845e ldrh.w r1, [sp, #2]
100d8462 adds r0, r0, #1
100d8464 adds r1, r1, #1
100d8466 muls r0, r1, r0
100d8468 rsbs r0, r0, #0
100d846a add.w r6, r6, r0, lsl #2
100d846e ldrb.w r0, [sp, #5]
100d8472 cbnz r0, #0x100d847a
100d8474 ldrh.w r1, [sp, #6]
100d8478 cbz r1, #0x100d848a
100d847a ldrh.w r1, [sp, #6]
100d847e adds r0, r0, #1
100d8480 adds r1, r1, #1
100d8482 muls r0, r1, r0
100d8484 rsbs r0, r0, #0
100d8486 add.w r5, r5, r0, lsl #2
100d848a adds r0, r6, r5
100d848c b #0x100d83c6
100d848e push {r4, lr}
100d8490 ldrb r0, [r0, #4]
100d8492 bl #0x100d86f6
100d8496 ldr r1, [pc, #0x124] ; 0x2c080108
100d8498 ldr r1, [r0, r1]
100d849a lsls r1, r1, #0x1e
100d849c bpl #0x100d84a4
100d849e ldr r1, [pc, #0x120] ; 0x2c080110
100d84a0 adds r1, #0x2c
100d84a2 b #0x100d84a8
100d84a4 ldr r1, [pc, #0x114] ; 0x2c080108
100d84a6 subs r1, r1, #4
100d84a8 add r0, r1
100d84aa pop {r4, pc}
100d84ac push {r4, r5, r6, lr}
100d84ae movs r4, #0
100d84b0 mov r5, r0
100d84b2 ldrb r0, [r0, #4]
100d84b4 bl #0x100d86f6
100d84b8 ldrb r1, [r5, #4]
100d84ba cbnz r1, #0x100d84d0
100d84bc ldr r1, [pc, #0xfc] ; 0x2c080108
100d84be ldr r1, [r0, r1]
100d84c0 lsls r1, r1, #0x1f
100d84c2 beq #0x100d84ca
100d84c4 ldr r1, [pc, #0xf8] ; 0x2c080110
100d84c6 adds r1, #0x28
100d84c8 b #0x100d84ce
100d84ca ldr r1, [pc, #0xf0] ; 0x2c080108
100d84cc subs r1, #8
100d84ce adds r4, r0, r1
100d84d0 mov r0, r4
100d84d2 b #0x100d7d7c
100d84d4 push {r4, lr}
100d84d6 ldrb r0, [r0, #4]
100d84d8 movs r4, #0
100d84da bl #0x100d86f6
100d84de ldr r1, [pc, #0xdc] ; 0x2c080108
100d84e0 ldr r0, [r0, r1]
100d84e2 lsls r0, r0, #0x12
100d84e4 bpl #0x100d84e8
100d84e6 movs r4, #3
100d84e8 mov r0, r4
100d84ea pop {r4, pc}
100d84ec push {r4, r5, r6, lr}
100d84ee movs r4, #2
100d84f0 mov r5, r0
100d84f2 ldrb r0, [r0, #4]
100d84f4 bl #0x100d86f6
100d84f8 ldrb r1, [r5, #4]
100d84fa cbnz r1, #0x100d8510
100d84fc ldr r1, [pc, #0xc0] ; 0x2c080110
100d84fe adds r1, #0x10
100d8500 ldr r1, [r0, r1]
100d8502 cbz r1, #0x100d850a
100d8504 adds r1, r1, #1
100d8506 beq #0x100d850e
100d8508 b #0x100d8510
100d850a movs r4, #0
100d850c b #0x100d8510
100d850e movs r4, #1
100d8510 mov r0, r4
100d8512 b #0x100d7d7c
100d8514 push {r4, r5, r6, lr}
100d8516 movs r4, #3
100d8518 mov r5, r0
100d851a ldrb r0, [r0, #4]
100d851c bl #0x100d86f6
100d8520 ldrb r1, [r5, #4]
100d8522 cbnz r1, #0x100d852e
100d8524 ldr r1, [pc, #0x94] ; 0x2c080108
100d8526 ldr r0, [r0, r1]
100d8528 lsls r0, r0, #0x13
100d852a bmi #0x100d852e
100d852c movs r4, #0
100d852e mov r0, r4
100d8530 b #0x100d7d7c
100d8532 push {r4, r5, r6, lr}
100d8534 movs r4, #0
100d8536 mov r5, r0
100d8538 ldrb r0, [r0, #4]
100d853a bl #0x100d86f6
100d853e ldrb r1, [r5, #4]
100d8540 cbnz r1, #0x100d8550
100d8542 ldr r1, [pc, #0x7c] ; 0x2c080110
100d8544 adds r1, #0xc
100d8546 ldr r1, [r0, r1]
100d8548 cbz r1, #0x100d8550
100d854a adds r1, r1, #1
100d854c beq #0x100d8554
100d854e movs r4, #2
100d8550 mov r0, r4
100d8552 b #0x100d7d7c
100d8554 movs r4, #1
100d8556 b #0x100d8550
100d8558 push {r4, r5, r6, lr}
100d855a movs r4, #0
100d855c mov r5, r1
100d855e mov r6, r0
100d8560 ldrb r0, [r0, #4]
100d8562 bl #0x100d86f6
100d8566 ldrb r1, [r6, #4]
100d8568 cbz r1, #0x100d8570
100d856a movs r4, #2
100d856c mov r0, r4
100d856e b #0x100d7d7c
100d8570 ldr r1, [pc, #0x48] ; 0x2c080108
100d8572 adds r1, r1, #4
100d8574 adds r2, r0, r1
100d8576 ldr r0, [r2]
100d8578 bfi r0, r5, #0x1f, #1
100d857c orr r0, r0, #0x4800000
100d8580 str r0, [r2]
100d8582 b #0x100d856c
100d8584 ldr r3, [pc, #0x20] ; 0xc1805a4c
100d8586 movs r1, #1
100d8588 ldrb r2, [r0, #4]
100d858a movs r0, #0
100d858c subs r3, #0x3c
100d858e str.w r1, [r3, r2, lsl #2]
100d8592 bx lr
100d8594 ldr r2, [pc, #0x10] ; 0xc1805a4c
100d8596 ldrb r1, [r0, #4]
100d8598 movs r0, #0
100d859a subs r2, #0x3c
100d859c str.w r0, [r2, r1, lsl #2]
100d85a0 bx lr
100d85a2 movs r0, r0
100d85a4 strh r3, [r0, #4]
100d85a6 asrs r5, r1, #0x20
100d85a8 ldrh r4, [r1, r1]
100d85aa stm r1!, {r7}
100d85ac strh r5, [r2, #0xe]
100d85ae asrs r5, r1, #0x20
100d85b0 strh r1, [r4, #0xe]
100d85b2 asrs r5, r1, #0x20
100d85b4 strh r5, [r1, #8]
100d85b6 asrs r5, r1, #0x20
100d85b8 strh r5, [r3, #0x14]
100d85ba asrs r5, r1, #0x20
100d85bc lsls r0, r1, #4
100d85be cmp r4, #8
100d85c0 lsls r0, r2, #4
100d85c2 cmp r4, #8
100d85c4 push {r4, r5, r6, lr}
100d85c6 movs r4, #0
100d85c8 mov r5, r1
100d85ca mov r6, r0
100d85cc ldrb r0, [r0, #4]
100d85ce bl #0x100d86f6
100d85d2 ldrb r1, [r6, #4]
100d85d4 ldr r2, [pc, #0x314] ; 0xc1805a10
100d85d6 ldr.w r1, [r2, r1, lsl #2]
100d85da cmp r1, #1
100d85dc beq #0x100d85e4
100d85de movs r4, #2
100d85e0 mov r0, r4
100d85e2 b #0x100d84d2
100d85e4 ldr r1, [pc, #0x308] ; 0x2c08015c
100d85e6 ldr r1, [r0, r1]
100d85e8 str r1, [r5]
100d85ea ldr r1, [pc, #0x304] ; 0x2c08015c
100d85ec adds r1, r1, #4
100d85ee ldr r0, [r0, r1]
100d85f0 str r0, [r5, #4]
100d85f2 b #0x100d85e0
100d85f4 push {r4, r5, r6, lr}
100d85f6 movs r4, #0
100d85f8 mov r5, r1
100d85fa mov r6, r0
100d85fc ldrb r0, [r0, #4]
100d85fe bl #0x100d86f6
100d8602 ldrb r1, [r6, #4]
100d8604 ldr r2, [pc, #0x2e4] ; 0xc1805a10
100d8606 ldr.w r1, [r2, r1, lsl #2]
100d860a cmp r1, #1
100d860c beq #0x100d8614
100d860e movs r4, #2
100d8610 mov r0, r4
100d8612 b #0x100d84d2
100d8614 ldr r1, [pc, #0x2d8] ; 0x2c08015c
100d8616 subs r1, #8
100d8618 ldr r1, [r0, r1]
100d861a str r1, [r5]
100d861c ldr r1, [pc, #0x2d0] ; 0x2c08015c
100d861e subs r1, r1, #4
100d8620 ldr r0, [r0, r1]
100d8622 str r0, [r5, #4]
100d8624 b #0x100d8610
100d8626 str r1, [r0, #0x18]
100d8628 movs r0, #0
100d862a b #0x100d85a0
100d862c push.w {r4, r5, r6, r7, r8, lr}
100d8630 ldrb r0, [r0, #4]
100d8632 movs r5, #0
100d8634 mov r4, r1
100d8636 bl #0x100d86f6
100d863a mov r1, r0
100d863c ldr r0, [pc, #0x2b0] ; 0x2c08015c
100d863e subs r0, #0x4c
100d8640 add r0, r1
100d8642 ldr r2, [r0]
100d8644 ldr r3, [pc, #0x2a8] ; 0x2c08015c
100d8646 subs r3, #0x50
100d8648 ldr r6, [r1, r3]
100d864a subs r3, r3, #4
100d864c ldrb r7, [r4, #1]
100d864e lsls r6, r6, #6
100d8650 bfi r2, r7, #0x1b, #1
100d8654 cmp r6, #0
100d8656 bge #0x100d865e
100d8658 ldrb r6, [r4, #3]
100d865a bfi r2, r6, #0x1d, #1
100d865e ldrb r6, [r4, #4]
100d8660 bfi r2, r6, #0x13, #1
100d8664 str r2, [r0]
100d8666 add.w r0, r1, r3
100d866a ldr r3, [r0]
100d866c ldrb r1, [r4]
100d866e bfi r3, r1, #0xb, #1
100d8672 bge #0x100d867e
100d8674 lsls r1, r2, #2
100d8676 bmi #0x100d867e
100d8678 ldrb r1, [r4, #2]
100d867a bfi r3, r1, #0xf, #1
100d867e str r3, [r0]
100d8680 mov r0, r5
100d8682 b #0x100d8014
100d8684 push {r4, r5, r6, lr}
100d8686 ldrb r0, [r0, #4]
100d8688 movs r5, #0
100d868a mov r4, r1
100d868c bl #0x100d86f6
100d8690 mov r1, r0
100d8692 ldr r0, [pc, #0x25c] ; 0x2c08015c
100d8694 subs r0, #0x4c
100d8696 add r0, r1
100d8698 ldr r2, [r0]
100d869a ldrb r3, [r4, #1]
100d869c bfi r2, r3, #0x1a, #1
100d86a0 ldr r3, [pc, #0x24c] ; 0x2c08015c
100d86a2 subs r3, #0x50
100d86a4 ldr r6, [r1, r3]
100d86a6 subs r3, r3, #4
100d86a8 lsls r6, r6, #7
100d86aa cmp r6, #0
100d86ac bge #0x100d86b4
100d86ae ldrb r6, [r4, #3]
100d86b0 bfi r2, r6, #0x1c, #1
100d86b4 ldrb r6, [r4, #4]
100d86b6 bfi r2, r6, #0x12, #1
100d86ba str r2, [r0]
100d86bc add.w r0, r1, r3
100d86c0 ldr r3, [r0]
100d86c2 ldrb r1, [r4]
100d86c4 bfi r3, r1, #0xa, #1
100d86c8 bge #0x100d86d4
100d86ca lsls r1, r2, #3
100d86cc bmi #0x100d86d4
100d86ce ldrb r1, [r4, #2]
100d86d0 bfi r3, r1, #0xe, #1
100d86d4 str r3, [r0]
100d86d6 mov r0, r5
100d86d8 b #0x100d84d2
100d86da ldr r0, [pc, #0x210] ; 0xc1805a10
100d86dc subs r0, #0x34
100d86de ldr r1, [r0, #0x18]
100d86e0 orr r1, r1, #1
100d86e4 str r1, [r0, #0x18]
100d86e6 b #0x100d85a0
100d86e8 ldr r0, [pc, #0x200] ; 0xc1805a10
100d86ea subs r0, #0x34
100d86ec ldr r1, [r0, #0x18]
100d86ee orr r1, r1, #2
100d86f2 str r1, [r0, #0x18]
100d86f4 b #0x100d85a0
100d86f6 cmp r0, #1
100d86f8 mov.w r0, #0
100d86fc bne #0x100d8702
100d86fe movw r0, #0x100
100d8702 b #0x100d85a0
100d8704 push.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, lr}
100d8708 ldr r6, [pc, #0x1e4] ; 0x2c08015c
100d870a mov r4, r3
100d870c ldr.w r8, [pc, #0x1e0] ; 0x2c08015c
100d8710 mov r5, r2
100d8712 ldr r7, [pc, #0x1dc] ; 0x2c08015c
100d8714 subs r6, #0x54
100d8716 sub.w r8, r8, #0x28
100d871a ldrb r0, [r0, #4]
100d871c subs r7, #0x4c
100d871e mov fp, r1
100d8720 sub.w sb, r8, #4
100d8724 sub.w sl, r6, #4
100d8728 bl #0x100d86f6
100d872c add r6, r0
100d872e add r7, r0
100d8730 add.w r1, r8, r0
100d8734 add.w r2, sb, r0
100d8738 add.w r3, sl, r0
100d873c b #0x100d877a
100d873e ldr r0, [r6]
100d8740 ldr.w ip, [r7]
100d8744 lsls.w ip, ip, #6
100d8748 bmi #0x100d8750
100d874a lsls.w ip, r0, #0x16
100d874e bpl #0x100d873e
100d8750 lsls r0, r0, #0x1e
100d8752 bpl #0x100d8768
100d8754 ldr r0, [r4]
100d8756 lsls.w ip, r0, #0x1f
100d875a ldr.w r0, [fp, r0, lsl #2]
100d875e beq #0x100d8764
100d8760 str r0, [r1]
100d8762 b #0x100d8772
100d8764 str r0, [r2]
100d8766 b #0x100d8772
100d8768 ldr.w ip, [r4]
100d876c ldr.w r0, [fp, ip, lsl #2]
100d8770 str r0, [r3]
100d8772 ldr r0, [r4]
100d8774 adds r0, r0, #1
100d8776 str r0, [r4]
100d8778 subs r5, r5, #1
100d877a cmp r5, #0
100d877c bne #0x100d873e
100d877e pop.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, pc}
100d8782 push.w {r4, r5, r6, r7, r8, lr}
100d8786 sub sp, #0x28
100d8788 mov r8, r3
100d878a mov r6, r2
100d878c mov r7, r1
100d878e movs r1, #0x18
100d8790 mov r4, r0
100d8792 add r0, sp, #0xc
100d8794 bl #0x10173018
100d8798 ldrb r0, [r4, #4]
100d879a movs r5, #3
100d879c bl #0x100d86f6
100d87a0 ldrb r1, [r4, #4]
100d87a2 cbz r1, #0x100d87a6
100d87a4 movs r5, #7
100d87a6 ldr r1, [pc, #0x148] ; 0x2c08015c
100d87a8 subs r1, #0x54
100d87aa ldr r1, [r0, r1]
100d87ac lsls r1, r1, #0x1e
100d87ae bpl #0x100d87b6
100d87b0 ldr r1, [pc, #0x13c] ; 0x2c08015c
100d87b2 subs r1, #0x20
100d87b4 b #0x100d87ba
100d87b6 ldr r1, [pc, #0x138] ; 0x2c08015c
100d87b8 subs r1, #0x58
100d87ba str r7, [sp]
100d87bc add r0, r1
100d87be mov r1, r5
100d87c0 strd r0, r6, [sp, #4]
100d87c4 movs r3, #1
100d87c6 movs r2, #0
100d87c8 add r0, sp, #0xc
100d87ca bl #0x100d8090
100d87ce ldrb r0, [r4, #4]
100d87d0 ldr r4, [pc, #0x118] ; 0xc1805a10
100d87d2 subs r4, #0x34
100d87d4 cbz r0, #0x100d87f6
100d87d6 movs r0, #7
100d87d8 strb.w r0, [sp, #0xc]
100d87dc ldr r2, [pc, #0x114] ; 0x100d8075
100d87de add r1, sp, #0xc
100d87e0 ldr r0, [r4, #0x10]
100d87e2 bl #0x10069ab2
100d87e6 ldr r0, [r4, #0x10]
100d87e8 movs r1, #0
100d87ea bl #0x10069b80
100d87ee str.w r6, [r8]
100d87f2 add sp, #0x28
100d87f4 b #0x100d8014
100d87f6 movs r0, #3
100d87f8 strb.w r0, [sp, #0xc]
100d87fc ldr r2, [pc, #0xf8] ; 0x100d8083
100d87fe add r1, sp, #0xc
