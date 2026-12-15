10117c24 push {r4, r5, lr}
10117c26 ldr r4, [pc, #0x3e8] ; 0xc1808aa4
10117c28 sub sp, #0x1c
10117c2a ldr r5, [r4, #0x14]
10117c2c cmp r5, #0
10117c2e beq #0x10117c4c
10117c30 movs r5, #0
10117c32 str r5, [sp, #0x14]
10117c34 stm.w sp, {r0, r1, r2, r3}
10117c38 ldr r0, [r4, #0x28]
10117c3a cmp r0, #1
10117c3c beq #0x10117c50
10117c3e movs r0, #1
10117c40 strb.w r0, [sp, #0x10]
10117c44 ldrb r0, [r4]
10117c46 mov r1, sp
10117c48 bl #0x101c2f92
10117c4c add sp, #0x1c
10117c4e pop {r4, r5, pc}
10117c50 strb.w r5, [sp, #0x10]
10117c54 b #0x10117c44
10117c56 push.w {r2, r3, r4, r5, r6, r7, r8, lr}
10117c5a ldr r6, [pc, #0x3b4] ; 0xc1808aa4
10117c5c mov r5, r0
10117c5e movs r0, #0
10117c60 mov r7, r1
10117c62 str r0, [sp]
10117c64 movs r4, #2
10117c66 str r0, [sp, #4]
10117c68 ldr r0, [r6, #0x24]
10117c6a cmp r0, #1
10117c6c bne #0x10117c72
10117c6e bl #0x100dbd16
10117c72 movw r0, #0x5fff
10117c76 cmp r5, r0
10117c78 bhs #0x10117cb2
10117c7a strh.w r5, [sp]
10117c7e movs r1, #0
10117c80 strh.w r7, [sp, #2]
10117c84 ldr r0, [r6, #0x10]
10117c86 bl #0x101af0d4
10117c8a movs r0, #0x14
10117c8c bl #0x101186cc
10117c90 movs r3, #2
10117c92 mov r0, sp
10117c94 add r1, sp, #4
10117c96 mov r2, r3
10117c98 bl #0x10117c24
10117c9c movs r0, #5
10117c9e bl #0x101186cc
10117ca2 ldr r0, [r6, #0x10]
10117ca4 movs r1, #1
10117ca6 bl #0x101af0d4
10117caa movs r0, #5
10117cac bl #0x101186cc
10117cb0 movs r4, #0
10117cb2 mov r0, r4
10117cb4 pop.w {r2, r3, r4, r5, r6, r7, r8, pc}
10117cb8 push.w {r2, r3, r4, r5, r6, r7, r8, lr}
10117cbc ldr r4, [pc, #0x350] ; 0xc1808aa4
10117cbe mov.w r8, #0
10117cc2 movs r7, r1
10117cc4 mov r5, r0
10117cc6 mov.w r6, #2
10117cca strh.w r8, [sp]
10117cce str.w r8, [sp, #4]
10117cd2 beq #0x10117d24
10117cd4 movw r0, #0x5fff
10117cd8 cmp r5, r0
10117cda bhs #0x10117d24
10117cdc ldr r0, [r4, #0x10]
10117cde movs r1, #0
10117ce0 bl #0x101af0d4
10117ce4 movs r0, #0x14
10117ce6 bl #0x101186cc
10117cea movs r3, #1
10117cec orr r0, r5, #0x8000
10117cf0 mov r2, r3
10117cf2 add r1, sp, #4
10117cf4 strh.w r0, [sp]
10117cf8 mov r0, sp
10117cfa bl #0x10117c24
10117cfe movs r3, #1
10117d00 mov r1, r7
10117d02 mov r2, r3
10117d04 mov r0, sp
10117d06 strh.w r8, [sp]
10117d0a bl #0x10117c24
10117d0e movs r0, #5
10117d10 bl #0x101186cc
10117d14 ldr r0, [r4, #0x10]
10117d16 movs r1, #1
10117d18 bl #0x101af0d4
10117d1c movs r0, #5
10117d1e bl #0x101186cc
10117d22 movs r6, #0
10117d24 ldr r0, [r4, #0x24]
10117d26 cmp r0, #1
10117d28 bne #0x10117d2e
10117d2a bl #0x100dbd16
10117d2e mov r0, r6
10117d30 b #0x10117cb4
10117d32 push {r3, r4, r5, lr}
10117d34 mov r4, r2
10117d36 mov r2, r1
10117d38 mov r5, r0
10117d3a mov r1, sp
10117d3c mov r0, r2
10117d3e bl #0x1018f4d8
10117d42 cbz r0, #0x10117d68
10117d44 ldrb.w r2, [sp]
10117d48 adds r1, r5, r0
10117d4a ldr r0, [pc, #0x2c8] ; 0xc1d49678
10117d4c cmp r2, #0x13
10117d4e bhs #0x10117d86
10117d50 tbb [pc, r2]
10117d54 lsrs r2, r1, #0x10
10117d56 asrs r6, r1, #0x20
10117d58 subs r2, r2, r4
10117d5a adds r4, r2, #4
10117d5c movs r1, #0x1f
10117d5e movs r5, #0x23
10117d60 cmp r1, #0x27
10117d62 cmp r5, #0x2b
10117d64 adds r3, #0x30
10117d66 movs r6, r6
10117d68 movs r0, #0xff
10117d6a pop {r3, r4, r5, pc}
10117d6c ldrb r0, [r0]
10117d6e b #0x10117dc4
10117d70 ldr r0, [r0, #4]
10117d72 b #0x10117dc4
10117d74 ldr r0, [r0, #8]
10117d76 b #0x10117dc4
10117d78 ldrb r0, [r0, #0xc]
10117d7a b #0x10117dc4
10117d7c ldrb r2, [r0, #0xc]
10117d7e cmp r2, #1
10117d80 beq #0x10117d86
10117d82 ldrb r0, [r0, #0xd]
10117d84 b #0x10117dc4
10117d86 movs r0, #0
10117d88 b #0x10117dc4
10117d8a ldrb r0, [r0, #0xe]
10117d8c b #0x10117dc4
10117d8e ldrb r0, [r0, #0xf]
10117d90 b #0x10117dc4
10117d92 ldr r0, [r0, #0x10]
10117d94 b #0x10117dc4
10117d96 ldr r0, [r0, #0x14]
10117d98 b #0x10117dc4
10117d9a ldrb r0, [r0, #0x18]
10117d9c b #0x10117dc4
10117d9e ldr r0, [r0, #0x1c]
10117da0 b #0x10117dc4
10117da2 ldr r0, [r0, #0x20]
10117da4 b #0x10117dc4
10117da6 ldr r0, [r0, #0x24]
10117da8 b #0x10117dc4
10117daa ldr r0, [r0, #0x28]
10117dac b #0x10117dc4
10117dae ldrb.w r0, [r0, #0x2c]
10117db2 b #0x10117dc4
10117db4 ldrb.w r0, [r0, #0x2d]
10117db8 b #0x10117dc4
10117dba ldrb.w r0, [r0, #0x2e]
10117dbe b #0x10117dc4
10117dc0 ldrb.w r0, [r0, #0x2f]
10117dc4 ldrh.w r5, [r1, r0, lsl #1]
10117dc8 bl #0x100dbd16
10117dcc mov r1, r5
10117dce mov r0, r4
10117dd0 bl #0x10117c56
10117dd4 pop {r3, r4, r5, pc}
10117dd6 push.w {r3, r4, r5, r6, r7, r8, sb, sl, fp, lr}
10117dda mov.w sl, #0
10117dde mov r6, r2
10117de0 mov r2, r1
10117de2 mov fp, r0
10117de4 mov r7, sl
10117de6 mov r8, sl
10117de8 mov r4, sl
10117dea mov r1, sp
10117dec mov r0, r2
10117dee bl #0x1018fc16
10117df2 cbz r0, #0x10117e30
10117df4 ldrb.w r1, [sp]
10117df8 add.w r5, fp, r0
10117dfc cbz r1, #0x10117e22
10117dfe ldr r0, [pc, #0x214] ; 0xc1d49678
10117e00 cmp r1, #0x13
10117e02 mov.w sb, #1
10117e06 mov r8, r6
10117e08 bhs #0x10117e58
10117e0a tbb [pc, r1]
10117e0e adds r5, r4, r0
10117e10 adds r2, r3, #0
10117e12 movs r7, #0x1e
10117e14 cmp r1, #0x20
10117e16 cmp r5, #0x2b
10117e18 adds r1, #0x2f
10117e1a adds r5, #0x33
10117e1c subs r1, #0x37
10117e1e subs r7, #0x3c
10117e20 lsls r2, r0, #1
10117e22 ldrb r1, [r5, #4]
10117e24 ldrb r2, [r5, #3]
10117e26 ldrb r0, [r5]
10117e28 orr.w sb, r2, r1, lsl #8
10117e2c cmp r0, #0xf0
10117e2e beq #0x10117e36
10117e30 movs r0, #0xff
10117e32 pop.w {r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}
10117e36 bl #0x100dbd16
10117e3a movs r6, #0
10117e3c b #0x10117f02
10117e3e ldrb r4, [r0]
10117e40 b #0x10117e96
10117e42 ldr r4, [r0, #4]
10117e44 b #0x10117e96
10117e46 ldr r4, [r0, #8]
10117e48 b #0x10117e96
10117e4a ldrb r4, [r0, #0xc]
10117e4c b #0x10117e96
10117e4e ldrb r1, [r0, #0xc]
10117e50 cmp r1, #1
10117e52 beq #0x10117e58
10117e54 ldrb r4, [r0, #0xd]
10117e56 b #0x10117e96
10117e58 movs r4, #0
10117e5a b #0x10117e96
10117e5c ldrb r4, [r0, #0xe]
10117e5e b #0x10117e96
10117e60 ldrb r4, [r0, #0xf]
10117e62 b #0x10117e96
10117e64 ldr r4, [r0, #0x10]
10117e66 b #0x10117e96
10117e68 ldr r4, [r0, #0x14]
10117e6a b #0x10117e96
10117e6c ldrb r4, [r0, #0x18]
10117e6e b #0x10117e96
10117e70 ldr r4, [r0, #0x1c]
10117e72 b #0x10117e96
10117e74 ldr r4, [r0, #0x20]
10117e76 b #0x10117e96
10117e78 ldr r4, [r0, #0x24]
10117e7a b #0x10117e96
10117e7c ldr r4, [r0, #0x28]
10117e7e b #0x10117e96
10117e80 ldrb.w r4, [r0, #0x2c]
10117e84 b #0x10117e96
10117e86 ldrb.w r4, [r0, #0x2d]
10117e8a b #0x10117e96
10117e8c ldrb.w r4, [r0, #0x2e]
10117e90 b #0x10117e96
10117e92 ldrb.w r4, [r0, #0x2f]
10117e96 bl #0x100dbd16
10117e9a add.w r0, r4, r4, lsl #2
10117e9e add r5, r0
10117ea0 movs r6, #0
10117ea2 ldrb r1, [r5, #4]
10117ea4 ldrb r2, [r5, #3]
10117ea6 ldrb r0, [r5]
10117ea8 orr.w r4, r2, r1, lsl #8
10117eac and r7, r0, #0xf0
10117eb0 ldrb.w r0, [sp]
10117eb4 cbnz r0, #0x10117ece
10117eb6 ldrb r0, [r5, #7]
10117eb8 ldrb r1, [r5, #6]
10117eba ldrb r3, [r5, #9]
10117ebc ldrb r2, [r5, #5]
10117ebe orr.w r8, r1, r0, lsl #8
10117ec2 ldrb r1, [r5, #8]
10117ec4 adds r5, r5, #5
10117ec6 and r7, r2, #0xf0
10117eca orr.w r4, r1, r3, lsl #8
10117ece tst.w r7, #0xf
10117ed2 bne #0x10117f00
10117ed4 asrs r0, r7, #4
10117ed6 cmp r0, #0xd
10117ed8 bhs #0x10117f00
10117eda tbb [pc, r0]
10117ede asrs r7, r0, #4
10117ee0 asrs r1, r2, #4
10117ee2 adds r4, r1, r0
10117ee4 asrs r1, r2, #4
10117ee6 movs r5, #0x1d
10117ee8 asrs r1, r2, #4
10117eea movs r5, r5
10117eec mov r1, r4
10117eee mov r0, r8
10117ef0 bl #0x10117c56
10117ef4 b #0x10117efe
10117ef6 mov r1, r4
10117ef8 mov r0, r8
10117efa bl #0x101186da
10117efe mov sl, r0
10117f00 adds r6, r6, #1
10117f02 cmp r6, sb
10117f04 blt #0x10117eb0
10117f06 ldrb.w r0, [sp]
10117f0a cbz r0, #0x10117f46
10117f0c b #0x10117f4a
10117f0e mov r1, r4
10117f10 mov r0, r8
10117f12 bl #0x1011870a
10117f16 b #0x10117efe
10117f18 bl #0x100dbd16
10117f1c mov r2, r8
10117f1e mov r1, r4
10117f20 mov r0, fp
10117f22 bl #0x10117d32
10117f26 b #0x10117efe
10117f28 bl #0x100dbd16
10117f2c mov r2, r8
10117f2e mov r1, r4
10117f30 mov r0, fp
10117f32 bl #0x10117dd6
10117f36 b #0x10117efe
10117f38 bl #0x100dbd16
10117f3c mov r0, r4
10117f3e bl #0x10172d3e
10117f42 movs r0, #0
10117f44 b #0x10117efe
10117f46 bl #0x100dbd16
10117f4a mov r0, sl
10117f4c b #0x10117e32
10117f4e push.w {r4, r5, r6, r7, r8, sb, sl, lr}
10117f52 bl #0x1018e87c
10117f56 mov r4, r0
10117f58 ldr r0, [pc, #0xb4] ; 0xc1808aa4
10117f5a mov.w r8, #0
10117f5e ldr r6, [r0, #0x18]
10117f60 bl #0x100dbd16
10117f64 cbz r6, #0x10117f7a
10117f66 cbz r4, #0x10117f80
10117f68 add r4, r6
10117f6a ldrb r1, [r4, #4]
10117f6c ldrb r2, [r4, #3]
10117f6e ldrb r0, [r4], #5
10117f72 orr.w r7, r2, r1, lsl #8
10117f76 cmp r0, #0xf0
10117f78 beq #0x10117f84
10117f7a movs r0, #0xff
10117f7c pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
10117f80 movs r0, #2
10117f82 b #0x10117f7c
10117f84 movs r5, #0
10117f86 b #0x10118008
10117f88 ldrb r0, [r4, #2]
10117f8a ldrb r1, [r4, #1]
10117f8c ldrb.w ip, [r4]
10117f90 ldrb r2, [r4, #4]
10117f92 orr.w r3, r1, r0, lsl #8
10117f96 ldrb r1, [r4, #3]
10117f98 and ip, ip, #0xf0
10117f9c movs r0, #2
10117f9e mov sl, r3
10117fa0 orr.w sb, r1, r2, lsl #8
10117fa4 adds r4, r4, #5
10117fa6 asr.w r1, ip, #4
10117faa cmp r1, #0xd
10117fac bhs #0x10118004
10117fae tbb [pc, r1]
10117fb2 cmp r1, #7
10117fb4 cmp r1, #0x29
10117fb6 asrs r4, r1, #4
10117fb8 asrs r1, r5, #0x18
10117fba movs r1, #0x19
10117fbc cmp r1, #0x29
10117fbe movs r3, r6
10117fc0 mov r1, sb
10117fc2 mov r0, r3
10117fc4 bl #0x10117c56
10117fc8 b #0x10118002
10117fca mov r1, sb
10117fcc mov r0, r3
10117fce bl #0x101186da
10117fd2 b #0x10118002
10117fd4 mov r1, sb
10117fd6 mov r0, r3
10117fd8 bl #0x1011870a
10117fdc b #0x10118002
10117fde bl #0x100dbd16
10117fe2 b #0x10118006
10117fe4 bl #0x100dbd16
10117fe8 mov r2, sl
10117fea mov r1, sb
10117fec mov r0, r6
10117fee bl #0x10117d32
10117ff2 b #0x10118002
10117ff4 bl #0x100dbd16
10117ff8 mov r2, sl
10117ffa mov r1, sb
10117ffc mov r0, r6
10117ffe bl #0x10117dd6
10118002 cbz r0, #0x10118006
10118004 mov r8, r0
10118006 adds r5, r5, #1
10118008 cmp r5, r7
1011800a blt #0x10117f88
1011800c mov r0, r8
1011800e b #0x10117f7c
10118010 ldrh r4, [r4, #0x14]
10118012 stm r1!, {r7}
10118014 str r6, [sp, #0x1e0]
10118016 stm r1!, {r2, r4, r6, r7}
10118018 bl #0x100dbd16
1011801c mov r0, sb
1011801e bl #0x10172d3e
10118022 b #0x10118006
10118024 push.w {r4, r5, r6, r7, r8, lr}
10118028 movs r0, #0xa3
1011802a bl #0x1018bf62
1011802e mov r4, r0
10118030 movs r0, #0xa4
10118032 bl #0x1018bf62
10118036 mov r7, r0
10118038 movs r0, #0xa5
1011803a bl #0x1018bf62
1011803e mov r6, r0
10118040 movs r0, #0x4d
10118042 bl #0x1018bf62
10118046 mov r5, r0
10118048 mov r0, r4
1011804a bl #0x101bbfb4
1011804e ldr r4, [pc, #0x3e0] ; 0xc1808aa4
10118050 str r0, [r4, #0xc]
10118052 mov r0, r7
10118054 bl #0x101bbfb4
10118058 str r0, [r4, #4]
1011805a mov r0, r6
1011805c bl #0x101bbfb4
10118060 str r0, [r4, #8]
10118062 mov r0, r5
10118064 bl #0x101bbfb4
10118068 str r0, [r4, #0x10]
1011806a movs r1, #1
1011806c ldr r0, [r4, #0xc]
1011806e bl #0x101af110
10118072 ldr r0, [r4, #0xc]
10118074 movs r1, #1
10118076 bl #0x101af144
1011807a ldr r0, [r4, #0xc]
1011807c movs r1, #0
1011807e bl #0x101af0d4
10118082 ldr r0, [r4, #4]
10118084 movs r1, #0
10118086 bl #0x101af110
1011808a ldr r0, [r4, #4]
1011808c movs r1, #1
1011808e bl #0x101af144
10118092 ldr r0, [r4, #4]
10118094 movs r1, #0
10118096 bl #0x101af0d4
1011809a ldr r0, [r4, #8]
1011809c movs r1, #1
1011809e bl #0x101af110
101180a2 ldr r0, [r4, #8]
101180a4 movs r1, #1
101180a6 bl #0x101af144
101180aa ldr r0, [r4, #8]
101180ac movs r1, #0
101180ae bl #0x101af0d4
101180b2 ldr r0, [r4, #0x10]
101180b4 movs r1, #1
101180b6 bl #0x101af110
101180ba ldr r0, [r4, #0x10]
101180bc movs r1, #0
101180be bl #0x101af144
101180c2 ldr r0, [r4, #0x10]
101180c4 movs r1, #1
101180c6 bl #0x101af0d4
101180ca ldr r0, [pc, #0x368] ; 0xc1d49678
101180cc movs r2, #1
101180ce str r2, [r4, #0x24]
101180d0 movs r1, #0
101180d2 strb r1, [r0]
101180d4 str r1, [r0, #4]
101180d6 str r1, [r0, #8]
101180d8 strb r1, [r0, #0xc]
101180da strb r1, [r0, #0xd]
101180dc strb r1, [r0, #0xe]
101180de strb r1, [r0, #0xf]
101180e0 str r1, [r0, #0x10]
101180e2 str r1, [r0, #0x14]
101180e4 strb r1, [r0, #0x18]
101180e6 str r1, [r0, #0x1c]
101180e8 str r1, [r0, #0x20]
101180ea str r1, [r0, #0x24]
101180ec str r1, [r0, #0x28]
101180ee strb.w r2, [r0, #0x2c]
101180f2 strb.w r1, [r0, #0x2d]
101180f6 strb.w r1, [r0, #0x2e]
101180fa strb.w r2, [r0, #0x2f]
101180fe movs r0, #4
10118100 str r1, [r4, #0x28]
10118102 bl #0x1018bf9a
10118106 strb r0, [r4]
10118108 movs r0, #0
1011810a pop.w {r4, r5, r6, r7, r8, pc}
1011810e movs r1, #0
10118110 mov r0, r1
10118112 push {r4, lr}
10118114 bl #0x10117f4e
10118118 ldr r1, [pc, #0x314] ; 0xc1808aa4
1011811a movs r0, #0
1011811c str r0, [r1, #0x20]
1011811e pop {r4, pc}
10118120 movs r1, #0
10118122 movs r0, #1
10118124 b #0x10117f4e
10118126 push {r0, r1, r2, r3, r4, lr}
10118128 ldr r4, [pc, #0x304] ; 0xc1808aa4
1011812a ldrb r0, [r4]
1011812c bl #0x101c2bd2
10118130 cbz r0, #0x10118138
10118132 movs r0, #0xb
10118134 add sp, #0x10
10118136 pop {r4, pc}
10118138 movs r1, #1
1011813a str r1, [r4, #0x14]
1011813c movs r0, #0
1011813e strb.w r1, [sp]
10118142 strb.w r1, [sp, #1]
10118146 movs r3, #0x10
10118148 ldr r2, [pc, #0x2ec] ; 0x4c4b40
1011814a mov r1, sp
1011814c strb.w r0, [sp, #2]
10118150 strb.w r0, [sp, #4]
10118154 strb.w r0, [sp, #3]
10118158 strb.w r0, [sp, #5]
1011815c str r2, [sp, #8]
1011815e strb.w r3, [sp, #0xc]
10118162 ldrb r0, [r4]
10118164 bl #0x101c2c46
10118168 movs r0, #0
1011816a b #0x10118134
1011816c push {r4, lr}
1011816e ldr r4, [pc, #0x2c0] ; 0xc1808aa4
10118170 ldrb r0, [r4]
10118172 bl #0x101c2c0c
10118176 cbz r0, #0x1011817c
10118178 movs r0, #0xb
1011817a pop {r4, pc}
1011817c movs r0, #0
1011817e str r0, [r4, #0x14]
10118180 pop {r4, pc}
10118182 ldr r1, [pc, #0x2ac] ; 0xc1808aa4
10118184 str r0, [r1, #0x18]
10118186 movs r0, #0
10118188 bx lr
1011818a push.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, lr}
1011818e mov r5, r1
10118190 mov r6, r2
10118192 movs r1, #0
10118194 ldr r4, [pc, #0x29c] ; 0xc1d49678
10118196 mov r2, r0
10118198 mov r8, r1
1011819a movs r0, #1
1011819c mov sb, r1
1011819e cmp r2, #0xb
101181a0 str r1, [sp]
101181a2 str r1, [sp, #4]
101181a4 bhs #0x10118294
101181a6 tbb [pc, r2]
101181aa asrs r6, r0, #4
101181ac strb r5, [r6, #0x15]
101181ae cmp r5, #0x1f
101181b0 strb r2, [r6, #0x14]
101181b2 ldr r7, [pc, #0x108] ; 0x6aa161e1
101181b4 lsls r7, r2, #1
101181b6 cmp r5, #0
101181b8 strb r1, [r4, #0xf]
101181ba b #0x101181d0
101181bc mov r1, sp
101181be mov r0, r5
101181c0 bl #0x1011873a
101181c4 mov r8, r0
101181c6 ldr r0, [sp]
101181c8 str r0, [r4, #0x10]
101181ca b #0x101181d6
101181cc cmp r5, #0
101181ce strb r0, [r4, #0xf]
101181d0 mov.w r7, #1
101181d4 bne #0x101181bc
101181d6 cbz r6, #0x1011822c
101181d8 add r1, sp, #4
101181da mov r0, r6
101181dc bl #0x1011873a
101181e0 mov sb, r0
101181e2 ldr r0, [sp, #4]
101181e4 str r0, [r4, #0x14]
101181e6 b #0x10118276
101181e8 strb r0, [r4, #0xf]
101181ea mov.w r7, #4
101181ee strb.w r1, [r4, #0x2c]
101181f2 cbz r5, #0x1011821c
101181f4 mov r1, sp
101181f6 mov r0, r5
101181f8 bl #0x1011875a
101181fc mov r8, r0
101181fe ldr r0, [sp]
10118200 str r0, [r4, #0x1c]
10118202 b #0x1011821c
10118204 cmp r5, #0
10118206 mov.w r7, #3
1011820a strb r1, [r4, #0xf]
1011820c b #0x10118216
1011820e cmp r5, #0
10118210 mov.w r7, #4
10118214 strb r0, [r4, #0xf]
10118216 strb.w r0, [r4, #0x2c]
1011821a bne #0x101181f4
1011821c cbz r6, #0x1011822c
1011821e add r1, sp, #4
10118220 mov r0, r6
10118222 bl #0x1011875a
10118226 mov sb, r0
10118228 ldr r0, [sp, #4]
1011822a str r0, [r4, #0x20]
1011822c b #0x10118276
1011822e cmp r5, #0
10118230 mov.w r7, #6
10118234 strb r1, [r4, #0xf]
10118236 b #0x10118250
10118238 mov r1, sp
1011823a mov r0, r5
1011823c bl #0x1011875a
10118240 mov r8, r0
10118242 ldr r0, [sp]
10118244 str r0, [r4, #0x24]
10118246 b #0x10118266
10118248 cmp r5, #0
1011824a mov.w r7, #7
1011824e strb r0, [r4, #0xf]
10118250 strb.w r0, [r4, #0x2c]
10118254 bne #0x10118238
10118256 b #0x10118266
10118258 strb r0, [r4, #0xf]
1011825a cmp r5, #0
1011825c mov.w r7, #7
10118260 strb.w r1, [r4, #0x2c]
10118264 bne #0x10118238
10118266 cbz r6, #0x10118276
10118268 add r1, sp, #4
1011826a mov r0, r6
1011826c bl #0x1011875a
10118270 mov sb, r0
10118272 ldr r0, [sp, #4]
10118274 str r0, [r4, #0x28]
10118276 movs.w r0, r8
1011827a bne #0x10118296
1011827c movs.w r0, sb
10118280 bne #0x10118296
10118282 orrs.w r0, r5, r6
10118286 beq #0x1011829a
10118288 cbz r5, #0x101182b0
1011828a mov.w r0, #7
1011828e cbnz r6, #0x101182c2
10118290 b #0x1011829e
10118292 b #0x10118294
10118294 movs r0, #2
10118296 pop.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, pc}
1011829a movs r0, #4
1011829c b #0x101182c2
1011829e ldr r1, [r4, #0x10]
101182a0 mov.w r8, #6
101182a4 str r1, [r4, #0x14]
101182a6 ldr r1, [r4, #0x1c]
101182a8 str r1, [r4, #0x20]
101182aa ldr r1, [r4, #0x24]
101182ac str r1, [r4, #0x28]
101182ae b #0x101182c2
101182b0 ldr r1, [r4, #0x14]
101182b2 movs r0, #7
101182b4 str r1, [r4, #0x10]
101182b6 mov.w r8, #5
101182ba ldr r1, [r4, #0x20]
101182bc str r1, [r4, #0x1c]
101182be ldr r1, [r4, #0x28]
101182c0 str r1, [r4, #0x24]
101182c2 mov r1, r7
101182c4 bl #0x10117f4e
101182c8 cmp r0, #0
101182ca bne #0x10118296
101182cc cmp.w r8, #0
101182d0 beq #0x10118296
101182d2 mov r1, r7
101182d4 mov r0, r8
101182d6 bl #0x10117f4e
101182da b #0x10118296
101182dc push.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, fp, ip, lr}
101182e0 mov r5, r1
101182e2 ldr.w r8, [pc, #0x150] ; 0xc1d49678
101182e6 movs r1, r0
101182e8 mov.w r0, #0
101182ec mov fp, r3
101182ee mov r7, r2
101182f0 mov r6, r0
101182f2 mov sb, r0
101182f4 mov r4, r0
101182f6 mov sl, r0
101182f8 str r0, [sp]
101182fa str r0, [sp, #4]
101182fc beq #0x10118336
101182fe cmp r1, #1
10118300 beq #0x10118340
10118302 movs r4, #2
10118304 cbz r5, #0x10118316
10118306 mov r1, sp
10118308 mov r0, r5
1011830a bl #0x1011873a
1011830e ldr r1, [sp]
10118310 mov r6, r0
10118312 str.w r1, [r8, #0x10]
10118316 cbz r7, #0x10118328
10118318 add r1, sp, #4
1011831a mov r0, r7
1011831c bl #0x1011873a
10118320 ldr r1, [sp, #4]
10118322 mov sb, r0
10118324 str.w r1, [r8, #0x14]
10118328 mov r0, r8
1011832a mov r1, fp
1011832c strb.w fp, [r8, #0x2d]
10118330 cbz r6, #0x1011834a
10118332 mov r4, r6
10118334 b #0x1011835a
10118336 mov.w sl, #1
1011833a strb.w r0, [r8, #0xf]
1011833e b #0x10118304
10118340 movs r1, #1
10118342 strb.w r1, [r8, #0xf]
10118346 mov sl, r1
10118348 b #0x10118304
1011834a movs.w r2, sb
1011834e beq #0x10118354
10118350 mov r4, r2
10118352 b #0x1011835a
10118354 cmp r1, #5
10118356 blo #0x1011835a
10118358 movs r4, #2
1011835a cbz r5, #0x10118362
1011835c cbz r7, #0x10118362
1011835e cmp r1, #4
10118360 beq #0x10118366
10118362 cbz r4, #0x1011836a
10118364 b #0x101183ae
10118366 movs r4, #2
10118368 b #0x101183ae
1011836a orrs.w r1, r5, r7
1011836e mov.w r6, #0
10118372 beq #0x1011837e
10118374 cbz r5, #0x1011838c
10118376 mov.w r2, #7
1011837a cbnz r7, #0x10118396
1011837c b #0x10118382
1011837e movs r2, #4
10118380 b #0x10118396
10118382 ldr r1, [r0, #0x10]
10118384 movs r6, #6
10118386 str.w r1, [r8, #0x14]
1011838a b #0x10118396
1011838c ldr r1, [r0, #0x14]
1011838e movs r2, #7
10118390 movs r6, #5
10118392 str.w r1, [r8, #0x10]
10118396 mov r1, sl
10118398 mov r0, r2
1011839a bl #0x10117f4e
1011839e movs r4, r0
101183a0 bne #0x101183ae
101183a2 cbz r6, #0x101183ae
101183a4 mov r1, sl
101183a6 mov r0, r6
101183a8 bl #0x10117f4e
101183ac mov r4, r0
101183ae mov r0, r4
101183b0 pop.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, fp, ip, pc}
101183b4 push {r4, r5}
101183b6 ldr r2, [pc, #0x7c] ; 0xc1d49678
101183b8 movs r3, #0
101183ba movs r4, #1
101183bc cmp r0, #0xb
101183be bhs #0x10118406
101183c0 tbb [pc, r0]
101183c4 lsrs r6, r0, #0xc
101183c6 movs r1, #0x21
101183c8 lsrs r0, r2, #4
101183ca movs r1, #0xe
101183cc asrs r2, r2, #0x14
101183ce movs r2, r3
101183d0 movs r1, #1
101183d2 strb r3, [r2, #0xf]
101183d4 b #0x10118400
101183d6 movs r1, #3
101183d8 b #0x101183ea
101183da movs r1, #1
101183dc strb r4, [r2, #0xf]
101183de b #0x10118400
101183e0 movs r1, #4
101183e2 b #0x101183f0
101183e4 movs r1, #4
101183e6 b #0x101183fa
101183e8 movs r1, #6
101183ea strb r3, [r2, #0xf]
101183ec b #0x101183f2
101183ee movs r1, #7
101183f0 strb r4, [r2, #0xf]
101183f2 strb.w r4, [r2, #0x2c]
101183f6 b #0x10118400
101183f8 movs r1, #7
101183fa strb r4, [r2, #0xf]
101183fc strb.w r3, [r2, #0x2c]
10118400 movs r0, #8
10118402 pop {r4, r5}
10118404 b #0x10117f4e
10118406 pop {r4, r5}
10118408 movs r0, #2
1011840a bx lr
1011840c mov r2, r1
1011840e push {r4, lr}
10118410 cbz r0, #0x1011841a
10118412 cmp r0, #1
10118414 beq #0x1011841a
10118416 movs r0, #2
10118418 pop {r4, pc}
1011841a movs r1, #1
1011841c cbz r2, #0x1011843c
1011841e movs r0, #2
10118420 bl #0x10117f4e
10118424 ldr r2, [pc, #0xc] ; 0xc1d49678
10118426 movs r1, #1
10118428 strb.w r1, [r2, #0x2e]
1011842c pop {r4, pc}
1011842e movs r0, r0
10118430 ldrh r4, [r4, #0x14]
10118432 stm r1!, {r7}
10118434 str r6, [sp, #0x1e0]
10118436 stm r1!, {r2, r4, r6, r7}
10118438 ldr r3, [pc, #0x100] ; 0x41f0e92d
1011843a lsls r4, r1, #1
1011843c pop.w {r4, lr}
10118440 movs r0, #3
10118442 b #0x10117f4e
10118444 subs r0, r0, #4
10118446 cmp r0, #7
10118448 bhs #0x10118468
1011844a tbb [pc, r0]
1011844e lsls r6, r0, #0x10
10118450 lsrs r6, r0, #0x14
10118452 lsrs r0, r1, #8
10118454 movs r2, r1
10118456 movs r1, #3
10118458 b #0x10118464
1011845a movs r1, #4
1011845c b #0x10118464
1011845e movs r1, #6
10118460 b #0x10118464
10118462 movs r1, #7
10118464 movs r0, #2
10118466 b #0x10117f4e
10118468 movs r0, #2
1011846a bx lr
1011846c subs r0, r0, #4
1011846e cmp r0, #7
10118470 bhs #0x10118490
10118472 tbb [pc, r0]
10118476 lsls r6, r0, #0x10
10118478 lsrs r6, r0, #0x14
1011847a lsrs r0, r1, #8
1011847c movs r2, r1
1011847e movs r1, #3
10118480 b #0x1011848c
10118482 movs r1, #4
10118484 b #0x1011848c
10118486 movs r1, #6
10118488 b #0x1011848c
1011848a movs r1, #7
1011848c movs r0, #3
1011848e b #0x10117f4e
10118490 movs r0, #2
10118492 bx lr
10118494 push.w {r4, r5, r6, r7, r8, lr}
10118498 mov.w r5, #0
1011849c ldr r7, [pc, #0x2d8] ; 0xc1d49678
1011849e cmp r0, #2
101184a0 mov ip, r0
101184a2 mov r0, r5
101184a4 mov r6, r5
101184a6 mov r3, r5
101184a8 mov r4, r5
101184aa beq #0x101184d2
101184ac cmp.w ip, #3
101184b0 beq #0x101184d8
101184b2 cmp.w ip, #7
101184b6 beq #0x101184dc
101184b8 cmp.w ip, #0xb
101184bc beq #0x101184d2
101184be movs r0, #2
101184c0 ldr r5, [pc, #0x2b8] ; 0x10632f9c
101184c2 mov.w ip, #-1
101184c6 cbz r1, #0x101184e2
101184c8 cmp r1, #0x19
101184ca bhs #0x101184e0
101184cc ldr.w r3, [r5, r1, lsl #2]
101184d0 b #0x101184e2
101184d2 movs r4, #2
101184d4 strb r5, [r7, #0xc]
101184d6 b #0x101184c0
101184d8 movs r5, #1
101184da b #0x101184d2
101184dc movs r4, #5
101184de b #0x101184c0
101184e0 mov r3, ip
101184e2 cbz r2, #0x101184ec
101184e4 cmp r2, #0x19
101184e6 bhs #0x101184f4
101184e8 ldr.w r6, [r5, r2, lsl #2]
101184ec cmp r3, #0
101184ee blt #0x101184f4
101184f0 cmp r6, #0
101184f2 bge #0x101184f8
101184f4 movs r0, #2
101184f6 b #0x1011810a
101184f8 cmp r0, #0
101184fa bne #0x101184f6
101184fc orrs.w r0, r1, r2
10118500 mov.w r5, #0
10118504 beq #0x10118510
10118506 cbz r1, #0x1011851a
10118508 mov.w r0, #0xe
1011850c cbnz r2, #0x10118520
1011850e b #0x10118514
10118510 movs r0, #0xb
10118512 b #0x10118520
10118514 movs r5, #0xd
10118516 mov r6, r3
10118518 b #0x10118520
1011851a movs r0, #0xe
1011851c mov r3, r6
1011851e movs r5, #0xc
10118520 mov r1, r4
10118522 strd r3, r6, [r7, #4]
10118526 bl #0x10117f4e
1011852a cmp r0, #0
1011852c bne #0x101184f6
1011852e cmp r5, #0
10118530 beq #0x101184f6
10118532 mov r1, r4
10118534 mov r0, r5
10118536 pop.w {r4, r5, r6, r7, r8, lr}
1011853a b #0x10117f4e
1011853c push.w {r4, r5, r6, r7, r8, lr}
10118540 ldr r4, [pc, #0x234] ; 0xc1d49678
10118542 cmp r0, #2
10118544 mov.w r5, #0
10118548 mov lr, r0
1011854a ldrd r7, r6, [sp, #0x18]
1011854e mov r0, r5
10118550 mov r1, r5
10118552 beq #0x10118582
10118554 cmp.w lr, #3
10118558 mov.w ip, #1
1011855c beq #0x1011858e
1011855e cmp.w lr, #7
10118562 beq #0x101185a0
10118564 cmp.w lr, #0xb
10118568 beq #0x101185a4
1011856a movs r0, #2
1011856c strb r2, [r4, #0xd]
1011856e strb r3, [r4, #0xe]
10118570 cmp r0, #0
10118572 strb.w r7, [r4, #0x2f]
10118576 strb r6, [r4, #0x18]
10118578 bne #0x101185b8
1011857a pop.w {r4, r5, r6, r7, r8, lr}
1011857e movs r0, #0xf
10118580 b #0x10117f4e
10118582 mov.w r1, #2
10118586 strb r5, [r4, #0xc]
10118588 cbz r3, #0x101185ae
1011858a movs r5, #2
1011858c b #0x101185ae
1011858e mov.w r1, #2
10118592 strb.w ip, [r4, #0xc]
10118596 cbz r3, #0x1011859c
10118598 movs r5, #5
1011859a b #0x101185ae
1011859c movs r5, #4
1011859e b #0x101185ae
101185a0 movs r1, #5
101185a2 b #0x1011856c
101185a4 mov.w r1, #2
101185a8 strb r5, [r4, #0xc]
101185aa cbz r3, #0x101185b2
101185ac movs r5, #3
101185ae strb r5, [r4]
101185b0 b #0x1011856c
101185b2 strb.w ip, [r4]
101185b6 b #0x1011856c
101185b8 b #0x1011810a
101185ba cmp r0, #2
101185bc beq #0x101185d2
101185be cmp r0, #3
101185c0 beq #0x101185d2
101185c2 cmp r0, #7
101185c4 beq #0x101185ce
101185c6 cmp r0, #0xb
101185c8 beq #0x101185d2
101185ca movs r0, #2
101185cc bx lr
101185ce movs r1, #5
101185d0 b #0x101185d4
101185d2 movs r1, #2
101185d4 movs r0, #9
101185d6 b #0x10117f4e
101185d8 cmp r0, #2
101185da beq #0x101185f0
101185dc cmp r0, #3
101185de beq #0x101185f0
101185e0 cmp r0, #7
101185e2 beq #0x101185ec
101185e4 cmp r0, #0xb
101185e6 beq #0x101185f0
101185e8 movs r0, #2
101185ea bx lr
101185ec movs r1, #5
101185ee b #0x101185f2
101185f0 movs r1, #2
101185f2 movs r0, #0xa
101185f4 b #0x10117f4e
101185f6 push.w {r4, r5, r6, r7, r8, lr}
101185fa bl #0x100dbd16
101185fe ldr r5, [pc, #0x180] ; 0xc1808aa4
10118600 ldr r0, [r5, #0x20]
10118602 cmp r0, #1
10118604 beq #0x10118660
10118606 ldr r6, [pc, #0x17c] ; 0x1062eb64
10118608 movs r0, #0
1011860a mov r4, r0
1011860c movw r7, #0x109b
10118610 str r0, [r5, #0x24]
10118612 add.w r0, r6, r4, lsl #2
10118616 ldrh r1, [r0, #2]
10118618 ldrh.w r0, [r6, r4, lsl #2]
1011861c bl #0x10117c56
10118620 adds r4, r4, #1
10118622 cmp r4, r7
10118624 blo #0x10118612
10118626 movs r4, #1
10118628 str r4, [r5, #0x24]
1011862a bl #0x100dbd16
1011862e movs r1, #8
10118630 movs r0, #0
10118632 bl #0x10117f4e
10118636 movs r1, #8
10118638 movs r0, #1
1011863a bl #0x10117f4e
1011863e movs r1, #8
10118640 movs r0, #2
10118642 bl #0x10117f4e
10118646 movs r1, #8
10118648 movs r0, #3
1011864a bl #0x10117f4e
1011864e movs r1, #8
10118650 movs r0, #4
10118652 bl #0x10117f4e
10118656 movs r1, #8
10118658 movs r0, #5
1011865a bl #0x10117f4e
1011865e str r4, [r5, #0x20]
10118660 b #0x1011810a
10118662 push.w {r4, r5, r6, r7, r8, lr}
10118666 cmp r0, #1
10118668 beq #0x10118696
1011866a bl #0x100dd7fe
1011866e mov r4, r0
10118670 bl #0x1011810e
10118674 movs r1, #1
10118676 movs r0, #4
10118678 bl #0x10117f4e
1011867c movs r1, #1
1011867e movs r0, #8
10118680 bl #0x10117f4e
10118684 ubfx r0, r4, #0x10, #8
10118688 cmp r0, #0
1011868a beq #0x101186ca
1011868c pop.w {r4, r5, r6, r7, r8, lr}
10118690 movs r1, #1
10118692 movs r0, #7
10118694 b #0x10117f4e
10118696 ldr r5, [pc, #0xe8] ; 0xc1808aa4
10118698 movw r7, #0xffff
1011869c ldr r6, [pc, #0xe0] ; 0xc1808aa4
1011869e adds r5, #0x2c
101186a0 movs r4, #0
101186a2 b #0x101186c4
101186a4 ldrh.w r0, [r5, r4, lsl #2]
101186a8 cmp r0, r7
101186aa beq #0x101186b8
101186ac add.w r1, r5, r4, lsl #2
101186b0 ldrh r1, [r1, #2]
101186b2 bl #0x10117c56
101186b6 b #0x101186c2
101186b8 add.w r0, r5, r4, lsl #2
101186bc ldrh r0, [r0, #2]
101186be bl #0x10172d3e
101186c2 adds r4, r4, #1
101186c4 ldr r0, [r6, #0x1c]
101186c6 cmp r4, r0
101186c8 blo #0x101186a4
101186ca b #0x1011810a
101186cc push {r3, lr}
101186ce cmp r0, #0
101186d0 str r0, [sp]
101186d2 ble #0x101186d8
101186d4 subs r0, r0, #1
101186d6 b #0x101186ce
101186d8 pop {r3, pc}
101186da push {r3, r4, r5, lr}
101186dc mov r5, r0
101186de movw r0, #0x5fff
101186e2 cmp r5, r0
101186e4 mov r4, r1
101186e6 mov.w r0, #2
101186ea bhs #0x10118708
101186ec mov r1, sp
101186ee mov r0, r5
101186f0 bl #0x10117cb8
101186f4 cmp r0, #0
101186f6 bne #0x10118708
101186f8 ldrh.w r1, [sp]
101186fc mov r0, r5
101186fe orrs r1, r4
10118700 strh.w r1, [sp]
10118704 bl #0x10117c56
10118708 pop {r3, r4, r5, pc}
1011870a push {r3, r4, r5, lr}
1011870c mov r5, r0
1011870e movw r0, #0x5fff
10118712 cmp r5, r0
10118714 mov r4, r1
10118716 mov.w r0, #2
1011871a bhs #0x10118738
1011871c mov r1, sp
1011871e mov r0, r5
10118720 bl #0x10117cb8
10118724 cmp r0, #0
10118726 bne #0x10118738
10118728 ldrh.w r1, [sp]
1011872c mov r0, r5
1011872e bics r1, r4
10118730 strh.w r1, [sp]
10118734 bl #0x10117c56
10118738 pop {r3, r4, r5, pc}
1011873a sub.w r2, r0, #0x25
1011873e cmp r2, #0x14
10118740 mov.w r2, #2
10118744 bhi #0x10118756
10118746 ldr r3, [pc, #0x34] ; 0x10632f9c
10118748 subs r3, #0xe8
1011874a ldr.w r0, [r3, r0, lsl #2]
1011874e cmp r0, #0
10118750 blt #0x10118756
10118752 movs r2, #0
10118754 str r0, [r1]
10118756 mov r0, r2
10118758 bx lr
1011875a subs r2, r0, #1
1011875c cmp r2, #0x23
1011875e mov.w r2, #2
10118762 bhi #0x10118774
10118764 ldr r3, [pc, #0x14] ; 0x10632f9c
10118766 subs r3, #0xe8
10118768 ldr.w r0, [r3, r0, lsl #2]
1011876c cmp r0, #0
1011876e blt #0x10118774
10118770 movs r2, #0
10118772 str r0, [r1]
10118774 mov r0, r2
10118776 bx lr
10118778 str r6, [sp, #0x1e0]
1011877a stm r1!, {r2, r4, r6, r7}
1011877c cmp r7, #0x9c
1011877e asrs r3, r4, #1
10118780 ldrh r4, [r4, #0x14]
10118782 stm r1!, {r7}
10118784 sbc.w r0, r4, r2, asr #5
10118788 movs r0, #4
1011878a push {r4, lr}
1011878c bl #0x1018bfb8
10118790 ldr r1, [pc, #0x154] ; 0xc1808f3c
10118792 str r0, [r1, #4]
10118794 pop {r4, pc}
10118796 push {r4, r5, r6, r7, lr}
10118798 ldr r5, [pc, #0x14c] ; 0xc1808f3c
1011879a movs r4, #1
1011879c sub sp, #0x14
1011879e mov r6, r1
101187a0 mov r7, r0
101187a2 ldr r0, [r5, #4]
101187a4 bl #0x101189e4
101187a8 cmp r0, #0
101187aa mov.w r0, #0
101187ae bne #0x101187dc
101187b0 movs r1, #1
101187b2 strb.w r1, [sp]
101187b6 movs r2, #0x49
101187b8 strh.w r2, [sp, #2]
101187bc strd r0, r6, [sp, #8]
101187c0 str r7, [sp, #4]
101187c2 mov r1, sp
101187c4 str r0, [sp, #0x10]
101187c6 ldr r0, [r5, #4]
101187c8 bl #0x10118a60
101187cc cbz r0, #0x101187d0
101187ce movs r4, #0
101187d0 ldr r0, [r5, #4]
101187d2 bl #0x10118a26
101187d6 cbz r0, #0x101187da
101187d8 movs r4, #0
101187da mov r0, r4
101187dc add sp, #0x14
101187de pop {r4, r5, r6, r7, pc}
101187e0 push {r3, r4, r5, lr}
101187e2 movs r4, #1
101187e4 movs r0, #0x60
101187e6 strb.w r4, [sp]
101187ea movs r1, #0xa0
101187ec strb.w r0, [sp, #1]
101187f0 mov r0, sp
101187f2 strb.w r1, [sp, #2]
101187f6 movs r1, #3
101187f8 bl #0x10118796
101187fc ldr r1, [pc, #0xe8] ; 0xc1808f3c
101187fe cbz r0, #0x10118804
10118800 str r4, [r1, #8]
10118802 pop {r3, r4, r5, pc}
10118804 movs r2, #0
10118806 str r2, [r1, #8]
10118808 pop {r3, r4, r5, pc}
1011880a push {r3, lr}
1011880c movs r0, #1
1011880e movs r1, #0x61
10118810 strb.w r0, [sp]
10118814 movs r2, #0xa0
10118816 strb.w r1, [sp, #1]
1011881a movs r1, #3
1011881c mov r0, sp
1011881e strb.w r2, [sp, #2]
10118822 bl #0x10118796
10118826 ldr r2, [pc, #0xc0] ; 0xc1808f3c
10118828 movs r1, #0
1011882a str r1, [r2, #8]
1011882c pop {r3, pc}
1011882e push {r3, r4, r5, lr}
10118830 ldr r5, [pc, #0xb4] ; 0xc1808f3c
10118832 movs r4, #0
10118834 ldr r0, [r5, #8]
10118836 cbz r0, #0x1011884c
10118838 movs r0, #0
1011883a mov r1, sp
1011883c movs r2, #2
1011883e bl #0x10118878
10118842 cmp r0, #1
10118844 beq #0x10118850
10118846 movs r4, #1
10118848 mov r0, r4
1011884a pop {r3, r4, r5, pc}
1011884c movs r0, #2
1011884e pop {r3, r4, r5, pc}
10118850 ldrh.w r0, [sp]
10118854 rev16 r1, r0
10118856 sxth r1, r1
10118858 rev16 r0, r0
1011885a cmp r1, #0
1011885c blt #0x10118862
1011885e lsrs r0, r0, #4
10118860 b #0x1011886c
10118862 movw r1, #0xf000
10118866 orr.w r0, r1, r0, lsr #4
1011886a sxth r0, r0
1011886c strh r0, [r5]
1011886e b #0x10118848
10118870 ldr r1, [pc, #0x74] ; 0xc1808f3c
10118872 ldrh r1, [r1]
10118874 strh r1, [r0]
10118876 bx lr
10118878 push.w {r0, r1, r2, r4, r5, r6, r7, r8, sb, sl, lr}
1011887c ldr r7, [pc, #0x68] ; 0xc1808f3c
1011887e movs r5, #1
10118880 sub sp, #0x14
10118882 mov sl, r2
10118884 mov sb, r1
10118886 ldr r0, [r7, #4]
10118888 bl #0x101189e4
1011888c cbz r0, #0x10118896
1011888e movs r0, #0
10118890 add sp, #0x20
10118892 pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
10118896 add r1, sp, #4
10118898 mov.w r8, #0x49
1011889c movs r6, #1
1011889e strb.w r6, [sp]
101188a2 movs r4, #0
101188a4 strh.w r8, [sp, #2]
101188a8 add r0, sp, #0x14
101188aa stm.w r1, {r0, r4, r6}
101188ae str r4, [sp, #0x10]
101188b0 mov r1, sp
101188b2 ldr r0, [r7, #4]
101188b4 bl #0x10118a60
101188b8 cbz r0, #0x101188bc
101188ba movs r5, #0
101188bc strb.w r6, [sp]
101188c0 strd sb, r4, [sp, #8]
101188c4 strh.w r8, [sp, #2]
101188c8 mov r1, sp
101188ca str.w sl, [sp, #0x10]
101188ce str r4, [sp, #4]
101188d0 ldr r0, [r7, #4]
101188d2 bl #0x10118a60
101188d6 cbz r0, #0x101188da
101188d8 movs r5, #0
101188da ldr r0, [r7, #4]
101188dc bl #0x10118a26
101188e0 cbz r0, #0x101188e4
101188e2 movs r5, #0
101188e4 mov r0, r5
101188e6 b #0x10118890
101188e8 ldrh r4, [r7, #0x38]
101188ea stm r1!, {r7}
101188ec ldr r0, [pc, #0xc8] ; 0xc1d533e8
101188ee adr r1, #0xbc
101188f0 b.w #0x101730f4
101188f4 movs r0, #0
101188f6 push {r4, lr}
101188f8 bl #0x1018c01c
101188fc ldr r1, [pc, #0xbc] ; 0xc1808f48
101188fe strb r0, [r1]
10118900 pop {r4, pc}
10118902 push {r4, lr}
10118904 movs r4, r1
10118906 beq #0x10118936
10118908 ldr r1, [pc, #0xb4] ; 0x42170401
1011890a cmp r0, r1
1011890c bne #0x10118936
1011890e ldr r0, [r4, #0x14]
10118910 cbz r0, #0x10118924
10118912 ldr r3, [pc, #0xa8] ; 0xc1808f48
10118914 movs r1, #1
10118916 ldrh r2, [r0, #2]
10118918 adds r3, r3, #2
1011891a strh r2, [r3]
1011891c subs r2, r3, #2
1011891e str r1, [r2, #4]
10118920 bl #0x1017235a
10118924 mov r0, r4
10118926 bl #0x1017235a
1011892a pop.w {r4, lr}
1011892e ldr r0, [pc, #0x88] ; 0xc1d533e8
10118930 movs r1, #1
10118932 b.w #0x10173180
10118936 pop {r4, pc}
10118938 push {r3, r4, r5, lr}
1011893a ldr r5, [pc, #0x80] ; 0xc1808f48
1011893c ldr r0, [r5, #4]
1011893e cbz r0, #0x1011898a
10118940 movs r1, #0
10118942 movs r0, #0x1c
10118944 bl #0x10172348
10118948 movs r4, r0
1011894a beq #0x1011898e
1011894c movs r1, #0
1011894e movs r0, #4
10118950 bl #0x10172348
10118954 cbz r0, #0x10118992
10118956 ldrb r2, [r5]
10118958 strh r2, [r0]
1011895a ldr r2, [pc, #0x68] ; 0x10118903
1011895c ldr r1, [pc, #0x60] ; 0x42170401
1011895e str r2, [r4, #0xc]
10118960 strd r1, r0, [r4, #0x10]
10118964 ldr r0, [pc, #0x50] ; 0xc1d533e8
10118966 movs r1, #1
10118968 str r4, [r4, #0x18]
1011896a bl #0x10173186
1011896e movs r0, #0
10118970 str r0, [r5, #4]
10118972 mov r0, r4
10118974 bl #0x10119284
10118978 ldr r0, [pc, #0x3c] ; 0xc1d533e8
1011897a movs r1, #1
1011897c movw r3, #0x1f4
10118980 mov r2, sp
10118982 bl #0x101731ca
10118986 cmp r0, #1
10118988 beq #0x1011899a
1011898a movs r0, #2
1011898c pop {r3, r4, r5, pc}
1011898e movs r0, #1
10118990 pop {r3, r4, r5, pc}
10118992 mov r0, r4
10118994 bl #0x1017235a
10118998 b #0x1011898e
1011899a movs r0, #0
1011899c pop {r3, r4, r5, pc}
1011899e ldr r2, [pc, #0x1c] ; 0xc1808f48
101189a0 adds r2, r2, #2
101189a2 ldrh.w r0, [r2, r0, lsl #1]
101189a6 strh r0, [r1]
101189a8 bx lr
101189aa movs r0, r0
101189ac str r4, [r0, #0x54]
101189ae strh r6, [r6, r5]
101189b0 strb r6, [r6, r1]
101189b2 adds r0, #0x30
101189b4 movs r0, r0
101189b6 movs r0, r0
101189b8 adds r3, #0xe8
101189ba stm r1!, {r0, r2, r4, r6, r7}
101189bc ldrh r0, [r1, #0x3a]
101189be stm r1!, {r7}
101189c0 lsls r1, r0, #0x10
101189c2 tst r7, r2
101189c4 ldrh r3, [r0, #8]
101189c6 asrs r1, r2, #0x20
101189c8 push {r4, r5, r6, lr}
101189ca ldr r5, [pc, #0x114] ; 0xc1d76cc0
101189cc movs r4, #0
101189ce movs r1, #0
101189d0 add.w r0, r4, r4, lsl #1
101189d4 add.w r0, r5, r0, lsl #2
101189d8 bl #0x10172e9c
101189dc adds r4, r4, #1
101189de cmp r4, #4
101189e0 blt #0x101189ce
101189e2 pop {r4, r5, r6, pc}
101189e4 push.w {r4, r5, r6, r7, r8, lr}
101189e8 lsrs r4, r0, #0x10
101189ea mov.w r8, #0
101189ee uxth r7, r0
101189f0 ldr r0, [pc, #0xec] ; 0xc1d76cc0
101189f2 add.w r1, r4, r4, lsl #1
101189f6 add.w r0, r0, r1, lsl #2
101189fa mov r5, r0
101189fc bl #0x10172f44
10118a00 ldr r6, [pc, #0xe0] ; 0xc180a6ec
10118a02 ldrh.w r0, [r6, r4, lsl #1]
10118a06 cbnz r0, #0x10118a10
10118a08 uxtb r0, r4
10118a0a bl #0x100903f8
10118a0e mov r8, r0
10118a10 ldrh.w r0, [r6, r4, lsl #1]
10118a14 orrs r0, r7
10118a16 strh.w r0, [r6, r4, lsl #1]
10118a1a mov r0, r5
10118a1c bl #0x10172f3e
10118a20 mov r0, r8
10118a22 pop.w {r4, r5, r6, r7, r8, pc}
10118a26 push.w {r4, r5, r6, r7, r8, lr}
10118a2a lsrs r4, r0, #0x10
10118a2c uxth r7, r0
10118a2e ldr r0, [pc, #0xb0] ; 0xc1d76cc0
10118a30 add.w r1, r4, r4, lsl #1
10118a34 movs r6, #0
10118a36 add.w r0, r0, r1, lsl #2
10118a3a mov r5, r0
10118a3c bl #0x10172f44
10118a40 ldr r1, [pc, #0xa0] ; 0xc180a6ec
10118a42 ldrh.w r0, [r1, r4, lsl #1]
10118a46 bics r0, r7
10118a48 strh.w r0, [r1, r4, lsl #1]
10118a4c bne #0x10118a56
10118a4e uxtb r0, r4
10118a50 bl #0x1009042c
10118a54 mov r6, r0
10118a56 mov r0, r5
10118a58 bl #0x10172f3e
10118a5c mov r0, r6
10118a5e b #0x10118a22
10118a60 push {r4, r5, r6, lr}
10118a62 lsrs r5, r0, #0x10
10118a64 ldr r0, [pc, #0x78] ; 0xc1d76cc0
10118a66 mov r6, r1
10118a68 add.w r1, r5, r5, lsl #1
10118a6c add.w r4, r0, r1, lsl #2
10118a70 mov r0, r4
10118a72 bl #0x10172f44
10118a76 mov r1, r6
10118a78 uxtb r0, r5
10118a7a bl #0x100904ec
10118a7e mov r5, r0
10118a80 mov r0, r4
10118a82 bl #0x10172f3e
10118a86 mov r0, r5
10118a88 pop {r4, r5, r6, pc}
10118a8a push.w {r4, r5, r6, r7, r8, lr}
10118a8e lsrs r5, r0, #0x10
10118a90 ldr r0, [pc, #0x4c] ; 0xc1d76cc0
10118a92 mov r7, r1
10118a94 mov r6, r2
10118a96 add.w r1, r5, r5, lsl #1
10118a9a add.w r4, r0, r1, lsl #2
10118a9e mov r0, r4
10118aa0 bl #0x10172f44
10118aa4 mov r2, r6
10118aa6 mov r1, r7
10118aa8 uxtb r0, r5
10118aaa bl #0x1009060a
10118aae mov r5, r0
10118ab0 mov r0, r4
10118ab2 bl #0x10172f3e
10118ab6 mov r0, r5
10118ab8 b #0x10118a22
10118aba push {r4, r5, r6, lr}
10118abc lsrs r5, r0, #0x10
10118abe ldr r0, [pc, #0x20] ; 0xc1d76cc0
10118ac0 add.w r1, r5, r5, lsl #1
10118ac4 add.w r4, r0, r1, lsl #2
10118ac8 mov r0, r4
10118aca bl #0x10172f44
10118ace uxtb r0, r5
10118ad0 bl #0x10090682
10118ad4 mov r5, r0
10118ad6 mov r0, r4
10118ad8 bl #0x10172f3e
10118adc mov r0, r5
10118ade pop {r4, r5, r6, pc}
10118ae0 ldr r0, [r0, #0x4c]
10118ae2 stm r1!, {r0, r1, r2, r4, r6, r7}
10118ae4 adr r6, #0x3b0
10118ae6 stm r1!, {r7}
10118ae8 push {r4, lr}
10118aea sub sp, #0x20
10118aec movs r1, #0x1c
10118aee mov r0, sp
10118af0 bl #0x10173018
10118af4 movs r0, #0
10118af6 str r0, [sp, #0x10]
10118af8 movs r1, #0xe
10118afa movs r2, #1
10118afc strd r1, r0, [sp]
