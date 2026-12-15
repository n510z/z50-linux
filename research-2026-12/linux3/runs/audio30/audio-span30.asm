d7600 mov r0, sb
d7602 bl #0x1017223c
d7606 ldr r1, [r0, #4]
d7608 movs r2, #0
d760a mov r4, r0
d760c mov r0, r8
d760e bl #0x10172150
d7612 movs r1, r0
d7614 beq #0x100d7626
d7616 mov r0, r8
d7618 bl #0x1017217e
d761c mov r1, sp
d761e mov r0, sb
d7620 bl #0x101720f8
d7624 b #0x100d7640
d7626 mov r1, r4
d7628 mov r0, r7
d762a bl #0x101720c6
d762e ldr r4, [sp]
d7630 mov r1, sp
d7632 mov r0, sb
d7634 bl #0x101720f8
d7638 mov r1, r4
d763a mov r0, sb
d763c bl #0x1017217e
d7640 adds r5, r5, #1
d7642 cmp r5, r6
d7644 blt #0x100d75fe
d7646 b #0x100d7530
d7648 push.w {r4, r5, r6, r7, r8, lr}
d764c ldr r7, [pc, #0x33c] ; 0xc180591c
d764e movs r4, #0
d7650 mov r6, r0
d7652 add.w r0, r4, r4, lsl #1
d7656 add.w r5, r7, r0, lsl #4
d765a mov r1, r5
d765c ldrh r0, [r5]
d765e uxth r0, r0
d7660 bl #0x101bbf9e
d7664 ldrd r0, r1, [r5, #0x20]
d7668 bl #0x101aeea6
d766c adds r4, r4, #1
d766e cmp r4, #4
d7670 blt #0x100d7652
d7672 ldr r1, [pc, #0x318] ; 0xc180591c
d7674 ldrb r0, [r6]
d7676 subs r1, #0xc
d7678 strb r0, [r1]
d767a pop.w {r4, r5, r6, r7, r8, pc}
d767e push.w {r4, r5, r6, r7, r8, sb, sl, lr}
d7682 movs r4, #0
d7684 movs r0, #0xe8
d7686 bl #0x101bbfb4
d768a ldr r5, [pc, #0x300] ; 0xc180591c
d768c subs r5, #0xc
d768e str r0, [r5, #4]
d7690 bl #0x101d91d6
d7694 ldr r1, [pc, #0x2f8] ; 0x1001c
d7696 ldr r0, [r5, #4]
d7698 bl #0x101d9250
d769c ldr r0, [r5, #4]
d769e bl #0x101d91d8
d76a2 ldr r7, [pc, #0x2e8] ; 0xc180591c
d76a4 movs r6, #1
d76a6 add.w sb, r5, #8
d76aa movw r8, #0x2ff
d76ae mov.w sl, #-1
d76b2 add.w r1, r4, r4, lsl #1
d76b6 add.w r1, r7, r1, lsl #4
d76ba ldr r1, [r1, #0xc]
d76bc str.w r8, [r1, #0x28]
d76c0 ldrb r1, [r5]
d76c2 lsl.w r0, r6, r4
d76c6 uxtb r0, r0
d76c8 tst r1, r0
d76ca beq #0x100d76d6
d76cc ldrb.w r0, [sb, r4]
d76d0 mov r1, sl
d76d2 bl #0x101ab994
d76d6 adds r4, r4, #1
d76d8 uxtb r4, r4
d76da cmp r4, #4
d76dc blo #0x100d76b2
d76de pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
d76e2 bx lr
d76e4 push {r4, r5, r6, lr}
d76e6 ldr r4, [pc, #0x2a4] ; 0xc180591c
d76e8 mov r5, r0
d76ea subs r4, #0xc
d76ec ldr r0, [r4, #4]
d76ee bl #0x101d91d6
d76f2 ldr r1, [r5, #0x10]
d76f4 ldr r0, [r4, #4]
d76f6 bl #0x101d9250
d76fa ldr r0, [r4, #4]
d76fc pop.w {r4, r5, r6, lr}
d7700 b.w #0x101d91d8
d7704 push {r4, r5, r6, lr}
d7706 ldr r4, [pc, #0x284] ; 0xc180591c
d7708 mov r5, r0
d770a subs r4, #0xc
d770c ldr r0, [r4, #4]
d770e bl #0x101d91d6
d7712 ldr r1, [r5, #0x10]
d7714 ldr r0, [r4, #4]
d7716 bl #0x101d9288
d771a ldr r0, [r4, #4]
d771c pop.w {r4, r5, r6, lr}
d7720 b.w #0x101d91d8
d7724 push {r4, r5, r6, lr}
d7726 ldrb r5, [r1, #1]
d7728 movs r3, #0
d772a mov r2, r3
d772c ldrb r4, [r1, #2]
d772e ldrb r6, [r1, #3]
d7730 bfi r2, r5, #0xe, #2
d7734 bfi r2, r4, #8, #6
d7738 cbz r6, #0x100d773e
d773a orr r2, r2, #4
d773e ldrb r4, [r0, #4]
d7740 cmp r4, #3
d7742 bne #0x100d774e
d7744 ldrb r4, [r1, #5]
d7746 cmp r4, #1
d7748 bne #0x100d774e
d774a orr r2, r2, #0x80
d774e ldrb r4, [r1]
d7750 cmp r4, #1
d7752 beq #0x100d776a
d7754 strb r3, [r1, #6]
d7756 bic r2, r2, #2
d775a ldr r4, [r0, #0xc]
d775c str r3, [r4, #0x18]
d775e ldr r3, [r0, #0xc]
d7760 ldrb r1, [r1, #4]
d7762 str r1, [r3, #0x1c]
d7764 ldr r0, [r0, #0xc]
d7766 str r2, [r0]
d7768 pop {r4, r5, r6, pc}
d776a ldrb r3, [r1, #6]
d776c orr r2, r2, #0x22
d7770 ldr r4, [r0, #0xc]
d7772 b #0x100d775c
d7774 ldr r1, [r0, #0xc]
d7776 ldr r1, [r1, #0x14]
d7778 and r1, r1, #0x1f
d777c b #0x100d7796
d777e ldr r2, [r0, #0x18]
d7780 ldr r3, [r0, #0xc]
d7782 ldrb r2, [r2]
d7784 str r2, [r3, #0xc]
d7786 ldr r2, [r0, #0x18]
d7788 adds r2, r2, #1
d778a str r2, [r0, #0x18]
d778c ldr r2, [r0, #0x1c]
d778e subs r2, r2, #1
d7790 str r2, [r0, #0x1c]
d7792 beq #0x100d779a
d7794 adds r1, r1, #1
d7796 cmp r1, #0x10
d7798 blo #0x100d777e
d779a bx lr
d779c push {r4, r5, r6, lr}
d779e mov r5, r1
d77a0 ldr r1, [r0, #0xc]
d77a2 mov r4, r0
d77a4 movw r6, #0x2e7
d77a8 movs r0, #3
d77aa ldr r2, [r1]
d77ac ldr r3, [r1, #4]
d77ae lsls r3, r3, #0x17
d77b0 bpl #0x100d77b6
d77b2 lsls r2, r2, #0x1b
d77b4 bpl #0x100d781c
d77b6 ldrb r0, [r5]
d77b8 strb r0, [r4, #0x14]
d77ba ldr r0, [r5, #4]
d77bc str r0, [r4, #0x18]
d77be ldr r0, [r5, #8]
d77c0 str r0, [r4, #0x1c]
d77c2 ldr r0, [r5, #0xc]
d77c4 str r0, [r4, #0x28]
d77c6 ldr r0, [r5, #0x10]
d77c8 str r0, [r4, #0x2c]
d77ca ldr r0, [r1]
d77cc orr r0, r0, #0x40
d77d0 str r0, [r1]
d77d2 lsls r2, r0, #0x1e
d77d4 bpl #0x100d782a
d77d6 ldrb r1, [r4, #0x14]
d77d8 mov r0, r4
d77da cmp r1, #0
d77dc ldr r1, [r4, #0xc]
d77de ldr r2, [r1]
d77e0 beq #0x100d781e
d77e2 orr r2, r2, #1
d77e6 str r2, [r1]
d77e8 ldr r1, [r0, #0x1c]
d77ea cmp r1, #0x10
d77ec bls #0x100d77f0
d77ee movs r1, #0x10
d77f0 ldr r0, [r4, #0xc]
d77f2 str r1, [r0, #0x14]
d77f4 ldr r0, [r4, #0xc]
d77f6 ldrb r1, [r4, #0x14]
d77f8 ldr r0, [r0]
d77fa cbz r1, #0x100d7800
d77fc ldr r1, [r4, #0x2c]
d77fe cbz r1, #0x100d782a
d7800 orr r0, r0, #0x10
d7804 ldr r1, [r4, #0xc]
d7806 ldr r2, [r1, #0x10]
d7808 str r2, [r1, #0x10]
d780a orr r0, r0, #8
d780e str r0, [r1]
d7810 ldr r0, [r4, #0xc]
d7812 str r6, [r0, #0x24]
d7814 movs r0, #0
d7816 ldr r1, [r4, #0xc]
d7818 ldrh r2, [r5, #2]
d781a str r2, [r1, #8]
d781c pop {r4, r5, r6, pc}
d781e bic r2, r2, #1
d7822 str r2, [r1]
d7824 bl #0x100d7774
d7828 b #0x100d77f4
d782a bic r0, r0, #0x10
d782e b #0x100d7804
d7830 ldr r2, [r0, #0xc]
d7832 movw r1, #0x2ff
d7836 str r1, [r2, #0x28]
d7838 ldr r1, [r0, #0xc]
d783a ldr r2, [r1]
d783c bic r2, r2, #0x10
d7840 orr r2, r2, #0x40
d7844 str r2, [r1]
d7846 ldr r1, [r0, #0xc]
d7848 ldr r0, [r1, #0x10]
d784a str r0, [r1, #0x10]
d784c bx lr
d784e push {r4, r5, r6, r7, lr}
d7850 ldr r1, [r0, #0x1c]
d7852 cmp r1, #0
d7854 beq #0x100d78b4
d7856 ldr r1, [r0, #0xc]
d7858 adds r3, r1, #4
d785a add.w r5, r1, #0xc
d785e ldr r4, [r1, #4]
d7860 ldr r2, [r1]
d7862 add.w r6, r1, #0x28
d7866 add.w r7, r1, #0x14
d786a b #0x100d7886
d786c ldr r4, [r5]
d786e ldr.w ip, [r0, #0x18]
d7872 strb.w r4, [ip]
d7876 ldr r4, [r0, #0x18]
d7878 adds r4, r4, #1
d787a str r4, [r0, #0x18]
d787c ldr r4, [r0, #0x1c]
d787e subs r4, r4, #1
d7880 str r4, [r0, #0x1c]
d7882 beq #0x100d789c
d7884 ldr r4, [r3]
d7886 lsls r4, r4, #0x1a
d7888 bmi #0x100d786c
d788a lsls r3, r2, #0x1e
d788c bpl #0x100d78b4
d788e ldr r0, [r0, #0x1c]
d7890 cmp r0, #0
d7892 beq #0x100d78b4
d7894 cmp r0, #0x10
d7896 bls #0x100d78ac
d7898 movs r0, #0x10
d789a b #0x100d78b2
d789c bic r2, r2, #8
d78a0 str r2, [r1]
d78a2 ldr r3, [r6]
d78a4 orr r3, r3, #2
d78a8 str r3, [r6]
d78aa b #0x100d788a
d78ac bic r2, r2, #0x10
d78b0 str r2, [r1]
d78b2 str r0, [r7]
d78b4 pop {r4, r5, r6, r7, pc}
d78b6 push {r4, r5, r6, lr}
d78b8 mov r4, r0
d78ba ldr r0, [r0, #0xc]
d78bc ldr r5, [r0, #0x10]
d78be str r5, [r0, #0x10]
d78c0 ldr r0, [r4, #0xc]
d78c2 ldr r1, [r0, #0x20]
d78c4 bics r5, r1
d78c6 lsls r1, r5, #0x1e
d78c8 bpl #0x100d78d4
d78ca ldrb r1, [r4, #0x14]
d78cc cbz r1, #0x100d78f2
d78ce mov r0, r4
d78d0 bl #0x100d784e
d78d4 ldr r6, [pc, #0xbc] ; 0x410b0f2b
d78d6 lsrs r0, r5, #2
d78d8 movw r2, #0x2ff
d78dc beq #0x100d792c
d78de ldr r0, [r4, #0xc]
d78e0 str r2, [r0, #0x28]
d78e2 ldr r0, [r4, #0xc]
d78e4 ldr r1, [r0]
d78e6 bic r1, r1, #0x10
d78ea orr r1, r1, #0x40
d78ee str r1, [r0]
d78f0 b #0x100d7958
d78f2 ldr r1, [r4, #0x1c]
d78f4 cbz r1, #0x100d791c
d78f6 mov r0, r4
d78f8 bl #0x100d7774
d78fc ldr r0, [r4, #0x1c]
d78fe cmp r0, #0
d7900 bne #0x100d78d4
d7902 ldr r0, [r4, #0x2c]
d7904 cbnz r0, #0x100d7910
d7906 ldr r0, [r4, #0xc]
d7908 ldr r1, [r0]
d790a bic r1, r1, #0x10
d790e str r1, [r0]
d7910 ldr r0, [r4, #0xc]
d7912 ldr r1, [r0, #0x28]
d7914 orr r1, r1, #2
d7918 str r1, [r0, #0x28]
d791a b #0x100d78d4
d791c ldr r1, [r4, #0x2c]
d791e cmp r1, #0
d7920 bne #0x100d78d4
d7922 ldr r1, [r0]
d7924 bic r1, r1, #0x10
d7928 str r1, [r0]
d792a b #0x100d78d4
d792c lsls r0, r5, #0x1f
d792e beq #0x100d7974
d7930 ldr r1, [r4, #0xc]
d7932 ldrb r3, [r4, #0x14]
d7934 ldr r0, [r1]
d7936 cmp r3, #1
d7938 beq #0x100d7948
d793a ldr r3, [r4, #0x1c]
d793c cmp r3, #0
d793e bne #0x100d7974
d7940 str r2, [r1, #0x28]
d7942 ldr r1, [r4, #0x2c]
d7944 cbz r1, #0x100d796a
d7946 b #0x100d7958
d7948 bic r0, r0, #0x10
d794c str r2, [r1, #0x28]
d794e ldr r1, [r4, #0xc]
d7950 str r0, [r1]
d7952 mov r0, r4
d7954 bl #0x100d784e
d7958 ldr r2, [r4, #0x28]
d795a cmp r2, #0
d795c beq #0x100d7974
d795e ldr r0, [r4, #0x20]
d7960 mov r1, r5
d7962 add r0, r6
d7964 pop.w {r4, r5, r6, lr}
d7968 bx r2
d796a ldr r1, [r4, #0xc]
d796c bic r0, r0, #0x10
d7970 str r0, [r1]
d7972 b #0x100d7958
d7974 pop {r4, r5, r6, pc}
d7976 ldr r0, [pc, #0x14] ; 0xc180591c
d7978 b #0x100d78b6
d797a ldr r0, [pc, #0x10] ; 0xc180591c
d797c adds r0, #0x30
d797e b #0x100d78b6
d7980 ldr r0, [pc, #8] ; 0xc180591c
d7982 adds r0, #0x60
d7984 b #0x100d78b6
d7986 ldr r0, [pc, #4] ; 0xc180591c
d7988 adds r0, #0x90
d798a b #0x100d78b6
d798c ldr r4, [r3, r4]
d798e stm r1!, {r7}
d7990 movs r4, r3
d7992 movs r1, r0
d7994 lsrs r3, r5, #0x1c
d7996 asrs r3, r1
d7998 push {r4, lr}
d799a movs r4, #0
d799c bl #0x100d86f6
d79a0 mov r2, r0
d79a2 ldr r0, [pc, #0x3dc] ; 0x2c080110
d79a4 adds r1, r2, r0
d79a6 ldr r0, [r1]
d79a8 ldr r3, [pc, #0x3d4] ; 0x2c080110
d79aa subs r3, #8
d79ac ldr r2, [r2, r3]
d79ae lsls r3, r2, #0x17
d79b0 bpl #0x100d79b4
d79b2 movs r4, #1
d79b4 lsls r2, r2, #0x16
d79b6 bpl #0x100d79bc
d79b8 orr r4, r4, #8
d79bc lsls r2, r0, #7
d79be bpl #0x100d79c4
d79c0 orr r4, r4, #2
d79c4 lsls r2, r0, #0xf
d79c6 bpl #0x100d79d2
d79c8 orr r4, r4, #4
d79cc bic r0, r0, #0x10000
d79d0 b #0x100d79d6
d79d2 orr r0, r0, #0x10000
d79d6 lsls r2, r0, #6
d79d8 bpl #0x100d79de
d79da orr r4, r4, #0x10
d79de lsls r2, r0, #0xe
d79e0 bpl #0x100d79ec
d79e2 orr r4, r4, #0x20
d79e6 bic r0, r0, #0x20000
d79ea b #0x100d79f0
d79ec orr r0, r0, #0x20000
d79f0 str r0, [r1]
d79f2 mov r0, r4
d79f4 pop {r4, pc}
d79f6 movs r0, #1
d79f8 push {r4, lr}
d79fa bl #0x100d7998
d79fe mov r1, r0
d7a00 ldr r0, [pc, #0x380] ; 0xc1805a4c
d7a02 ldr r2, [r0, #0x18]
d7a04 cmp r2, #0
d7a06 beq #0x100d7a14
d7a08 cmp r1, #0
d7a0a beq #0x100d7a14
d7a0c pop.w {r4, lr}
d7a10 ldr r0, [pc, #0x374] ; 0x410b1500
d7a12 bx r2
d7a14 pop {r4, pc}
d7a16 movs r0, #0
d7a18 push {r4, lr}
d7a1a bl #0x100d7998
d7a1e mov r1, r0
d7a20 ldr r0, [pc, #0x360] ; 0xc1805a4c
d7a22 subs r0, #0x34
d7a24 ldr r2, [r0, #0x18]
d7a26 cmp r2, #0
d7a28 beq #0x100d7a38
d7a2a cmp r1, #0
d7a2c beq #0x100d7a38
d7a2e ldr r0, [pc, #0x358] ; 0x410b1500
d7a30 pop.w {r4, lr}
d7a34 subs r0, #0xff
d7a36 bx r2
d7a38 pop {r4, pc}
d7a3a ldr r1, [pc, #0x348] ; 0xc1805a4c
d7a3c movw r0, #0x108
d7a40 push {r4, lr}
d7a42 subs r1, #0x34
d7a44 bl #0x101bbf9e
d7a48 ldr r1, [pc, #0x338] ; 0xc1805a4c
d7a4a movw r0, #0x109
d7a4e bl #0x101bbf9e
d7a52 ldr r1, [pc, #0x338] ; 0x100d7a17
d7a54 movs r0, #0xa7
d7a56 bl #0x101aeea6
d7a5a pop.w {r4, lr}
d7a5e ldr r1, [pc, #0x330] ; 0x100d79f7
d7a60 movs r0, #0xa8
d7a62 b.w #0x101aeea6
d7a66 bx lr
d7a68 ldr r0, [pc, #0x318] ; 0xc1805a4c
d7a6a subs r0, #0x70
d7a6c ldr r1, [r0, #0x18]
d7a6e bic r1, r1, #2
d7a72 str r1, [r0, #0x18]
d7a74 bx lr
d7a76 ldr r0, [pc, #0x30c] ; 0xc1805a4c
d7a78 subs r0, #0x70
d7a7a ldr r1, [r0, #0x18]
d7a7c bic r1, r1, #1
d7a80 str r1, [r0, #0x18]
d7a82 bx lr
d7a84 ldr r0, [pc, #0x30c] ; 0x2c080000
d7a86 movs r1, #0
d7a88 push {r4, lr}
d7a8a ldr r2, [r0]
d7a8c lsls r2, r2, #0x1f
d7a8e beq #0x100d7a98
d7a90 ldr r2, [r0]
d7a92 bic r2, r2, #1
d7a96 str r2, [r0]
d7a98 ldr r2, [r0]
d7a9a lsls r2, r2, #0x1e
d7a9c bpl #0x100d7aa6
d7a9e ldr r2, [r0]
d7aa0 bic r2, r2, #2
d7aa4 str r2, [r0]
d7aa6 ldr r0, [pc, #0x2dc] ; 0xc1805a4c
d7aa8 subs r0, #0x54
d7aaa add.w r2, r0, #8
d7aae add.w r3, r0, #0x10
d7ab2 str r1, [r0]
d7ab4 str r1, [r0, #4]
d7ab6 str r1, [r2]
d7ab8 str r1, [r2, #4]
d7aba str r1, [r3]
d7abc str r1, [r3, #4]
d7abe bl #0x100d7a76
d7ac2 bl #0x100d7a68
d7ac6 mov.w r4, #-1
d7aca movs r0, #0xa7
d7acc mov r1, r4
d7ace bl #0x101ab994
d7ad2 mov r1, r4
d7ad4 pop.w {r4, lr}
d7ad8 movs r0, #0xa8
d7ada b.w #0x101ab994
d7ade push.w {r4, r5, r6, r7, r8, lr}
d7ae2 ldrb r2, [r0, #4]
d7ae4 movs r7, #1
d7ae6 ldrh r0, [r1]
d7ae8 mov r5, r1
d7aea ldr r4, [pc, #0x298] ; 0xc1805a4c
d7aec sub.w r1, r0, #0x132
d7af0 subs r4, #0x70
d7af2 cbz r2, #0x100d7b30
d7af4 cmp r1, #7
d7af6 add.w r6, r4, #0x2c
d7afa bhi #0x100d7b16
d7afc bl #0x101bbfb4
d7b00 str r0, [r4, #0x10]
d7b02 str r7, [r6]
d7b04 ldrh r0, [r5, #2]
d7b06 sub.w r1, r0, #0x132
d7b0a cmp r1, #7
d7b0c bhi #0x100d7b1a
d7b0e bl #0x101bbfb4
d7b12 str r0, [r4, #0x14]
d7b14 str r7, [r6, #4]
d7b16 ldr r0, [r6]
d7b18 cbz r0, #0x100d7b2a
d7b1a ldr r0, [r4, #0x10]
d7b1c bl #0x10069a16
d7b20 ldr r0, [r6, #4]
d7b22 cbz r0, #0x100d7b2a
d7b24 ldr r0, [r4, #0x14]
d7b26 bl #0x10069a16
d7b2a movs r0, #0
d7b2c pop.w {r4, r5, r6, r7, r8, pc}
d7b30 ldr.w r8, [pc, #0x250] ; 0xc1805a4c
d7b34 cmp r1, #7
d7b36 sub.w r8, r8, #0x54
d7b3a bhi #0x100d7b5a
d7b3c bl #0x101bbfb4
d7b40 str r0, [r4]
d7b42 mov r6, r8
d7b44 str.w r7, [r8]
d7b48 ldrh r0, [r5, #2]
d7b4a sub.w r1, r0, #0x132
d7b4e cmp r1, #7
d7b50 bhi #0x100d7b5a
d7b52 bl #0x101bbfb4
d7b56 str r0, [r4, #4]
d7b58 str r7, [r6, #4]
d7b5a ldrh r0, [r5, #4]
d7b5c ldr r6, [pc, #0x224] ; 0xc1805a4c
d7b5e sub.w r1, r0, #0x132
d7b62 subs r6, #0x4c
d7b64 cmp r1, #7
d7b66 bhi #0x100d7b82
d7b68 bl #0x101bbfb4
d7b6c str r0, [r4, #8]
d7b6e str r7, [r6]
d7b70 ldrh r0, [r5, #6]
d7b72 sub.w r1, r0, #0x132
d7b76 cmp r1, #7
d7b78 bhi #0x100d7b82
d7b7a bl #0x101bbfb4
d7b7e str r0, [r4, #0xc]
d7b80 str r7, [r6, #4]
d7b82 mov r5, r8
d7b84 ldr.w r0, [r8]
d7b88 cbz r0, #0x100d7b9a
d7b8a ldr r0, [r4]
d7b8c bl #0x10069a16
d7b90 ldr r0, [r5, #4]
d7b92 cbz r0, #0x100d7b9a
d7b94 ldr r0, [r4, #4]
d7b96 bl #0x10069a16
d7b9a ldr r0, [r6]
d7b9c cmp r0, #0
d7b9e beq #0x100d7b2a
d7ba0 ldr r0, [r4, #8]
d7ba2 bl #0x10069a16
d7ba6 ldr r0, [r6, #4]
d7ba8 cmp r0, #0
d7baa beq #0x100d7b2a
d7bac ldr r0, [r4, #0xc]
d7bae b #0x100d7b26
d7bb0 push {r4, r5, r6, lr}
d7bb2 movs r4, #0
d7bb4 mov r5, r0
d7bb6 ldrb r0, [r0, #4]
d7bb8 bl #0x100d86f6
d7bbc ldr r1, [pc, #0x1c0] ; 0x2c080110
d7bbe adds r1, r1, #4
d7bc0 add r1, r0
d7bc2 ldr r0, [r1]
d7bc4 bic r0, r0, #0x80000000
d7bc8 str r0, [r1]
d7bca ldrb r0, [r5, #4]
d7bcc ldr r5, [pc, #0x1b4] ; 0xc1805a4c
d7bce subs r5, #0x70
d7bd0 cbz r0, #0x100d7bf2
d7bd2 add.w r6, r5, #0x2c
d7bd6 ldr r0, [r6]
d7bd8 cbz r0, #0x100d7bee
d7bda ldr r0, [r5, #0x10]
d7bdc bl #0x10069a18
d7be0 str r4, [r6]
d7be2 ldr r0, [r6, #4]
d7be4 cbz r0, #0x100d7bee
d7be6 ldr r0, [r5, #0x14]
d7be8 bl #0x10069a18
d7bec str r4, [r6, #4]
d7bee movs r0, #0
d7bf0 pop {r4, r5, r6, pc}
d7bf2 ldr r6, [pc, #0x190] ; 0xc1805a4c
d7bf4 subs r6, #0x54
d7bf6 ldr r0, [r6]
d7bf8 cbz r0, #0x100d7c0e
d7bfa ldr r0, [r5]
d7bfc bl #0x10069a18
d7c00 str r4, [r6]
d7c02 ldr r0, [r6, #4]
d7c04 cbz r0, #0x100d7c0e
d7c06 ldr r0, [r5, #4]
d7c08 bl #0x10069a18
d7c0c str r4, [r6, #4]
d7c0e ldr r6, [pc, #0x174] ; 0xc1805a4c
d7c10 subs r6, #0x4c
d7c12 ldr r0, [r6]
d7c14 cmp r0, #0
d7c16 beq #0x100d7bee
d7c18 ldr r0, [r5, #8]
d7c1a bl #0x10069a18
d7c1e str r4, [r6]
d7c20 ldr r0, [r6, #4]
d7c22 cmp r0, #0
d7c24 beq #0x100d7bee
d7c26 ldr r0, [r5, #0xc]
d7c28 b #0x100d7be8
d7c2a push {r4, lr}
d7c2c ldrb r0, [r0, #4]
d7c2e mov r4, r1
d7c30 bl #0x100d86f6
d7c34 ldr r1, [pc, #0x148] ; 0x2c080110
d7c36 adds r1, r1, #4
d7c38 adds r2, r0, r1
d7c3a ldr r0, [r2]
d7c3c bfi r0, r4, #0x1f, #1
d7c40 str r0, [r2]
d7c42 movs r0, #0
d7c44 pop {r4, pc}
d7c46 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
d7c4a ldrb r0, [r0, #4]
d7c4c mov r4, r1
d7c4e bl #0x100d86f6
d7c52 ldr r1, [pc, #0x12c] ; 0x2c080110
d7c54 subs r1, #8
d7c56 adds r5, r0, r1
d7c58 mov sb, r5
d7c5a ldr.w sl, [r5]
d7c5e adds r1, r1, #4
d7c60 adds r2, r0, r1
d7c62 ldr.w r8, [r2]
d7c66 ldr r1, [pc, #0x118] ; 0x2c080110
d7c68 adds r1, #8
d7c6a adds r3, r0, r1
d7c6c ldr r0, [r3]
d7c6e ldrb r6, [r4, #2]
d7c70 ldrb r5, [r4, #6]
d7c72 ldrb r1, [r4, #7]
d7c74 bfi r8, r6, #0x19, #1
d7c78 ldrb r7, [r4, #4]
d7c7a ldrb.w lr, [r4]
d7c7e bfi r8, r5, #0x13, #1
d7c82 ldrb r6, [r4, #1]
d7c84 ldrb r5, [r4, #5]
d7c86 bfi r0, r7, #0x11, #1
d7c8a bfi r8, r1, #0x12, #1
d7c8e mov r1, sl
d7c90 ldrb.w ip, [r4, #9]
d7c94 ldrb r7, [r4, #3]
d7c96 bfi r1, lr, #0x1f, #1
d7c9a ldrb r4, [r4, #8]
d7c9c bfi r0, r5, #0, #1
d7ca0 bfi r1, r6, #0x18, #7
d7ca4 bfi r8, ip, #0x1b, #1
d7ca8 bfi r0, r4, #0x18, #2
d7cac orr r4, r8, #0x4800000
d7cb0 bfi r1, r7, #1, #1
d7cb4 str.w r1, [sb]
d7cb8 str r4, [r2]
d7cba str r0, [r3]
d7cbc movs r0, #0
d7cbe pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
d7cc2 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
d7cc6 mov r4, r1
d7cc8 mov r5, r0
d7cca ldrb r0, [r0, #4]
d7ccc bl #0x100d86f6
d7cd0 ldrb r1, [r5, #4]
d7cd2 cbnz r1, #0x100d7d40
d7cd4 ldr r1, [pc, #0xa8] ; 0x2c080110
d7cd6 subs r1, #8
d7cd8 add r1, r0
d7cda mov sb, r1
d7cdc ldr.w r8, [r1]
d7ce0 ldr r1, [pc, #0x9c] ; 0x2c080110
d7ce2 subs r1, r1, #4
d7ce4 adds r2, r0, r1
d7ce6 ldr r1, [r2]
d7ce8 ldr r3, [pc, #0x94] ; 0x2c080110
d7cea adds r3, #8
d7cec add r3, r0
d7cee ldr r0, [r3]
d7cf0 ldrb.w lr, [r4, #2]
d7cf4 ldrb.w ip, [r4, #6]
d7cf8 ldrb r6, [r4, #7]
d7cfa bfi r1, lr, #0x18, #1
d7cfe ldrb r5, [r4]
d7d00 ldrb.w lr, [r4, #3]
d7d04 bfi r1, ip, #0x11, #1
d7d08 ldrb.w ip, [r4, #1]
d7d0c bfi r8, r5, #0x17, #1
d7d10 ldrb r7, [r4, #9]
d7d12 bfi r1, r6, #0x10, #1
d7d16 ldrb r6, [r4, #5]
d7d18 bfi r0, lr, #0x10, #1
d7d1c ldrb r5, [r4, #4]
d7d1e ldrb r4, [r4, #8]
d7d20 bfi r8, ip, #0x10, #4
d7d24 bfi r0, r6, #8, #1
d7d28 bfi r1, r7, #0x1b, #1
d7d2c bfi r0, r4, #0x1c, #2
d7d30 orr r4, r1, #0x4800000
d7d34 bfi r8, r5, #0, #1
d7d38 str.w r8, [sb]
d7d3c str r4, [r2]
d7d3e str r0, [r3]
d7d40 movs r0, #0
d7d42 b #0x100d7cbe
d7d44 push {r4, r5, r6, lr}
d7d46 ldrb r0, [r0, #4]
d7d48 mov r4, r1
d7d4a bl #0x100d86f6
d7d4e ldr r1, [pc, #0x30] ; 0x2c080110
d7d50 adds r1, r1, #4
d7d52 add r0, r1
d7d54 ldr r1, [r0]
d7d56 bic r1, r1, #0x40000000
d7d5a str r1, [r0]
d7d5c ldr r2, [r0]
d7d5e ldrb r5, [r4]
d7d60 ldrb r1, [r4, #1]
d7d62 ldrb r3, [r4, #2]
d7d64 bfi r2, r5, #0x18, #5
d7d68 bfi r2, r1, #0x12, #3
d7d6c bfi r2, r3, #0x10, #2
d7d70 str r2, [r0]
d7d72 ldr r1, [r0]
d7d74 orr r1, r1, #0x40000000
d7d78 str r1, [r0]
d7d7a movs r0, #0
d7d7c pop {r4, r5, r6, pc}
d7d7e movs r0, r0
d7d80 lsls r0, r2, #4
d7d82 cmp r4, #8
d7d84 ldrh r4, [r1, r1]
d7d86 stm r1!, {r7}
d7d88 asrs r0, r0, #0x14
d7d8a asrs r3, r1
d7d8c ldrb r7, [r2, #8]
d7d8e asrs r5, r1, #0x20
d7d90 ldrb r7, [r6, #7]
d7d92 asrs r5, r1, #0x20
d7d94 movs r0, r0
d7d96 cmp r4, #8
d7d98 push.w {r4, r5, r6, r7, r8, lr}
d7d9c sub sp, #0x18
d7d9e mov r4, r1
d7da0 movs r6, #0
d7da2 mov r8, r0
d7da4 add r7, sp, #0x10
d7da6 str r6, [sp]
d7da8 str r6, [sp, #4]
d7daa str r6, [sp, #8]
d7dac str r6, [sp, #0xc]
d7dae strb.w r6, [sp, #0x10]
d7db2 ldr r5, [pc, #0x3f8] ; 0xc1805a80
d7db4 mov r0, r6
d7db6 ldrb r3, [r1]
d7db8 rsb r2, r0, r0, lsl #3
d7dbc ldrb r1, [r5, r2]
d7dbe cmp r1, r3
d7dc0 bne #0x100d7e56
d7dc2 add r2, r5
d7dc4 ldrb.w ip, [r4, #1]
d7dc8 ldrb.w lr, [r2, #1]
d7dcc cmp lr, ip
d7dce bne #0x100d7e56
d7dd0 ldrb r2, [r2, #2]
d7dd2 ldrb.w ip, [r4, #2]
d7dd6 cmp r2, ip
d7dd8 bne #0x100d7e56
d7dda strb r0, [r7]
d7ddc ldrb.w r0, [sp, #0x10]
d7de0 rsb r0, r0, r0, lsl #3
d7de4 add r0, r5
d7de6 ldrb r1, [r0, #3]
d7de8 strb.w r1, [sp, #0xc]
d7dec ldrb r1, [r0, #4]
d7dee strb.w r1, [sp, #0xd]
d7df2 add r1, sp, #0xc
d7df4 ldrb r0, [r0, #5]
d7df6 strb.w r0, [sp, #0xe]
d7dfa mov r0, r8
d7dfc bl #0x100d7d44
d7e00 ldrb.w r1, [sp, #0x10]
d7e04 movs r0, #1
d7e06 rsb r1, r1, r1, lsl #3
d7e0a add r1, r5
d7e0c ldrb r2, [r1, #1]
d7e0e cmp r2, #1
d7e10 beq #0x100d7e64
d7e12 strb.w r6, [sp, #3]
d7e16 ldrb r2, [r4, #3]
d7e18 strb.w r2, [sp]
d7e1c ldrb r1, [r1, #6]
d7e1e strb.w r1, [sp, #1]
d7e22 mov r1, sp
d7e24 strb.w r0, [sp, #2]
d7e28 ldrb r0, [r4, #4]
d7e2a strb.w r0, [sp, #4]
d7e2e ldrb r0, [r4, #5]
d7e30 strb.w r0, [sp, #5]
d7e34 ldrb r0, [r4, #6]
d7e36 strb.w r0, [sp, #6]
d7e3a ldrb r0, [r4, #7]
d7e3c strb.w r0, [sp, #7]
d7e40 ldrb r0, [r4, #8]
d7e42 strb.w r0, [sp, #8]
d7e46 ldrb r0, [r4, #9]
d7e48 strb.w r0, [sp, #9]
d7e4c mov r0, r8
d7e4e bl #0x100d7c46
d7e52 add sp, #0x18
d7e54 b #0x100d7b2c
d7e56 cmp r1, #0xd
d7e58 beq #0x100d7e60
d7e5a adds r0, r0, #1
d7e5c uxtb r0, r0
d7e5e b #0x100d7db8
d7e60 movs r0, #1
d7e62 b #0x100d7e52
d7e64 strb.w r0, [sp, #3]
d7e68 b #0x100d7e16
d7e6a push.w {r4, r5, r6, r7, r8, lr}
d7e6e sub sp, #0x18
d7e70 mov r8, r0
d7e72 movs r6, #0
d7e74 mov r4, r1
d7e76 movs r0, #1
d7e78 str r6, [sp]
d7e7a str r6, [sp, #4]
d7e7c str r6, [sp, #8]
d7e7e str r6, [sp, #0xc]
d7e80 strb.w r6, [sp, #0x10]
d7e84 ldrb.w r1, [r8, #4]
d7e88 cmp r1, #0
d7e8a bne #0x100d7e52
d7e8c ldr r5, [pc, #0x320] ; 0xc1805c24
d7e8e movs r0, #0
d7e90 ldrb r3, [r4]
d7e92 add r7, sp, #0x10
d7e94 rsb r2, r0, r0, lsl #3
d7e98 ldrb r1, [r5, r2]
d7e9a cmp r1, r3
d7e9c bne #0x100d7f30
d7e9e add r2, r5
d7ea0 ldrb.w ip, [r4, #1]
d7ea4 ldrb.w lr, [r2, #1]
d7ea8 cmp lr, ip
d7eaa bne #0x100d7f30
d7eac ldrb r2, [r2, #2]
d7eae ldrb.w ip, [r4, #2]
d7eb2 cmp r2, ip
d7eb4 bne #0x100d7f30
d7eb6 strb r0, [r7]
d7eb8 ldrb.w r0, [sp, #0x10]
d7ebc rsb r0, r0, r0, lsl #3
d7ec0 add r0, r5
d7ec2 ldrb r1, [r0, #3]
d7ec4 strb.w r1, [sp, #0xc]
d7ec8 ldrb r1, [r0, #4]
d7eca strb.w r1, [sp, #0xd]
d7ece add r1, sp, #0xc
d7ed0 ldrb r0, [r0, #5]
d7ed2 strb.w r0, [sp, #0xe]
d7ed6 mov r0, r8
d7ed8 bl #0x100d7d44
d7edc ldrb.w r1, [sp, #0x10]
d7ee0 movs r0, #1
d7ee2 rsb r1, r1, r1, lsl #3
d7ee6 add r1, r5
d7ee8 ldrb r2, [r1, #1]
d7eea cmp r2, #1
d7eec beq #0x100d7f3e
d7eee strb.w r6, [sp, #4]
d7ef2 ldrb r2, [r4, #3]
d7ef4 strb.w r2, [sp]
d7ef8 ldrb r1, [r1, #6]
d7efa strb.w r1, [sp, #1]
d7efe mov r1, sp
d7f00 strb.w r0, [sp, #2]
d7f04 ldrb r0, [r4, #4]
d7f06 strb.w r0, [sp, #3]
d7f0a ldrb r0, [r4, #5]
d7f0c strb.w r0, [sp, #5]
d7f10 ldrb r0, [r4, #6]
d7f12 strb.w r0, [sp, #6]
d7f16 ldrb r0, [r4, #7]
d7f18 strb.w r0, [sp, #7]
d7f1c ldrb r0, [r4, #8]
d7f1e strb.w r0, [sp, #8]
d7f22 ldrb r0, [r4, #9]
d7f24 strb.w r0, [sp, #9]
d7f28 mov r0, r8
d7f2a bl #0x100d7cc2
d7f2e b #0x100d7e52
d7f30 cmp r1, #0xd
d7f32 beq #0x100d7f3a
d7f34 adds r0, r0, #1
d7f36 uxtb r0, r0
d7f38 b #0x100d7e94
d7f3a movs r0, #1
d7f3c b #0x100d7e52
d7f3e strb.w r0, [sp, #4]
d7f42 b #0x100d7ef2
d7f44 push {r4, lr}
d7f46 ldrb r0, [r0, #4]
d7f48 bl #0x100d86f6
d7f4c ldr r1, [pc, #0x264] ; 0x2c080108
d7f4e add r0, r1
d7f50 ldr r1, [r0]
d7f52 orr r1, r1, #0x2000
d7f56 str r1, [r0]
d7f58 movs r0, #0
d7f5a pop {r4, pc}
d7f5c push {r4, lr}
d7f5e ldrb r0, [r0, #4]
d7f60 bl #0x100d86f6
d7f64 ldr r1, [pc, #0x24c] ; 0x2c080108
d7f66 add r0, r1
d7f68 ldr r1, [r0]
d7f6a bic r1, r1, #0x2000
d7f6e str r1, [r0]
d7f70 ldr r1, [r0]
d7f72 lsls r1, r1, #0x12
d7f74 bmi #0x100d7f70
d7f76 movs r0, #0
d7f78 pop {r4, pc}
d7f7a push {r4, lr}
d7f7c mov r4, r0
d7f7e ldrb r0, [r0, #4]
d7f80 bl #0x100d86f6
d7f84 ldrb r1, [r4, #4]
d7f86 cbnz r1, #0x100d7f94
d7f88 ldr r1, [pc, #0x228] ; 0x2c080108
d7f8a add r0, r1
d7f8c ldr r1, [r0]
d7f8e orr r1, r1, #0x1000
d7f92 str r1, [r0]
d7f94 movs r0, #0
d7f96 pop {r4, pc}
d7f98 push {r4, lr}
d7f9a mov r4, r0
d7f9c ldrb r0, [r0, #4]
d7f9e bl #0x100d86f6
d7fa2 ldrb r1, [r4, #4]
d7fa4 cbnz r1, #0x100d7fb8
d7fa6 ldr r1, [pc, #0x20c] ; 0x2c080108
d7fa8 add r0, r1
d7faa ldr r1, [r0]
d7fac bic r1, r1, #0x1000
d7fb0 str r1, [r0]
d7fb2 ldr r1, [r0]
d7fb4 lsls r1, r1, #0x13
d7fb6 bmi #0x100d7fb2
d7fb8 movs r0, #0
d7fba pop {r4, pc}
d7fbc push.w {r4, r5, r6, r7, r8, lr}
d7fc0 mov r4, r1
d7fc2 mov r5, r0
d7fc4 ldrb r0, [r0, #4]
d7fc6 bl #0x100d86f6
d7fca ldr r1, [pc, #0x1e8] ; 0x2c080108
d7fcc adds r1, #8
d7fce adds r6, r0, r1
d7fd0 ldr r2, [r6]
d7fd2 ldr r1, [pc, #0x1e0] ; 0x2c080108
d7fd4 adds r1, #0x38
d7fd6 add r1, r0
d7fd8 ldr r3, [r1]
d7fda ldr r7, [pc, #0x1d8] ; 0x2c080108
d7fdc adds r7, #0x40
d7fde add r7, r0
d7fe0 mov r8, r7
d7fe2 ldr r0, [r7]
d7fe4 ldrb.w lr, [r4]
d7fe8 ldrb.w ip, [r4, #1]
d7fec ldrh r7, [r4, #0xc]
d7fee bfi r2, lr, #0x1e, #2
d7ff2 str r2, [r6]
d7ff4 bfi r3, ip, #8, #1
d7ff8 bfi r0, r7, #0, #0x10
d7ffc str r3, [r1]
d7ffe str.w r0, [r8]
d8002 ldr r0, [r4, #4]
d8004 str r0, [r5, #0x1c]
d8006 ldr r0, [r4, #8]
d8008 cbz r0, #0x100d8012
d800a ldrb r1, [r4, #1]
d800c cmp r1, #1
d800e bne #0x100d8012
d8010 str r0, [r5, #0x20]
d8012 movs r0, #0
d8014 b #0x100d7b2c
d8016 push.w {r4, r5, r6, r7, r8, lr}
d801a mov r4, r1
d801c mov r5, r0
d801e ldrb r0, [r0, #4]
d8020 bl #0x100d86f6
d8024 ldrb r1, [r5, #4]
d8026 cbnz r1, #0x100d8060
d8028 ldr r1, [pc, #0x188] ; 0x2c080108
d802a adds r1, #8
d802c adds r6, r0, r1
d802e ldr r2, [r6]
d8030 ldr r1, [pc, #0x180] ; 0x2c080108
d8032 adds r1, #0x38
d8034 add r1, r0
d8036 ldr r3, [r1]
d8038 ldr r7, [pc, #0x178] ; 0x2c080108
d803a adds r7, #0x3c
d803c add r7, r0
d803e mov r8, r7
d8040 ldr r0, [r7]
d8042 ldrb.w lr, [r4]
d8046 ldrb.w ip, [r4, #1]
d804a ldrh r7, [r4, #0xc]
d804c bfi r2, lr, #0x1e, #2
d8050 str r2, [r6]
d8052 bfi r3, ip, #0, #1
d8056 bfi r0, r7, #0, #0x10
d805a str r3, [r1]
d805c str.w r0, [r8]
d8060 ldr r0, [r4, #4]
d8062 str r0, [r5, #0x24]
d8064 ldr r0, [r4, #8]
d8066 cbz r0, #0x100d8070
d8068 ldrb r1, [r4, #1]
d806a cmp r1, #1
d806c bne #0x100d8070
d806e str r0, [r5, #0x28]
d8070 movs r0, #0
d8072 b #0x100d7b2c
d8074 ldr r2, [pc, #0x134] ; 0xc1805a80
d8076 subs r2, #0x34
d8078 ldr r2, [r2, #0x1c]
d807a cmp r2, #0
d807c beq #0x100d8080
d807e bx r2
d8080 bx lr
d8082 ldr r2, [pc, #0x128] ; 0xc1805a80
d8084 subs r2, #0x68
d8086 ldr r2, [r2, #0x1c]
d8088 cmp r2, #0
d808a beq #0x100d808e
d808c bx r2
d808e bx lr
d8090 push {r4, r5, r6, r7, lr}
d8092 movs r5, #0
d8094 mov.w r6, #-1
d8098 ldr.w ip, [sp, #0x14]
d809c ldrd lr, r4, [sp, #0x18]
d80a0 strb r1, [r0]
d80a2 strb r5, [r0, #1]
d80a4 strb r5, [r0, #2]
d80a6 add.w r7, r6, r4, lsr #2
d80aa strh r7, [r0, #4]
d80ac movs r6, #2
d80ae strb r6, [r0, #6]
d80b0 strb r6, [r0, #7]
d80b2 movs r4, #1
d80b4 strb r2, [r0, #8]
d80b6 strb r3, [r0, #9]
d80b8 strb r4, [r0, #0xa]
d80ba strb r4, [r0, #0xb]
d80bc strb r4, [r0, #0xc]
d80be strd ip, lr, [r0, #0x10]
d80c2 pop {r4, r5, r6, r7, pc}
d80c4 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
d80c8 movs r7, #0
d80ca mov r5, r3
d80cc mov r8, r2
d80ce mov sb, r1
d80d0 mov r6, r0
d80d2 ldrb r0, [r0, #4]
d80d4 mov r4, r7
d80d6 bl #0x100d86f6
d80da ldr r1, [pc, #0xd8] ; 0x2c080108
d80dc str r7, [r5]
d80de ldr r1, [r0, r1]
d80e0 ldr r2, [pc, #0xd0] ; 0x2c080108
d80e2 adds r2, #8
d80e4 ldr r0, [r0, r2]
d80e6 lsls r1, r1, #0x10
d80e8 bmi #0x100d80ee
d80ea lsls r0, r0, #2
d80ec bpl #0x100d80fc
d80ee mov r3, r5
d80f0 mov r2, r8
d80f2 mov r1, sb
d80f4 mov r0, r6
d80f6 bl #0x100d8782
d80fa b #0x100d8108
d80fc mov r3, r5
d80fe mov r2, r8
d8100 mov r1, sb
d8102 mov r0, r6
d8104 bl #0x100d8704
d8108 mov r0, r4
d810a b #0x100d7cbe
d810c ldr r2, [pc, #0x9c] ; 0xc1805a80
d810e subs r2, #0x68
d8110 ldr r2, [r2, #0x24]
d8112 cmp r2, #0
d8114 beq #0x100d8118
d8116 bx r2
d8118 bx lr
d811a push.w {r4, r5, r6, r7, r8, sb, sl, lr}
d811e movs r7, #0
d8120 mov r6, r3
d8122 mov r8, r2
d8124 mov sb, r1
d8126 mov r4, r0
d8128 ldrb r0, [r0, #4]
d812a mov r5, r7
d812c bl #0x100d86f6
d8130 ldrb r1, [r4, #4]
d8132 cbnz r1, #0x100d8162
d8134 ldr r1, [pc, #0x7c] ; 0x2c080108
d8136 str r7, [r6]
d8138 ldr r1, [r0, r1]
d813a ldr r2, [pc, #0x78] ; 0x2c080108
d813c adds r2, #8
d813e ldr r0, [r0, r2]
d8140 lsls r1, r1, #0x11
d8142 bmi #0x100d8148
d8144 lsls r0, r0, #3
d8146 bpl #0x100d8156
d8148 mov r3, r6
d814a mov r2, r8
d814c mov r1, sb
d814e mov r0, r4
d8150 bl #0x100d8890
d8154 b #0x100d8162
d8156 mov r3, r6
d8158 mov r2, r8
d815a mov r1, sb
d815c mov r0, r4
d815e bl #0x100d880c
d8162 mov r0, r5
d8164 b #0x100d7cbe
d8166 push {r4, r5, r6, r7, lr}
d8168 sub sp, #0x24
d816a mov r5, r3
d816c mov r6, r2
d816e mov r7, r1
d8170 movs r1, #0x18
d8172 mov r4, r0
d8174 add r0, sp, #0xc
d8176 bl #0x10173018
d817a ldrb r0, [r4, #4]
d817c movs r1, #3
d817e str r5, [r4, #8]
d8180 cbz r0, #0x100d8184
d8182 movs r1, #7
d8184 str r7, [sp]
d8186 movs r3, #1
d8188 movs r2, #0
d818a strd r6, r5, [sp, #4]
d818e add r0, sp, #0xc
d8190 bl #0x100d8090
d8194 ldrb r0, [r4, #4]
d8196 ldr r4, [pc, #0x14] ; 0xc1805a80
d8198 subs r4, #0xa4
d819a cbz r0, #0x100d81c4
d819c ldr r2, [pc, #0x18] ; 0x100d8075
d819e add r1, sp, #0xc
d81a0 ldr r0, [r4, #0x10]
d81a2 bl #0x10069ab2
d81a6 ldr r0, [r4, #0x10]
d81a8 movs r1, #0
d81aa b #0x100d81bc
d81ac ldrh r0, [r0, r2]
d81ae stm r1!, {r7}
d81b0 ldrb r4, [r4, r0]
d81b2 stm r1!, {r7}
d81b4 lsls r0, r1, #4
d81b6 cmp r4, #8
d81b8 strh r5, [r6, #2]
d81ba asrs r5, r1, #0x20
d81bc bl #0x10069b80
d81c0 add sp, #0x24
d81c2 pop {r4, r5, r6, r7, pc}
d81c4 ldr r2, [pc, #0x3dc] ; 0x100d8083
d81c6 add r1, sp, #0xc
d81c8 ldr r0, [r4]
d81ca bl #0x10069ab2
d81ce ldr r0, [r4]
d81d0 movs r1, #0
d81d2 b #0x100d81aa
d81d4 ldr r2, [pc, #0x3d0] ; 0xc1805a4c
d81d6 ldr r2, [r2, #0x20]
d81d8 cmp r2, #0
d81da beq #0x100d81de
d81dc bx r2
d81de bx lr
d81e0 ldr r2, [pc, #0x3c4] ; 0xc1805a4c
d81e2 subs r2, #0x34
d81e4 ldr r2, [r2, #0x20]
d81e6 cmp r2, #0
d81e8 beq #0x100d81ec
d81ea bx r2
d81ec bx lr
d81ee push {r4, r5, r6, r7, lr}
d81f0 sub sp, #0x24
d81f2 mov r5, r3
d81f4 mov r6, r2
d81f6 mov r7, r1
d81f8 movs r1, #0x18
d81fa mov r4, r0
d81fc add r0, sp, #0xc
d81fe bl #0x10173018
d8202 ldrb r0, [r4, #4]
d8204 str r5, [r4, #0xc]
d8206 cbz r0, #0x100d823c
d8208 movs r1, #8
d820a str r7, [sp]
d820c movs r3, #1
d820e movs r2, #0
d8210 strd r6, r5, [sp, #4]
d8214 add r0, sp, #0xc
d8216 bl #0x100d8090
d821a ldrb r0, [r4, #4]
d821c ldr r4, [pc, #0x388] ; 0xc1805a4c
d821e subs r4, #0x70
d8220 cbz r0, #0x100d8240
d8222 movs r0, #8
d8224 strb.w r0, [sp, #0xc]
d8228 ldr r2, [pc, #0x380] ; 0x100d81d5
d822a add r1, sp, #0xc
d822c ldr r0, [r4, #0x14]
d822e bl #0x10069ab2
d8232 ldr r0, [r4, #0x14]
d8234 movs r1, #0
d8236 bl #0x10069b80
d823a b #0x100d81c0
d823c movs r1, #4
d823e b #0x100d820a
d8240 movs r0, #4
d8242 strb.w r0, [sp, #0xc]
d8246 ldr r2, [pc, #0x368] ; 0x100d81e1
d8248 add r1, sp, #0xc
d824a ldr r0, [r4, #4]
d824c bl #0x10069ab2
d8250 ldr r0, [r4, #4]
d8252 movs r1, #0
d8254 b #0x100d8236
d8256 push {r4, r5, r6, r7, lr}
d8258 sub sp, #0x24
d825a mov r4, r3
d825c mov r6, r2
d825e mov r7, r1
d8260 movs r1, #0x18
d8262 mov r5, r0
d8264 add r0, sp, #0xc
d8266 bl #0x10173018
d826a ldrb r0, [r5, #4]
d826c str r4, [r5, #0x10]
d826e cmp r0, #0
d8270 bne #0x100d81c0
d8272 str r7, [sp]
d8274 movs r1, #5
d8276 movs r3, #0
d8278 movs r2, #1
d827a strd r6, r4, [sp, #4]
d827e add r0, sp, #0xc
d8280 bl #0x100d8090
d8284 ldr r4, [pc, #0x320] ; 0xc1805a4c
d8286 add r1, sp, #0xc
d8288 ldr r2, [pc, #0x328] ; 0x100d810d
d828a subs r4, #0x70
d828c ldr r0, [r4, #8]
d828e bl #0x10069ab2
d8292 ldr r0, [r4, #8]
d8294 movs r1, #0
d8296 bl #0x10069b80
d829a b #0x100d81c0
d829c ldr r2, [pc, #0x308] ; 0xc1805a4c
d829e subs r2, #0x34
d82a0 ldr r2, [r2, #0x28]
d82a2 cmp r2, #0
d82a4 beq #0x100d82a8
d82a6 bx r2
d82a8 bx lr
d82aa push {r4, r5, r6, r7, lr}
d82ac sub sp, #0x24
d82ae mov r4, r3
d82b0 mov r6, r2
d82b2 mov r7, r1
d82b4 movs r1, #0x18
d82b6 mov r5, r0
d82b8 add r0, sp, #0xc
d82ba bl #0x10173018
d82be ldrb r0, [r5, #4]
d82c0 str r4, [r5, #0x14]
d82c2 cmp r0, #0
d82c4 bne #0x100d82ee
d82c6 str r7, [sp]
d82c8 movs r1, #6
d82ca movs r3, #0
d82cc movs r2, #1
d82ce strd r6, r4, [sp, #4]
d82d2 add r0, sp, #0xc
d82d4 bl #0x100d8090
d82d8 ldr r4, [pc, #0x2cc] ; 0xc1805a4c
d82da add r1, sp, #0xc
d82dc ldr r2, [pc, #0x2d8] ; 0x100d829d
d82de subs r4, #0x70
d82e0 ldr r0, [r4, #0xc]
d82e2 bl #0x10069ab2
d82e6 ldr r0, [r4, #0xc]
d82e8 movs r1, #0
d82ea bl #0x10069b80
d82ee b #0x100d81c0
d82f0 push.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, lr}
d82f4 movs r7, #0
d82f6 mov r4, r0
d82f8 str r7, [sp]
d82fa str r7, [sp, #4]
d82fc ldrb r0, [r0, #4]
d82fe bl #0x100d86f6
d8302 mov r5, r0
d8304 ldrb r0, [r4, #4]
d8306 str r7, [r4, #0x1c]
d8308 ldr r6, [r4, #8]
d830a str r7, [r4, #0x20]
d830c ldr r7, [r4, #0xc]
d830e ldr r4, [pc, #0x298] ; 0xc1805a4c
d8310 ldr.w r8, [pc, #0x2a8] ; 0x2c080108
d8314 ldr.w sb, [pc, #0x2a8] ; 0x2c080110
d8318 subs r4, #0x70
d831a cbz r0, #0x100d835c
d831c ldr r0, [r4, #0x10]
d831e bl #0x10069bc8
d8322 ldr r0, [r4, #0x14]
d8324 bl #0x10069bc8
d8328 add.w r0, r5, r8
d832c ldr r2, [r0]
d832e add.w r1, r5, sb
d8332 ldr r3, [r1]
d8334 bic r5, r2, #0x2000
d8338 bic r2, r3, #0x20000000
d833c bic r3, r5, #0x8000
d8340 str r3, [r0]
d8342 str r2, [r1]
d8344 mov r1, sp
d8346 ldr r0, [r4, #0x10]
d8348 bl #0x10069bba
d834c ldr r0, [r4, #0x14]
d834e add r1, sp, #4
d8350 bl #0x10069bba
d8354 ldrb.w r0, [sp, #1]
d8358 cbnz r0, #0x100d8398
d835a b #0x100d8392
d835c ldr r0, [r4]
d835e bl #0x10069bc8
d8362 ldr r0, [r4, #4]
d8364 bl #0x10069bc8
d8368 add.w r0, r5, r8
d836c ldr r2, [r0]
d836e add.w r1, r5, sb
d8372 ldr r3, [r1]
d8374 bic r5, r2, #0x2000
d8378 bic r2, r3, #0x20000000
d837c bic r3, r5, #0x8000
d8380 str r3, [r0]
d8382 str r2, [r1]
d8384 mov r1, sp
d8386 ldr r0, [r4]
d8388 bl #0x10069bba
d838c ldr r0, [r4, #4]
d838e add r1, sp, #4
d8390 b #0x100d8350
d8392 ldrh.w r1, [sp, #2]
d8396 cbz r1, #0x100d83a8
d8398 ldrh.w r1, [sp, #2]
d839c adds r0, r0, #1
d839e adds r1, r1, #1
d83a0 muls r0, r1, r0
d83a2 rsbs r0, r0, #0
d83a4 add.w r6, r6, r0, lsl #2
d83a8 ldrb.w r0, [sp, #5]
d83ac cbnz r0, #0x100d83b4
d83ae ldrh.w r1, [sp, #6]
d83b2 cbz r1, #0x100d83c4
d83b4 ldrh.w r1, [sp, #6]
d83b8 adds r0, r0, #1
d83ba adds r1, r1, #1
d83bc muls r0, r1, r0
d83be rsbs r0, r0, #0
d83c0 add.w r7, r7, r0, lsl #2
d83c4 adds r0, r6, r7
d83c6 pop.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, pc}
d83ca push.w {r2, r3, r4, r5, r6, r7, r8, sb, sl, lr}
d83ce mov.w sb, #0
d83d2 ldr.w r8, [pc, #0x1ec] ; 0x2c080110
d83d6 mov r4, r0
d83d8 mov r6, sb
d83da str.w sb, [sp]
d83de add.w r8, r8, #0xc
d83e2 str.w sb, [sp, #4]
d83e6 mov r5, sb
d83e8 ldrb r0, [r0, #4]
d83ea bl #0x100d86f6
d83ee mov r7, r0
d83f0 ldrb r0, [r4, #4]
d83f2 cbnz r0, #0x100d8452
d83f4 add.w r0, r8, r7
d83f8 ldr r1, [r0]
d83fa cmp r1, #0
d83fc bne #0x100d83f8
d83fe ldr.w r8, [pc, #0x1a8] ; 0xc1805a4c
d8402 sub.w r8, r8, #0x70
d8406 ldr.w r0, [r8, #8]
d840a bl #0x10069bc8
d840e ldr.w r0, [r8, #0xc]
d8412 bl #0x10069bc8
d8416 ldr r0, [pc, #0x1a4] ; 0x2c080108
d8418 str.w sb, [r4, #0x24]
d841c add r0, r7
d841e str.w sb, [r4, #0x28]
d8422 ldrd r6, r5, [r4, #0x10]
d8426 ldr r2, [r0]
d8428 ldr r1, [pc, #0x194] ; 0x2c080110
d842a add r1, r7
d842c ldr r3, [r1]
d842e bic r4, r2, #0x1000
d8432 bic r2, r3, #0x10000000
d8436 bic r3, r4, #0x4000
d843a str r3, [r0]
d843c str r2, [r1]
d843e mov r1, sp
d8440 ldr.w r0, [r8, #8]
d8444 bl #0x10069bba
d8448 ldr.w r0, [r8, #0xc]
d844c add r1, sp, #4
d844e bl #0x10069bba
d8452 ldrb.w r0, [sp, #1]
d8456 cbnz r0, #0x100d845e
d8458 ldrh.w r1, [sp, #2]
d845c cbz r1, #0x100d846e
d845e ldrh.w r1, [sp, #2]
d8462 adds r0, r0, #1
d8464 adds r1, r1, #1
d8466 muls r0, r1, r0
d8468 rsbs r0, r0, #0
d846a add.w r6, r6, r0, lsl #2
d846e ldrb.w r0, [sp, #5]
d8472 cbnz r0, #0x100d847a
d8474 ldrh.w r1, [sp, #6]
d8478 cbz r1, #0x100d848a
d847a ldrh.w r1, [sp, #6]
d847e adds r0, r0, #1
d8480 adds r1, r1, #1
d8482 muls r0, r1, r0
d8484 rsbs r0, r0, #0
d8486 add.w r5, r5, r0, lsl #2
d848a adds r0, r6, r5
d848c b #0x100d83c6
d848e push {r4, lr}
d8490 ldrb r0, [r0, #4]
d8492 bl #0x100d86f6
d8496 ldr r1, [pc, #0x124] ; 0x2c080108
d8498 ldr r1, [r0, r1]
d849a lsls r1, r1, #0x1e
d849c bpl #0x100d84a4
d849e ldr r1, [pc, #0x120] ; 0x2c080110
d84a0 adds r1, #0x2c
d84a2 b #0x100d84a8
d84a4 ldr r1, [pc, #0x114] ; 0x2c080108
d84a6 subs r1, r1, #4
d84a8 add r0, r1
d84aa pop {r4, pc}
d84ac push {r4, r5, r6, lr}
d84ae movs r4, #0
d84b0 mov r5, r0
d84b2 ldrb r0, [r0, #4]
d84b4 bl #0x100d86f6
d84b8 ldrb r1, [r5, #4]
d84ba cbnz r1, #0x100d84d0
d84bc ldr r1, [pc, #0xfc] ; 0x2c080108
d84be ldr r1, [r0, r1]
d84c0 lsls r1, r1, #0x1f
d84c2 beq #0x100d84ca
d84c4 ldr r1, [pc, #0xf8] ; 0x2c080110
d84c6 adds r1, #0x28
d84c8 b #0x100d84ce
d84ca ldr r1, [pc, #0xf0] ; 0x2c080108
d84cc subs r1, #8
d84ce adds r4, r0, r1
d84d0 mov r0, r4
d84d2 b #0x100d7d7c
d84d4 push {r4, lr}
d84d6 ldrb r0, [r0, #4]
d84d8 movs r4, #0
d84da bl #0x100d86f6
d84de ldr r1, [pc, #0xdc] ; 0x2c080108
d84e0 ldr r0, [r0, r1]
d84e2 lsls r0, r0, #0x12
d84e4 bpl #0x100d84e8
d84e6 movs r4, #3
d84e8 mov r0, r4
d84ea pop {r4, pc}
d84ec push {r4, r5, r6, lr}
d84ee movs r4, #2
d84f0 mov r5, r0
d84f2 ldrb r0, [r0, #4]
d84f4 bl #0x100d86f6
d84f8 ldrb r1, [r5, #4]
d84fa cbnz r1, #0x100d8510
d84fc ldr r1, [pc, #0xc0] ; 0x2c080110
d84fe adds r1, #0x10
d8500 ldr r1, [r0, r1]
d8502 cbz r1, #0x100d850a
d8504 adds r1, r1, #1
d8506 beq #0x100d850e
d8508 b #0x100d8510
d850a movs r4, #0
d850c b #0x100d8510
d850e movs r4, #1
d8510 mov r0, r4
d8512 b #0x100d7d7c
d8514 push {r4, r5, r6, lr}
d8516 movs r4, #3
d8518 mov r5, r0
d851a ldrb r0, [r0, #4]
d851c bl #0x100d86f6
d8520 ldrb r1, [r5, #4]
d8522 cbnz r1, #0x100d852e
d8524 ldr r1, [pc, #0x94] ; 0x2c080108
d8526 ldr r0, [r0, r1]
d8528 lsls r0, r0, #0x13
d852a bmi #0x100d852e
d852c movs r4, #0
d852e mov r0, r4
d8530 b #0x100d7d7c
d8532 push {r4, r5, r6, lr}
d8534 movs r4, #0
d8536 mov r5, r0
d8538 ldrb r0, [r0, #4]
d853a bl #0x100d86f6
d853e ldrb r1, [r5, #4]
d8540 cbnz r1, #0x100d8550
d8542 ldr r1, [pc, #0x7c] ; 0x2c080110
d8544 adds r1, #0xc
d8546 ldr r1, [r0, r1]
d8548 cbz r1, #0x100d8550
d854a adds r1, r1, #1
d854c beq #0x100d8554
d854e movs r4, #2
d8550 mov r0, r4
d8552 b #0x100d7d7c
d8554 movs r4, #1
d8556 b #0x100d8550
d8558 push {r4, r5, r6, lr}
d855a movs r4, #0
d855c mov r5, r1
d855e mov r6, r0
d8560 ldrb r0, [r0, #4]
d8562 bl #0x100d86f6
d8566 ldrb r1, [r6, #4]
d8568 cbz r1, #0x100d8570
d856a movs r4, #2
d856c mov r0, r4
d856e b #0x100d7d7c
d8570 ldr r1, [pc, #0x48] ; 0x2c080108
d8572 adds r1, r1, #4
d8574 adds r2, r0, r1
d8576 ldr r0, [r2]
d8578 bfi r0, r5, #0x1f, #1
d857c orr r0, r0, #0x4800000
d8580 str r0, [r2]
d8582 b #0x100d856c
d8584 ldr r3, [pc, #0x20] ; 0xc1805a4c
d8586 movs r1, #1
d8588 ldrb r2, [r0, #4]
d858a movs r0, #0
d858c subs r3, #0x3c
d858e str.w r1, [r3, r2, lsl #2]
d8592 bx lr
d8594 ldr r2, [pc, #0x10] ; 0xc1805a4c
d8596 ldrb r1, [r0, #4]
d8598 movs r0, #0
d859a subs r2, #0x3c
d859c str.w r0, [r2, r1, lsl #2]
d85a0 bx lr
d85a2 movs r0, r0
d85a4 strh r3, [r0, #4]
d85a6 asrs r5, r1, #0x20
d85a8 ldrh r4, [r1, r1]
d85aa stm r1!, {r7}
d85ac strh r5, [r2, #0xe]
d85ae asrs r5, r1, #0x20
d85b0 strh r1, [r4, #0xe]
d85b2 asrs r5, r1, #0x20
d85b4 strh r5, [r1, #8]
d85b6 asrs r5, r1, #0x20
d85b8 strh r5, [r3, #0x14]
d85ba asrs r5, r1, #0x20
d85bc lsls r0, r1, #4
d85be cmp r4, #8
d85c0 lsls r0, r2, #4
d85c2 cmp r4, #8
d85c4 push {r4, r5, r6, lr}
d85c6 movs r4, #0
d85c8 mov r5, r1
d85ca mov r6, r0
d85cc ldrb r0, [r0, #4]
d85ce bl #0x100d86f6
d85d2 ldrb r1, [r6, #4]
d85d4 ldr r2, [pc, #0x314] ; 0xc1805a10
d85d6 ldr.w r1, [r2, r1, lsl #2]
d85da cmp r1, #1
d85dc beq #0x100d85e4
d85de movs r4, #2
d85e0 mov r0, r4
d85e2 b #0x100d84d2
d85e4 ldr r1, [pc, #0x308] ; 0x2c08015c
d85e6 ldr r1, [r0, r1]
d85e8 str r1, [r5]
d85ea ldr r1, [pc, #0x304] ; 0x2c08015c
d85ec adds r1, r1, #4
d85ee ldr r0, [r0, r1]
d85f0 str r0, [r5, #4]
d85f2 b #0x100d85e0
d85f4 push {r4, r5, r6, lr}
d85f6 movs r4, #0
d85f8 mov r5, r1
d85fa mov r6, r0
d85fc ldrb r0, [r0, #4]
d85fe bl #0x100d86f6
d8602 ldrb r1, [r6, #4]
d8604 ldr r2, [pc, #0x2e4] ; 0xc1805a10
d8606 ldr.w r1, [r2, r1, lsl #2]
d860a cmp r1, #1
d860c beq #0x100d8614
d860e movs r4, #2
d8610 mov r0, r4
d8612 b #0x100d84d2
d8614 ldr r1, [pc, #0x2d8] ; 0x2c08015c
d8616 subs r1, #8
d8618 ldr r1, [r0, r1]
d861a str r1, [r5]
d861c ldr r1, [pc, #0x2d0] ; 0x2c08015c
d861e subs r1, r1, #4
d8620 ldr r0, [r0, r1]
d8622 str r0, [r5, #4]
d8624 b #0x100d8610
d8626 str r1, [r0, #0x18]
d8628 movs r0, #0
d862a b #0x100d85a0
d862c push.w {r4, r5, r6, r7, r8, lr}
d8630 ldrb r0, [r0, #4]
d8632 movs r5, #0
d8634 mov r4, r1
d8636 bl #0x100d86f6
d863a mov r1, r0
d863c ldr r0, [pc, #0x2b0] ; 0x2c08015c
d863e subs r0, #0x4c
d8640 add r0, r1
d8642 ldr r2, [r0]
d8644 ldr r3, [pc, #0x2a8] ; 0x2c08015c
d8646 subs r3, #0x50
d8648 ldr r6, [r1, r3]
d864a subs r3, r3, #4
d864c ldrb r7, [r4, #1]
d864e lsls r6, r6, #6
d8650 bfi r2, r7, #0x1b, #1
d8654 cmp r6, #0
d8656 bge #0x100d865e
d8658 ldrb r6, [r4, #3]
d865a bfi r2, r6, #0x1d, #1
d865e ldrb r6, [r4, #4]
d8660 bfi r2, r6, #0x13, #1
d8664 str r2, [r0]
d8666 add.w r0, r1, r3
d866a ldr r3, [r0]
d866c ldrb r1, [r4]
d866e bfi r3, r1, #0xb, #1
d8672 bge #0x100d867e
d8674 lsls r1, r2, #2
d8676 bmi #0x100d867e
d8678 ldrb r1, [r4, #2]
d867a bfi r3, r1, #0xf, #1
d867e str r3, [r0]
d8680 mov r0, r5
d8682 b #0x100d8014
d8684 push {r4, r5, r6, lr}
d8686 ldrb r0, [r0, #4]
d8688 movs r5, #0
d868a mov r4, r1
d868c bl #0x100d86f6
d8690 mov r1, r0
d8692 ldr r0, [pc, #0x25c] ; 0x2c08015c
d8694 subs r0, #0x4c
d8696 add r0, r1
d8698 ldr r2, [r0]
d869a ldrb r3, [r4, #1]
d869c bfi r2, r3, #0x1a, #1
d86a0 ldr r3, [pc, #0x24c] ; 0x2c08015c
d86a2 subs r3, #0x50
d86a4 ldr r6, [r1, r3]
d86a6 subs r3, r3, #4
d86a8 lsls r6, r6, #7
d86aa cmp r6, #0
d86ac bge #0x100d86b4
d86ae ldrb r6, [r4, #3]
d86b0 bfi r2, r6, #0x1c, #1
d86b4 ldrb r6, [r4, #4]
d86b6 bfi r2, r6, #0x12, #1
d86ba str r2, [r0]
d86bc add.w r0, r1, r3
d86c0 ldr r3, [r0]
d86c2 ldrb r1, [r4]
d86c4 bfi r3, r1, #0xa, #1
d86c8 bge #0x100d86d4
d86ca lsls r1, r2, #3
d86cc bmi #0x100d86d4
d86ce ldrb r1, [r4, #2]
d86d0 bfi r3, r1, #0xe, #1
d86d4 str r3, [r0]
d86d6 mov r0, r5
d86d8 b #0x100d84d2
d86da ldr r0, [pc, #0x210] ; 0xc1805a10
d86dc subs r0, #0x34
d86de ldr r1, [r0, #0x18]
d86e0 orr r1, r1, #1
d86e4 str r1, [r0, #0x18]
d86e6 b #0x100d85a0
d86e8 ldr r0, [pc, #0x200] ; 0xc1805a10
d86ea subs r0, #0x34
d86ec ldr r1, [r0, #0x18]
d86ee orr r1, r1, #2
d86f2 str r1, [r0, #0x18]
d86f4 b #0x100d85a0
d86f6 cmp r0, #1
d86f8 mov.w r0, #0
d86fc bne #0x100d8702
d86fe movw r0, #0x100
d8702 b #0x100d85a0
d8704 push.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, lr}
d8708 ldr r6, [pc, #0x1e4] ; 0x2c08015c
d870a mov r4, r3
d870c ldr.w r8, [pc, #0x1e0] ; 0x2c08015c
d8710 mov r5, r2
d8712 ldr r7, [pc, #0x1dc] ; 0x2c08015c
d8714 subs r6, #0x54
d8716 sub.w r8, r8, #0x28
d871a ldrb r0, [r0, #4]
d871c subs r7, #0x4c
d871e mov fp, r1
d8720 sub.w sb, r8, #4
d8724 sub.w sl, r6, #4
d8728 bl #0x100d86f6
d872c add r6, r0
d872e add r7, r0
d8730 add.w r1, r8, r0
d8734 add.w r2, sb, r0
d8738 add.w r3, sl, r0
d873c b #0x100d877a
d873e ldr r0, [r6]
d8740 ldr.w ip, [r7]
d8744 lsls.w ip, ip, #6
d8748 bmi #0x100d8750
d874a lsls.w ip, r0, #0x16
d874e bpl #0x100d873e
d8750 lsls r0, r0, #0x1e
d8752 bpl #0x100d8768
d8754 ldr r0, [r4]
d8756 lsls.w ip, r0, #0x1f
d875a ldr.w r0, [fp, r0, lsl #2]
d875e beq #0x100d8764
d8760 str r0, [r1]
d8762 b #0x100d8772
d8764 str r0, [r2]
d8766 b #0x100d8772
d8768 ldr.w ip, [r4]
d876c ldr.w r0, [fp, ip, lsl #2]
d8770 str r0, [r3]
d8772 ldr r0, [r4]
d8774 adds r0, r0, #1
d8776 str r0, [r4]
d8778 subs r5, r5, #1
d877a cmp r5, #0
d877c bne #0x100d873e
d877e pop.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, pc}
d8782 push.w {r4, r5, r6, r7, r8, lr}
d8786 sub sp, #0x28
d8788 mov r8, r3
d878a mov r6, r2
d878c mov r7, r1
d878e movs r1, #0x18
d8790 mov r4, r0
d8792 add r0, sp, #0xc
d8794 bl #0x10173018
d8798 ldrb r0, [r4, #4]
d879a movs r5, #3
d879c bl #0x100d86f6
d87a0 ldrb r1, [r4, #4]
d87a2 cbz r1, #0x100d87a6
d87a4 movs r5, #7
d87a6 ldr r1, [pc, #0x148] ; 0x2c08015c
d87a8 subs r1, #0x54
d87aa ldr r1, [r0, r1]
d87ac lsls r1, r1, #0x1e
d87ae bpl #0x100d87b6
d87b0 ldr r1, [pc, #0x13c] ; 0x2c08015c
d87b2 subs r1, #0x20
d87b4 b #0x100d87ba
d87b6 ldr r1, [pc, #0x138] ; 0x2c08015c
d87b8 subs r1, #0x58
d87ba str r7, [sp]
d87bc add r0, r1
d87be mov r1, r5
d87c0 strd r0, r6, [sp, #4]
d87c4 movs r3, #1
d87c6 movs r2, #0
d87c8 add r0, sp, #0xc
d87ca bl #0x100d8090
d87ce ldrb r0, [r4, #4]
d87d0 ldr r4, [pc, #0x118] ; 0xc1805a10
d87d2 subs r4, #0x34
d87d4 cbz r0, #0x100d87f6
d87d6 movs r0, #7
d87d8 strb.w r0, [sp, #0xc]
d87dc ldr r2, [pc, #0x114] ; 0x100d8075
d87de add r1, sp, #0xc
d87e0 ldr r0, [r4, #0x10]
d87e2 bl #0x10069ab2
d87e6 ldr r0, [r4, #0x10]
d87e8 movs r1, #0
d87ea bl #0x10069b80
d87ee str.w r6, [r8]
d87f2 add sp, #0x28
d87f4 b #0x100d8014
d87f6 movs r0, #3
d87f8 strb.w r0, [sp, #0xc]
d87fc ldr r2, [pc, #0xf8] ; 0x100d8083
d87fe add r1, sp, #0xc
d8800 ldr r0, [r4]
d8802 bl #0x10069ab2
d8806 ldr r0, [r4]
d8808 movs r1, #0
d880a b #0x100d87ea
d880c push.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, lr}
d8810 ldr.w r8, [pc, #0xdc] ; 0x2c08015c
d8814 mov r4, r3
d8816 ldr r6, [pc, #0xd8] ; 0x2c08015c
d8818 mov r5, r2
d881a ldr r7, [pc, #0xd4] ; 0x2c08015c
d881c sub.w r8, r8, #0x30
d8820 ldr.w sl, [pc, #0xcc] ; 0x2c08015c
d8824 subs r6, #0x54
d8826 ldrb r0, [r0, #4]
d8828 subs r7, #0x4c
d882a sub.w sb, r8, #4
d882e mov fp, r1
d8830 sub.w sl, sl, #0x5c
d8834 bl #0x100d86f6
d8838 add r6, r0
d883a add r7, r0
d883c add.w r1, r8, r0
d8840 add.w r2, sb, r0
d8844 add.w r3, sl, r0
d8848 b #0x100d888a
d884a ldr r0, [r6]
d884c ldr.w ip, [r7]
d8850 lsls.w ip, ip, #7
d8854 bmi #0x100d885c
d8856 lsls.w ip, r0, #0x17
d885a bpl #0x100d884a
d885c lsls r0, r0, #0x1f
d885e beq #0x100d8878
d8860 ldr r0, [r4]
d8862 lsls.w ip, r0, #0x1f
d8866 beq #0x100d886e
d8868 ldr.w ip, [r1]
d886c b #0x100d8872
d886e ldr.w ip, [r2]
d8872 str.w ip, [fp, r0, lsl #2]
d8876 b #0x100d8882
d8878 ldr r0, [r3]
d887a ldr.w lr, [r4]
d887e str.w r0, [fp, lr, lsl #2]
d8882 ldr r0, [r4]
d8884 adds r0, r0, #1
d8886 str r0, [r4]
d8888 subs r5, r5, #1
d888a cmp r5, #0
d888c bne #0x100d884a
d888e b #0x100d877e
d8890 push {r4, r5, r6, r7, lr}
d8892 sub sp, #0x24
d8894 mov r5, r3
d8896 mov r4, r2
d8898 mov r6, r1
d889a movs r1, #0x18
d889c mov r7, r0
d889e add r0, sp, #0xc
d88a0 bl #0x10173018
d88a4 ldrb r0, [r7, #4]
d88a6 bl #0x100d86f6
d88aa ldr r1, [pc, #0x44] ; 0x2c08015c
d88ac subs r1, #0x54
d88ae ldr r0, [r0, r1]
d88b0 lsls r0, r0, #0x1f
d88b2 beq #0x100d88ba
d88b4 ldr r0, [pc, #0x38] ; 0x2c08015c
d88b6 subs r0, #0x24
d88b8 b #0x100d88be
d88ba ldr r0, [pc, #0x34] ; 0x2c08015c
d88bc subs r0, #0x5c
d88be str r4, [sp, #8]
d88c0 strd r0, r6, [sp]
d88c4 movs r1, #5
d88c6 movs r3, #0
d88c8 movs r2, #1
d88ca add r0, sp, #0xc
d88cc bl #0x100d8090
d88d0 ldr r6, [pc, #0x18] ; 0xc1805a10
d88d2 add r1, sp, #0xc
d88d4 ldr r2, [pc, #0x24] ; 0x100d810d
d88d6 subs r6, #0x34
d88d8 ldr r0, [r6, #8]
d88da bl #0x10069ab2
d88de ldr r0, [r6, #8]
d88e0 movs r1, #0
d88e2 bl #0x10069b80
d88e6 str r4, [r5]
d88e8 b #0x100d81c0
d88ea movs r0, r0
d88ec ldrh r0, [r2, r0]
d88ee stm r1!, {r7}
d88f0 lsls r4, r3, #5
d88f2 cmp r4, #8
d88f4 strh r5, [r6, #2]
d88f6 asrs r5, r1, #0x20
d88f8 strh r3, [r0, #4]
d88fa asrs r5, r1, #0x20
d88fc strh r5, [r1, #8]
d88fe asrs r5, r1, #0x20
d8900 ldr r1, [pc, #0x3f8] ; 0xc1806bd4
d8902 movw r0, #0x11d
d8906 b.w #0x101bbf9e
d890a movs r0, #0xe8
d890c push {r4, lr}
d890e bl #0x101bbfb4
d8912 ldr r1, [pc, #0x3e8] ; 0xc1806bd4
d8914 str r0, [r1, #4]
d8916 pop {r4, pc}
d8918 movw r0, #0x11d
d891c push {r4, lr}
d891e bl #0x101bbfb4
d8922 pop.w {r4, lr}
d8926 movs r2, #0
d8928 movw r1, #0x1000
d892c b.w #0x1011764e
d8930 movw r0, #0x11d
d8934 push {r4, lr}
d8936 bl #0x101bbfb4
d893a movs r2, #1
d893c pop.w {r4, lr}
d8940 lsls r1, r2, #0xc
d8942 b.w #0x1011764e
d8946 bx lr
d8948 push {r4, lr}
d894a ldr r4, [pc, #0x3b0] ; 0xc1806bd4
d894c ldr r0, [r4, #4]
d894e bl #0x101d91d6
d8952 ldr r1, [pc, #0x3ac] ; 0x30007
d8954 ldr r0, [r4, #4]
d8956 bl #0x101d9250
d895a ldr r0, [r4, #4]
d895c pop.w {r4, lr}
d8960 b.w #0x101d91d8
d8964 push {r4, lr}
d8966 ldr r4, [pc, #0x394] ; 0xc1806bd4
d8968 ldr r0, [r4, #4]
d896a bl #0x101d91d6
d896e ldr r1, [pc, #0x390] ; 0x30007
d8970 ldr r0, [r4, #4]
d8972 bl #0x101d9288
d8976 ldr r0, [r4, #4]
d8978 pop.w {r4, lr}
d897c b.w #0x101d91d8
d8980 ldr r0, [pc, #0x380] ; 0x20062000
d8982 ldr r2, [r1]
d8984 str r2, [r0]
d8986 ldr r2, [r1, #4]
d8988 str r2, [r0, #4]
d898a ldr r2, [r1, #8]
d898c str r2, [r0, #8]
d898e ldr r2, [r1, #0xc]
d8990 str r2, [r0, #0xc]
d8992 ldr r1, [r1, #0x10]
d8994 str r1, [r0, #0x10]
d8996 bx lr
d8998 ldr r0, [pc, #0x368] ; 0x20062000
d899a ldr r2, [r1]
d899c str.w r2, [r0, #0x88]
d89a0 ldr r2, [r1, #4]
d89a2 str.w r2, [r0, #0x8c]
d89a6 ldr r2, [r1, #8]
d89a8 str.w r2, [r0, #0x90]
d89ac ldr r2, [r1, #0xc]
d89ae str.w r2, [r0, #0x94]
d89b2 ldrh r2, [r1, #0x10]
d89b4 str.w r2, [r0, #0x98]
d89b8 ldr r2, [r1, #0x14]
d89ba str.w r2, [r0, #0x9c]
d89be ldr r2, [r1, #0x18]
d89c0 str.w r2, [r0, #0xa0]
d89c4 ldr r2, [r1, #0x1c]
d89c6 str.w r2, [r0, #0xa4]
d89ca ldr r2, [r1, #0x20]
d89cc str.w r2, [r0, #0xa8]
d89d0 ldrh r1, [r1, #0x24]
d89d2 str.w r1, [r0, #0xac]
d89d6 bx lr
d89d8 ldr r0, [pc, #0x328] ; 0x20062000
d89da ldr.w r2, [r0, #0xb0]
d89de strh r2, [r1]
d89e0 ldr.w r0, [r0, #0xb4]
d89e4 strh r0, [r1, #2]
d89e6 bx lr
d89e8 ldr r0, [pc, #0x318] ; 0x20062000
d89ea ldr r2, [r1]
d89ec str.w r2, [r0, #0xcc]
d89f0 ldr r2, [r1, #4]
d89f2 str.w r2, [r0, #0xd0]
d89f6 ldrb r2, [r1, #0x10]
d89f8 str.w r2, [r0, #0xd4]
d89fc ldr r1, [r1, #0xc]
d89fe str.w r1, [r0, #0xd8]
d8a02 bx lr
d8a04 ldr r0, [pc, #0x2fc] ; 0x20062000
d8a06 str r1, [r0, #0x58]
d8a08 cmp r1, #0
d8a0a beq #0x100d8a24
d8a0c ldr r1, [r2]
d8a0e str r1, [r0, #0x5c]
d8a10 ldr r1, [r2, #4]
d8a12 str r1, [r0, #0x60]
d8a14 ldr r1, [r2, #8]
d8a16 str r1, [r0, #0x64]
d8a18 ldr r1, [r2, #0xc]
d8a1a str r1, [r0, #0x68]
d8a1c ldrb r1, [r2, #0x11]
d8a1e str r1, [r0, #0x6c]
d8a20 ldrb r1, [r2, #0x10]
d8a22 str r1, [r0, #0x70]
d8a24 bx lr
d8a26 ldr r0, [pc, #0x2dc] ; 0x20062000
d8a28 str r1, [r0, #0x14]
d8a2a cmp r1, #0
d8a2c beq #0x100d8a5a
d8a2e ldrb r1, [r2]
d8a30 str r1, [r0, #0x18]
d8a32 ldrh r1, [r2, #0x24]
d8a34 str r1, [r0, #0x3c]
d8a36 ldrh r1, [r2, #0x26]
d8a38 str r1, [r0, #0x40]
d8a3a ldr r1, [r2, #4]
d8a3c str r1, [r0, #0x1c]
d8a3e ldr r1, [r2, #8]
d8a40 str r1, [r0, #0x20]
d8a42 ldr r1, [r2, #0xc]
d8a44 str r1, [r0, #0x24]
d8a46 ldr r1, [r2, #0x10]
d8a48 str r1, [r0, #0x28]
d8a4a ldr r1, [r2, #0x14]
d8a4c str r1, [r0, #0x2c]
d8a4e ldr r1, [r2, #0x18]
d8a50 str r1, [r0, #0x30]
d8a52 ldr r1, [r2, #0x1c]
d8a54 str r1, [r0, #0x34]
d8a56 ldr r1, [r2, #0x20]
d8a58 str r1, [r0, #0x38]
d8a5a bx lr
d8a5c ldr r0, [pc, #0x2a4] ; 0x20062000
d8a5e movs r2, #0
d8a60 ldm r1!, {r3}
d8a62 str.w r3, [r0, #0xf0]
d8a66 ldr r3, [r1]
d8a68 str.w r3, [r0, #0xf4]
d8a6c ldr r3, [r1, #4]
d8a6e str.w r3, [r0, #0xf8]
d8a72 ldr r3, [r1, #8]
d8a74 str.w r3, [r0, #0xfc]
d8a78 ldrb r3, [r1, #0xc]
d8a7a str.w r3, [r0, #0x100]
d8a7e ldrb r3, [r1, #0xd]
d8a80 str.w r3, [r0, #0x104]
d8a84 ldrh r3, [r1, #0x10]
d8a86 str.w r3, [r0, #0x108]
d8a8a ldrb r3, [r1, #0x12]
d8a8c str.w r3, [r0, #0x10c]
d8a90 ldrb r3, [r1, #0x13]
d8a92 str.w r3, [r0, #0x110]
d8a96 ldr r3, [r1, #0x14]
d8a98 str.w r3, [r0, #0x114]
d8a9c ldrh r3, [r1, #0x18]
d8a9e str.w r3, [r0, #0x120]
d8aa2 ldrh r3, [r1, #0x1a]
d8aa4 str.w r3, [r0, #0x124]
d8aa8 ldr r3, [r1, #0x1c]
d8aaa str.w r3, [r0, #0x128]
d8aae ldr r3, [r1, #0x20]
d8ab0 str.w r3, [r0, #0x12c]
d8ab4 ldr r3, [r1, #0x24]
d8ab6 str.w r3, [r0, #0x130]
d8aba ldr r3, [r1, #0x28]
d8abc str.w r3, [r0, #0x134]
d8ac0 ldr r3, [r1, #0x2c]
d8ac2 str.w r3, [r0, #0x138]
d8ac6 ldr r3, [r1, #0x30]
d8ac8 str.w r3, [r0, #0x13c]
d8acc ldr r3, [r1, #0x34]
d8ace str.w r3, [r0, #0x140]
d8ad2 ldr r3, [r1, #0x38]
d8ad4 str.w r3, [r0, #0x144]
d8ad8 ldrb.w r3, [r1, #0x3c]
d8adc str.w r3, [r0, #0x148]
d8ae0 ldrb.w r3, [r1, #0x3d]
d8ae4 str.w r3, [r0, #0x14c]
d8ae8 ldrh.w r3, [r1, #0x40]
d8aec bfi r2, r3, #0, #0xc
d8af0 str.w r2, [r0, #0x1b4]
d8af4 ldrh.w r3, [r1, #0x42]
d8af8 bfi r2, r3, #0, #0xc
d8afc str.w r2, [r0, #0x1b8]
d8b00 ldrh.w r3, [r1, #0x44]
d8b04 bfi r2, r3, #0, #0xc
d8b08 str.w r2, [r0, #0x1bc]
d8b0c ldrh.w r3, [r1, #0x46]
d8b10 bfi r2, r3, #0, #0xc
d8b14 str.w r2, [r0, #0x1c0]
d8b18 ldrb.w r2, [r1, #0x48]
d8b1c str.w r2, [r0, #0x1c4]
d8b20 ldrh.w r2, [r1, #0x4a]
d8b24 str.w r2, [r0, #0x1c8]
d8b28 ldrh.w r2, [r1, #0x4c]
d8b2c str.w r2, [r0, #0x1cc]
d8b30 ldrh.w r2, [r1, #0x50]
d8b34 str.w r2, [r0, #0x1d0]
d8b38 ldr r2, [r1, #0x54]
d8b3a str.w r2, [r0, #0x1d4]
d8b3e ldrh.w r2, [r1, #0x58]
d8b42 str.w r2, [r0, #0x1ec]
d8b46 ldrh.w r2, [r1, #0x5a]
d8b4a str.w r2, [r0, #0x1f0]
d8b4e ldrh.w r1, [r1, #0x5e]
d8b52 str.w r1, [r0, #0x1f4]
d8b56 bx lr
d8b58 push {r4, r5, lr}
d8b5a ldr r5, [pc, #0x1ac] ; 0x200625c8
d8b5c movs r1, #0
d8b5e ldrb r3, [r0]
d8b60 adds r4, r5, #4
d8b62 adds r2, r4, #4
d8b64 str r3, [r5]
d8b66 mov r3, r1
d8b68 ldrb r5, [r0, #1]
d8b6a str r5, [r4]
d8b6c add.w r4, r0, r1, lsl #1
d8b70 adds r1, r1, #1
d8b72 uxtb r1, r1
d8b74 ldrh r4, [r4, #2]
d8b76 cmp r1, #0x78
d8b78 bfi r3, r4, #0, #0xa
d8b7c stm r2!, {r3}
d8b7e blo #0x100d8b6c
d8b80 pop {r4, r5, pc}
d8b82 ldr r3, [pc, #0x180] ; 0x20062000
d8b84 mov r0, r2
d8b86 push {r4, r5, r6, r7}
d8b88 ldr r2, [r1]
d8b8a movs r4, #0
d8b8c mov r6, r4
d8b8e str.w r2, [r3, #0x20c]
d8b92 ldr r5, [r1, #4]
d8b94 str.w r5, [r3, #0x210]
d8b98 ldr r5, [r1, #8]
d8b9a str.w r5, [r3, #0x214]
d8b9e ldr r7, [pc, #0x16c] ; 0x20062284
d8ba0 ldr r5, [r1, #0xc]
d8ba2 str.w r5, [r3, #0x218]
d8ba6 ldrb r5, [r1, #0x10]
d8ba8 str.w r5, [r3, #0x21c]
d8bac ldr r5, [r1, #0x14]
d8bae str.w r5, [r3, #0x220]
d8bb2 ldrh r5, [r1, #0x18]
d8bb4 bfi r4, r5, #0, #0xa
d8bb8 str.w r4, [r3, #0x238]
d8bbc ldrh r5, [r1, #0x1a]
d8bbe bfi r4, r5, #0, #0xa
d8bc2 str.w r4, [r3, #0x23c]
d8bc6 ldrh r5, [r1, #0x1e]
d8bc8 bfi r4, r5, #0, #0xa
d8bcc str.w r4, [r3, #0x240]
d8bd0 ldr r5, [r1, #0x20]
d8bd2 str.w r5, [r3, #0x244]
d8bd6 ldrb.w r5, [r1, #0x70]
d8bda str.w r5, [r3, #0x25c]
d8bde ldr r5, [r1, #0x74]
d8be0 str.w r5, [r3, #0x260]
d8be4 ldr r2, [r1, #0x24]
d8be6 str.w r2, [r3, #0x278]
d8bea ldr r2, [r1, #0x28]
d8bec str.w r2, [r3, #0x27c]
d8bf0 ldr r2, [r1, #0x2c]
d8bf2 str.w r2, [r3, #0x280]
d8bf6 adds r5, r1, r6
d8bf8 adds r2, r6, #1
d8bfa uxtb r6, r2
d8bfc ldrb.w r2, [r5, #0x30]
d8c00 cmp r6, #0xc
d8c02 stm r7!, {r2}
d8c04 blo #0x100d8bf6
d8c06 ldr r5, [pc, #0x104] ; 0x20062284
d8c08 adds r5, #0x30
d8c0a movs r2, #0
d8c0c adds r7, r1, r2
d8c0e adds r6, r2, #1
d8c10 uxtb r2, r6
d8c12 ldrb.w r6, [r7, #0x3c]
d8c16 cmp r2, #0xa
d8c18 stm r5!, {r6}
d8c1a blo #0x100d8c0c
d8c1c ldr r5, [pc, #0xec] ; 0x20062284
d8c1e adds r5, #0x58
d8c20 movs r2, #0
d8c22 adds r6, r2, #1
d8c24 add.w r7, r1, r2, lsl #1
d8c28 uxtb r2, r6
d8c2a cmp r2, #0xb
d8c2c ldrh.w r6, [r7, #0x46]
d8c30 stm r5!, {r6}
d8c32 blo #0x100d8c22
d8c34 ldr r5, [pc, #0xd4] ; 0x20062284
d8c36 adds r5, #0x84
d8c38 movs r2, #0
d8c3a adds r6, r2, #1
d8c3c add.w r7, r1, r2, lsl #1
d8c40 uxtb r2, r6
d8c42 cmp r2, #9
d8c44 ldrh.w r6, [r7, #0x5c]
d8c48 stm r5!, {r6}
d8c4a blo #0x100d8c3a
d8c4c ldrh.w r1, [r1, #0x6e]
d8c50 bfi r4, r1, #0, #0xa
d8c54 str.w r4, [r3, #0x32c]
d8c58 pop {r4, r5, r6, r7}
d8c5a b #0x100d8b58
d8c5c ldr r3, [pc, #0xa4] ; 0x20062000
d8c5e push {r4, r5, r6, lr}
d8c60 ldr r0, [r1]
d8c62 str.w r0, [r3, #0x344]
d8c66 ldr r0, [r1, #4]
d8c68 str.w r0, [r3, #0x348]
d8c6c ldr r0, [r1, #8]
d8c6e str.w r0, [r3, #0x34c]
d8c72 ldr r0, [r1, #0xc]
d8c74 str.w r0, [r3, #0x350]
d8c78 ldrb r0, [r1, #0x10]
d8c7a str.w r0, [r3, #0x354]
d8c7e ldrb r0, [r1, #0x11]
d8c80 str.w r0, [r3, #0x358]
d8c84 ldrh r0, [r1, #0x14]
d8c86 str.w r0, [r3, #0x35c]
d8c8a ldrh r0, [r1, #0x1c]
d8c8c str.w r0, [r3, #0x360]
d8c90 ldrh r0, [r1, #0x16]
d8c92 str.w r0, [r3, #0x364]
d8c96 ldrh r0, [r1, #0x1e]
d8c98 str.w r0, [r3, #0x368]
d8c9c ldrh r0, [r1, #0x1a]
d8c9e str.w r0, [r3, #0x36c]
d8ca2 ldrh r0, [r1, #0x22]
d8ca4 str.w r0, [r3, #0x370]
d8ca8 movs r2, #0
d8caa ldrh r0, [r1, #0x24]
d8cac str.w r0, [r3, #0x374]
d8cb0 mov r0, r2
d8cb2 ldrb.w r4, [r1, #0x26]
d8cb6 bfi r0, r4, #0, #8
d8cba str.w r0, [r3, #0x378]
d8cbe ldrb.w r4, [r1, #0x28]
d8cc2 bfi r0, r4, #0, #8
d8cc6 str.w r0, [r3, #0x37c]
d8cca ldrb.w r4, [r1, #0x2a]
d8cce bfi r0, r4, #0, #8
d8cd2 str.w r0, [r3, #0x380]
d8cd6 ldrb.w r4, [r1, #0x2c]
d8cda bfi r0, r4, #0, #8
d8cde str.w r0, [r3, #0x384]
d8ce2 ldr r0, [r1, #0x30]
d8ce4 str.w r0, [r3, #0x388]
d8ce8 ldr r0, [r1, #0x34]
d8cea str.w r0, [r3, #0x38c]
d8cee movs r0, #0
d8cf0 ldr r5, [r1, #0x38]
d8cf2 ldr r4, [pc, #0x1c] ; 0x200623a8
d8cf4 str.w r5, [r3, #0x390]
d8cf8 b #0x100d8d14
d8cfa movs r0, r0
d8cfc ldr r4, [r2, #0x3c]
d8cfe stm r1!, {r7}
d8d00 movs r7, r0
d8d02 movs r3, r0
d8d04 movs r0, #0
d8d06 movs r0, #6
d8d08 movs r5, #0xc8
d8d0a movs r0, #6
d8d0c movs r2, #0x84
d8d0e movs r0, #6
d8d10 movs r3, #0xa8
d8d12 movs r0, #6
d8d14 add.w r5, r0, r0, lsl #1
d8d18 movs r3, #0
d8d1a add.w r5, r1, r5, lsl #1
d8d1e add.w r6, r5, r3, lsl #1
d8d22 adds r3, r3, #1
d8d24 cmp r3, #3
d8d26 ldrh r6, [r6, #0x3c]
d8d28 bfi r2, r6, #0, #0xe
d8d2c stm r4!, {r2}
d8d2e blt #0x100d8d1e
d8d30 adds r0, r0, #1
d8d32 cmp r0, #3
d8d34 blt #0x100d8cf8
d8d36 pop {r4, r5, r6, pc}
d8d38 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
d8d3c ldr r0, [pc, #0x3f8] ; 0x20062000
d8d3e mov sl, r2
d8d40 ldr.w r8, [pc, #0x3f8] ; 0x20062400
d8d44 ldr r3, [r1]
d8d46 str.w r3, [r0, #0x3e0]
d8d4a ldr r2, [r1, #4]
d8d4c str.w r2, [r0, #0x3e4]
d8d50 add.w r5, r8, #4
d8d54 ldr r7, [pc, #0x3e4] ; 0x20062400
d8d56 adds r6, r5, #4
d8d58 ldr r2, [r1, #8]
d8d5a adds r7, #0x20
d8d5c str.w r2, [r0, #0x3e8]
d8d60 ldr.w sb, [pc, #0x3d8] ; 0x20062400
d8d64 movs r2, #0
d8d66 ldr.w lr, [r1, #0xc]
d8d6a add.w ip, r7, #4
d8d6e add.w sb, sb, #0x3c
d8d72 mov r4, r2
d8d74 add.w r3, sb, #4
d8d78 str.w lr, [r0, #0x3ec]
d8d7c ldrh.w lr, [r1, #0x10]
d8d80 str.w lr, [r0, #0x3f0]
d8d84 ldrh.w lr, [r1, #0x12]
d8d88 str.w lr, [r0, #0x3f4]
d8d8c ldrh.w lr, [r1, #0x14]
d8d90 str.w lr, [r0, #0x3f8]
d8d94 ldrh.w lr, [r1, #0x16]
d8d98 str.w lr, [r0, #0x3fc]
d8d9c ldrb.w lr, [r1, #0x18]
d8da0 str.w lr, [r8]
d8da4 ldrb r0, [r1, #0x19]
d8da6 str r0, [r5]
d8da8 ldr r0, [r1, #0x1c]
d8daa str r0, [r6]
d8dac ldrh r0, [r1, #0x20]
d8dae str r0, [r7]
d8db0 ldrh r0, [r1, #0x22]
d8db2 str.w r0, [ip]
d8db6 ldr r5, [r1, #0x24]
d8db8 str.w r5, [sb]
d8dbc add.w r5, r1, r2, lsl #1
d8dc0 adds r0, r2, #1
d8dc2 uxtb r2, r0
d8dc4 ldrh r0, [r5, #0x28]
d8dc6 cmp r2, #0xc
d8dc8 stm r3!, {r0}
d8dca blo #0x100d8dbc
d8dcc ldr r2, [pc, #0x36c] ; 0x20062400
d8dce adds r2, #0x70
d8dd0 movs r0, #0
d8dd2 adds r3, r0, #1
d8dd4 add.w r5, r1, r0, lsl #1
d8dd8 uxtb r0, r3
d8dda cmp r0, #0xa
d8ddc ldrh.w r3, [r5, #0x40]
d8de0 stm r2!, {r3}
d8de2 blo #0x100d8dd2
d8de4 ldr r2, [pc, #0x354] ; 0x20062400
d8de6 adds r2, #0x98
d8de8 movs r0, #0
d8dea adds r3, r0, #1
d8dec add.w r5, r1, r0, lsl #1
d8df0 uxtb r0, r3
d8df2 cmp r0, #0xb
d8df4 ldrh.w r3, [r5, #0x54]
d8df8 stm r2!, {r3}
d8dfa blo #0x100d8dea
d8dfc ldr r2, [pc, #0x33c] ; 0x20062400
d8dfe adds r2, #0xc4
d8e00 movs r0, #0
d8e02 adds r3, r0, #1
d8e04 add.w r5, r1, r0, lsl #1
d8e08 uxtb r0, r3
d8e0a cmp r0, #9
d8e0c ldrh.w r3, [r5, #0x6a]
d8e10 stm r2!, {r3}
d8e12 blo #0x100d8e02
d8e14 ldr r3, [pc, #0x324] ; 0x20062400
d8e16 ldrh.w r5, [r1, #0x7c]
d8e1a adds r3, #0xe8
d8e1c ldr r2, [pc, #0x320] ; 0x200627b0
d8e1e movs r0, #0
d8e20 bfi r4, r5, #0, #0xa
d8e24 str r4, [r3]
d8e26 add.w r4, r1, r0, lsl #1
d8e2a adds r3, r0, #1
d8e2c uxtb r0, r3
d8e2e ldrh.w r3, [r4, #0x7e]
d8e32 cmp r0, #0x41
d8e34 stm r2!, {r3}
d8e36 blo #0x100d8e26
d8e38 ldr r5, [pc, #0x308] ; 0x20062500
d8e3a ldrb.w r4, [r1, #0x100]
d8e3e adds r3, r5, #4
d8e40 adds r2, r3, #4
d8e42 movs r0, #0
d8e44 str r4, [r5]
d8e46 ldrb.w r4, [r1, #0x101]
d8e4a str r4, [r3]
d8e4c adds r4, r1, r0
d8e4e adds r3, r0, #1
d8e50 uxtb r0, r3
d8e52 ldrb.w r3, [r4, #0x102]
d8e56 cmp r0, #5
d8e58 stm r2!, {r3}
d8e5a blo #0x100d8e4c
d8e5c ldr r2, [pc, #0x2e4] ; 0x20062500
d8e5e ldr r5, [pc, #0x2e4] ; 0x20062500
d8e60 adds r2, #0x1c
d8e62 ldrb.w r0, [r1, #0x107]
d8e66 adds r3, r2, #4
d8e68 adds r4, r3, #4
d8e6a adds r5, #0x3c
d8e6c str r0, [r2]
d8e6e adds r6, r5, #4
d8e70 ldrb.w r2, [r1, #0x108]
d8e74 adds r7, r6, #4
d8e76 str r2, [r3]
d8e78 add.w ip, r7, #4
d8e7c add.w lr, ip, #4
d8e80 movs r0, #0
d8e82 add.w r8, lr, #4
d8e86 ldrb.w r2, [r1, #0x109]
d8e8a str r2, [r4]
d8e8c ldrb.w r2, [r1, #0x10a]
d8e90 str r2, [r5]
d8e92 ldrb.w r2, [r1, #0x10b]
d8e96 str r2, [r6]
d8e98 ldrb.w r2, [r1, #0x10c]
d8e9c str r2, [r7]
d8e9e ldrb.w r2, [r1, #0x10d]
d8ea2 str.w r2, [ip]
d8ea6 ldrb.w r2, [r1, #0x10e]
d8eaa str.w r2, [lr]
d8eae adds r3, r1, r0
d8eb0 adds r2, r0, #1
d8eb2 uxtb r0, r2
d8eb4 ldrb.w r3, [r3, #0x10f]
d8eb8 cmp r0, #5
d8eba str r3, [r8], #4
d8ebe blo #0x100d8eae
d8ec0 ldr r2, [pc, #0x280] ; 0x20062500
d8ec2 ldr r5, [pc, #0x280] ; 0x20062500
d8ec4 adds r2, #0x64
d8ec6 ldrb.w r0, [r1, #0x114]
d8eca adds r4, r2, #4
d8ecc adds r5, #0x80
d8ece adds r6, r5, #4
d8ed0 str r0, [r2]
d8ed2 adds r7, r6, #4
d8ed4 ldrb.w r3, [r1, #0x115]
d8ed8 ldr r2, [pc, #0x26c] ; 0x200628b4
d8eda movs r0, #0
d8edc add.w ip, r7, #4
d8ee0 str r3, [r4]
d8ee2 ldr.w r3, [r1, #0x118]
d8ee6 str r3, [r5]
d8ee8 ldr.w r3, [r1, #0x11c]
d8eec str r3, [r6]
d8eee ldr.w r3, [r1, #0x120]
d8ef2 str r3, [r7]
d8ef4 ldr.w r3, [r1, #0x124]
d8ef8 str.w r3, [ip]
d8efc adds r4, r1, r0
d8efe adds r3, r0, #1
d8f00 uxtb r0, r3
d8f02 ldrb.w r3, [r4, #0x128]
d8f06 cmp r0, #0x41
d8f08 stm r2!, {r3}
d8f0a blo #0x100d8efc
d8f0c mov r0, sl
d8f0e pop.w {r4, r5, r6, r7, r8, sb, sl, lr}
d8f12 b #0x100d8b58
d8f14 push {r4, r5, lr}
d8f16 ldr r5, [pc, #0x22c] ; 0x20062500
d8f18 ldr r4, [r1]
d8f1a adds r5, #0xa4
d8f1c adds r3, r5, #4
d8f1e adds r2, r3, #4
d8f20 adds r0, r2, #4
d8f22 str r4, [r5]
d8f24 ldr r4, [r1, #4]
d8f26 str r4, [r3]
d8f28 ldr r3, [r1, #8]
d8f2a str r3, [r2]
d8f2c ldr r1, [r1, #0xc]
d8f2e str r1, [r0]
d8f30 pop {r4, r5, pc}
d8f32 ldr r0, [pc, #0x204] ; 0x20062000
d8f34 movs r2, #0
d8f36 push {r4, lr}
d8f38 ldr.w r4, [r0, #0x150]
d8f3c mov r3, r2
d8f3e bfi r3, r4, #0, #0xf
d8f42 sbfx r4, r3, #0, #0xf
d8f46 strh r4, [r1]
d8f48 ldr.w r4, [r0, #0x154]
d8f4c bfi r3, r4, #0, #0xf
d8f50 sbfx r4, r3, #0, #0xf
d8f54 strh r4, [r1, #2]
d8f56 ldr.w r4, [r0, #0x158]
d8f5a bfi r3, r4, #0, #0xf
d8f5e sbfx r4, r3, #0, #0xf
d8f62 strh r4, [r1, #4]
d8f64 ldr.w r4, [r0, #0x15c]
d8f68 bfi r3, r4, #0, #0xf
d8f6c sbfx r4, r3, #0, #0xf
d8f70 strh r4, [r1, #6]
d8f72 ldr.w r4, [r0, #0x160]
d8f76 bfi r3, r4, #0, #0xf
d8f7a sbfx r4, r3, #0, #0xf
d8f7e strh r4, [r1, #8]
d8f80 ldr.w r4, [r0, #0x164]
d8f84 bfi r3, r4, #0, #0xf
d8f88 sbfx r4, r3, #0, #0xf
d8f8c strh r4, [r1, #0xa]
d8f8e ldr.w r4, [r0, #0x168]
d8f92 bfi r3, r4, #0, #0xf
d8f96 sbfx r4, r3, #0, #0xf
d8f9a strh r4, [r1, #0xc]
d8f9c ldr.w r4, [r0, #0x16c]
d8fa0 bfi r3, r4, #0, #0xf
d8fa4 sbfx r3, r3, #0, #0xf
d8fa8 strh r3, [r1, #0xe]
d8faa ldr.w r3, [r0, #0x170]
d8fae strh r3, [r1, #0x10]
d8fb0 ldr.w r3, [r0, #0x174]
d8fb4 strh r3, [r1, #0x12]
d8fb6 ldr.w r3, [r0, #0x178]
d8fba strh r3, [r1, #0x14]
d8fbc ldr.w r3, [r0, #0x17c]
d8fc0 strh r3, [r1, #0x16]
d8fc2 ldr.w r3, [r0, #0x180]
d8fc6 strh r3, [r1, #0x18]
d8fc8 ldr.w r3, [r0, #0x184]
d8fcc strh r3, [r1, #0x1a]
d8fce ldr.w r3, [r0, #0x188]
d8fd2 strh r3, [r1, #0x1c]
d8fd4 ldr.w r3, [r0, #0x18c]
d8fd8 strh r3, [r1, #0x1e]
d8fda ldr.w r3, [r0, #0x190]
d8fde bfi r2, r3, #0, #0x10
d8fe2 strh r2, [r1, #0x20]
d8fe4 ldr.w r3, [r0, #0x194]
d8fe8 bfi r2, r3, #0, #0x10
d8fec strh r2, [r1, #0x22]
d8fee ldr.w r3, [r0, #0x198]
d8ff2 bfi r2, r3, #0, #0x10
d8ff6 strh r2, [r1, #0x24]
d8ff8 ldr.w r0, [r0, #0x19c]
d8ffc bfi r2, r0, #0, #0x10
d9000 strh r2, [r1, #0x26]
d9002 pop {r4, pc}
d9004 push.w {r4, r5, r6, r7, r8, lr}
d9008 ldrb.w r0, [r1, #0x28]
d900c mov r8, r1
d900e ldr r1, [pc, #0x13c] ; 0x20062c00
d9010 add.w lr, r1, #4
d9014 add.w ip, lr, #4
d9018 add.w r7, ip, #4
d901c str r0, [r1]
d901e adds r6, r7, #4
d9020 ldrb.w r0, [r8, #0x18]
d9024 adds r4, r6, #4
d9026 str.w r0, [lr]
d902a adds r5, r4, #4
d902c adds r3, r5, #4
d902e adds r2, r3, #4
d9030 adds r1, r2, #4
d9032 ldr.w r0, [r8, #0x4c]
d9036 str.w r0, [ip]
d903a ldr.w r0, [r8, #0x38]
d903e str r0, [r7]
d9040 ldr.w r0, [r8, #0x1c]
d9044 str r0, [r6]
d9046 ldr.w r0, [r8, #0x2c]
d904a str r0, [r4]
d904c ldr.w r0, [r8]
d9050 str r0, [r5]
d9052 ldr.w r0, [r8, #0x5c]
d9056 str r0, [r3]
d9058 ldr.w r0, [r8, #0xc]
d905c str r0, [r2]
d905e ldrb.w r0, [r8, #0x48]
d9062 str r0, [r1]
d9064 ldr.w r0, [r8, #0x4c]
d9068 cbz r0, #0x100d908c
d906a adds r4, r1, #4
d906c ldr r1, [pc, #0xdc] ; 0x20062c00
d906e adds r3, r4, #4
d9070 ldrh.w r0, [r8, #0x54]
d9074 adds r2, r3, #4
d9076 adds r1, #0x40
d9078 str r0, [r4]
d907a ldrh.w r0, [r8, #0x56]
d907e str r0, [r3]
d9080 ldr.w r0, [r8, #0x50]
d9084 str r0, [r2]
d9086 ldr.w r0, [r8, #0x58]
d908a str r0, [r1]
d908c ldr.w r0, [r8, #0x38]
d9090 cbz r0, #0x100d90b6
d9092 ldr r4, [pc, #0xb8] ; 0x20062c00
d9094 ldr r1, [pc, #0xb4] ; 0x20062c00
d9096 adds r4, #0x44
d9098 ldrh.w r0, [r8, #0x40]
d909c adds r3, r4, #4
d909e adds r2, r3, #4
d90a0 adds r1, #0x5c
d90a2 str r0, [r4]
d90a4 ldrh.w r0, [r8, #0x42]
d90a8 str r0, [r3]
d90aa ldr.w r0, [r8, #0x3c]
d90ae str r0, [r2]
d90b0 ldr.w r0, [r8, #0x44]
d90b4 str r0, [r1]
d90b6 ldr r3, [pc, #0x94] ; 0x20062c00
d90b8 ldr.w r0, [r8, #0x6c]
d90bc adds r3, #0x60
d90be adds r2, r3, #4
d90c0 adds r1, r2, #4
d90c2 str r0, [r3]
d90c4 ldrb.w r0, [r8, #0x70]
d90c8 str r0, [r2]
d90ca ldrb.w r0, [r8, #0x71]
d90ce str r0, [r1]
d90d0 ldr.w r0, [r8, #0x1c]
d90d4 cbz r0, #0x100d90ee
d90d6 adds r3, r1, #4
d90d8 ldr.w r0, [r8, #0x20]
d90dc adds r1, r3, #4
d90de adds r2, r1, #4
d90e0 str r0, [r3]
d90e2 ldrh.w r0, [r8, #0x24]
d90e6 str r0, [r1]
d90e8 ldrh.w r0, [r8, #0x26]
d90ec str r0, [r2]
d90ee ldr.w r0, [r8, #0x2c]
d90f2 cbz r0, #0x100d910e
d90f4 ldr r3, [pc, #0x54] ; 0x20062c00
d90f6 ldr.w r0, [r8, #0x30]
d90fa adds r3, #0x78
d90fc adds r1, r3, #4
d90fe adds r2, r1, #4
d9100 str r0, [r3]
d9102 ldrh.w r0, [r8, #0x34]
d9106 str r0, [r1]
d9108 ldrh.w r0, [r8, #0x36]
d910c str r0, [r2]
d910e ldr.w r0, [r8]
d9112 cbz r0, #0x100d912e
d9114 ldr r3, [pc, #0x34] ; 0x20062c00
d9116 ldr.w r0, [r8, #4]
d911a adds r3, #0x84
d911c adds r2, r3, #4
d911e adds r1, r2, #4
d9120 str r0, [r3]
d9122 ldrh.w r0, [r8, #8]
d9126 str r0, [r2]
d9128 ldrh.w r0, [r8, #0xa]
d912c str r0, [r1]
d912e ldr.w r0, [r8, #0x5c]
d9132 cbz r0, #0x100d9170
d9134 ldr r4, [pc, #0x14] ; 0x20062c00
d9136 b #0x100d9150
d9138 movs r0, #0
d913a movs r0, #6
d913c movs r4, #0
d913e movs r0, #6
d9140 movs r7, #0xb0
d9142 movs r0, #6
d9144 movs r5, #0
d9146 movs r0, #6
d9148 cmp r0, #0xb4
d914a movs r0, #6
d914c cmp r4, #0
d914e movs r0, #6
d9150 adds r4, #0x90
d9152 ldr.w r0, [r8, #0x60]
d9156 adds r2, r4, #4
d9158 adds r3, r2, #4
d915a adds r1, r3, #4
d915c str r0, [r4]
d915e ldrh.w r0, [r8, #0x64]
d9162 str r0, [r2]
d9164 ldrh.w r0, [r8, #0x66]
d9168 str r0, [r3]
d916a ldrh.w r0, [r8, #0x68]
d916e str r0, [r1]
d9170 ldr.w r0, [r8, #0xc]
d9174 cmp r0, #0
d9176 beq #0x100d9190
d9178 ldr r3, [pc, #0xc8] ; 0x20062ca0
d917a ldr.w r0, [r8, #0x10]
d917e adds r2, r3, #4
d9180 adds r1, r2, #4
d9182 str r0, [r3]
d9184 ldrh.w r0, [r8, #0x14]
d9188 str r0, [r2]
d918a ldrh.w r0, [r8, #0x16]
d918e str r0, [r1]
d9190 pop.w {r4, r5, r6, r7, r8, pc}
d9194 push {r4, r5, r6, lr}
d9196 ldr r5, [pc, #0xac] ; 0x20062ca0
d9198 movs r0, #0
d919a subs r5, #0x98
d919c adds r1, r5, #4
d919e adds r2, r1, #4
d91a0 adds r3, r2, #4
d91a2 str r0, [r5]
d91a4 adds r4, r3, #4
d91a6 str r0, [r1]
d91a8 adds r5, r4, #4
d91aa adds r6, r5, #4
d91ac str r0, [r2]
d91ae str r0, [r3]
d91b0 str r0, [r4]
d91b2 str r0, [r5]
d91b4 str r0, [r6]
d91b6 pop {r4, r5, r6, pc}
d91b8 cmp r1, #7
d91ba bhs #0x100d91f0
d91bc tbb [pc, r1]
d91c0 lsls r4, r0, #0x1c
d91c2 lsrs r1, r1, #0x10
d91c4 asrs r7, r1, #8
d91c6 movs r5, r2
d91c8 ldr r0, [pc, #0x78] ; 0x20062ca0
d91ca subs r0, #0x1c
d91cc b #0x100d91ee
d91ce ldr r0, [pc, #0x74] ; 0x20062ca0
d91d0 b #0x100d91ee
d91d2 ldr r0, [pc, #0x70] ; 0x20062ca0
d91d4 subs r0, #0x34
d91d6 b #0x100d91ee
d91d8 ldr r0, [pc, #0x68] ; 0x20062ca0
d91da subs r0, #0x28
d91dc b #0x100d91ee
d91de ldr r0, [pc, #0x64] ; 0x20062ca0
d91e0 subs r0, #0x54
d91e2 b #0x100d91ee
d91e4 ldr r0, [pc, #0x5c] ; 0x20062ca0
d91e6 subs r0, #0x70
d91e8 b #0x100d91ee
d91ea ldr r0, [pc, #0x58] ; 0x20062ca0
d91ec subs r0, #0x10
d91ee str r2, [r0]
d91f0 bx lr
d91f2 cmp r1, #4
d91f4 beq #0x100d9210
d91f6 cmp r1, #5
d91f8 bne #0x100d920e
d91fa ldr r0, [pc, #0x48] ; 0x20062ca0
d91fc subs r0, #0x68
d91fe subs r3, r0, #4
d9200 ldr r1, [r0]
d9202 adds r0, r0, #4
d9204 str r1, [r2]
d9206 ldr r1, [r3]
d9208 str r1, [r2, #8]
d920a ldr r0, [r0]
d920c str r0, [r2, #4]
d920e bx lr
d9210 ldr r0, [pc, #0x30] ; 0x20062ca0
d9212 subs r0, #0x4c
d9214 subs r3, r0, #4
d9216 ldr r1, [r0]
d9218 adds r0, r0, #4
d921a b #0x100d9204
d921c ldr r0, [pc, #0x28] ; 0x200629cc
d921e ldr r0, [r0]
d9220 uxtb r0, r0
d9222 bx lr
d9224 ldr r0, [pc, #0x20] ; 0x200629cc
d9226 adds r0, r0, #4
d9228 ldr r0, [r0]
d922a uxtb r0, r0
d922c bx lr
d922e ldr r0, [pc, #0x18] ; 0x200629cc
d9230 adds r0, #8
d9232 ldr r0, [r0]
d9234 uxth r0, r0
d9236 bx lr
d9238 ldr r0, [pc, #0xc] ; 0x200629cc
d923a adds r0, #0xc
d923c ldr r0, [r0]
d923e uxtb r0, r0
d9240 bx lr
d9242 movs r0, r0
d9244 cmp r4, #0xa0
d9246 movs r0, #6
d9248 cmp r1, #0xcc
d924a movs r0, #6
d924c push {r0, r1, r2, r3, r4, r5, r6, lr}
d924e ldr r0, [pc, #0x3f8] ; 0x20065424
d9250 ldr r1, [pc, #0x3f4] ; 0x20065424
d9252 ldr r3, [pc, #0x3f4] ; 0x20065424
d9254 adds r1, #0xec
d9256 ldr r4, [r0]
d9258 adds r3, #0xf4
d925a str r4, [sp]
d925c adds r2, r3, #4
d925e ldr r5, [r1]
d9260 str r5, [sp, #4]
d9262 ldr r4, [pc, #0x3e8] ; 0xc1806be0
d9264 ldr r5, [r3]
d9266 str r5, [sp, #8]
d9268 ldr r5, [r2]
d926a str r5, [sp, #0xc]
d926c ldr r5, [sp]
d926e str r5, [r0]
d9270 ldr r0, [sp, #4]
d9272 str r0, [r1]
d9274 ldr r0, [sp, #8]
d9276 str r0, [r3]
d9278 ldr r0, [sp, #0xc]
d927a str r0, [r2]
d927c ldr r2, [r4, #0x14]
d927e cmp r2, #0
d9280 beq #0x100d9288
d9282 ldr r0, [pc, #0x3cc] ; 0x41091005
d9284 mov r1, sp
d9286 blx r2
d9288 pop {r0, r1, r2, r3, r4, r5, r6, pc}
d928a ldr r0, [pc, #0x3bc] ; 0x20065424
d928c ldr r2, [pc, #0x3bc] ; 0xc1806be0
d928e adds r0, #0xe4
d9290 ldr r1, [r0]
d9292 str r1, [r0]
d9294 ldr r2, [r2, #0x10]
d9296 cmp r2, #0
d9298 beq #0x100d92a0
d929a ldr r0, [pc, #0x3b4] ; 0x41091005
d929c subs r0, r0, #1
d929e bx r2
d92a0 bx lr
d92a2 push {r0, r1, r2, r3, r4, lr}
d92a4 ldr r0, [pc, #0x3ac] ; 0x20065000
d92a6 ldr r1, [pc, #0x3a4] ; 0xc1806be0
d92a8 ldr r2, [r0, #0x24]
d92aa str r2, [sp]
d92ac ldr.w r2, [r0, #0x110]
d92b0 str r2, [sp, #4]
d92b2 ldr.w r2, [r0, #0x118]
d92b6 str r2, [sp, #8]
d92b8 ldr.w r2, [r0, #0x11c]
d92bc str r2, [sp, #0xc]
d92be ldr r2, [sp]
d92c0 str r2, [r0, #0x24]
d92c2 ldr r2, [sp, #4]
d92c4 str.w r2, [r0, #0x110]
d92c8 ldr r2, [sp, #8]
d92ca str.w r2, [r0, #0x118]
d92ce ldr r2, [sp, #0xc]
d92d0 str.w r2, [r0, #0x11c]
d92d4 ldr r2, [r1, #0xc]
d92d6 cmp r2, #0
d92d8 beq #0x100d92e2
d92da ldr r0, [pc, #0x374] ; 0x41091005
d92dc mov r1, sp
d92de subs r0, r0, #2
d92e0 blx r2
d92e2 pop {r0, r1, r2, r3, r4, pc}
d92e4 ldr r0, [pc, #0x36c] ; 0x20065000
d92e6 ldr r2, [pc, #0x364] ; 0xc1806be0
d92e8 ldr.w r1, [r0, #0x108]
d92ec str.w r1, [r0, #0x108]
d92f0 ldr r2, [r2, #8]
d92f2 cmp r2, #0
d92f4 beq #0x100d92fc
d92f6 ldr r0, [pc, #0x358] ; 0x41091005
d92f8 subs r0, r0, #3
d92fa bx r2
d92fc bx lr
d92fe ldr r0, [pc, #0x358] ; 0x20064000
d9300 ldr r2, [pc, #0x348] ; 0xc1806be0
d9302 ldr r1, [r0, #0x14]
d9304 str r1, [r0, #0x14]
d9306 ldr r2, [r2, #4]
d9308 cmp r2, #0
d930a beq #0x100d9312
d930c ldr r0, [pc, #0x340] ; 0x41091005
d930e subs r0, r0, #4
d9310 bx r2
d9312 bx lr
d9314 ldr r1, [pc, #0x334] ; 0xc1806be0
d9316 movw r0, #0x11c
d931a push {r4, lr}
d931c bl #0x101bbf9e
d9320 ldr r1, [pc, #0x338] ; 0x100d92ff
d9322 movs r0, #0x59
d9324 bl #0x101aeea6
d9328 ldr r1, [pc, #0x334] ; 0x100d92e5
d932a movs r0, #0x5a
d932c bl #0x101aeea6
d9330 ldr r1, [pc, #0x330] ; 0x100d92a3
d9332 movs r0, #0x5b
d9334 bl #0x101aeea6
d9338 ldr r1, [pc, #0x32c] ; 0x100d928b
d933a movs r0, #0x5c
d933c bl #0x101aeea6
d9340 ldr r1, [pc, #0x328] ; 0x100d924d
d9342 movs r0, #0x5d
d9344 bl #0x101aeea6
d9348 pop.w {r4, lr}
d934c ldr r0, [pc, #0x32c] ; 0xc1d4407c
d934e adr r1, #0x320
d9350 b.w #0x10172e9c
d9354 movw r0, #0x11a
d9358 push {r4, lr}
d935a bl #0x101bbfb4
d935e ldr r1, [pc, #0x2ec] ; 0xc1806be0
d9360 subs r1, r1, #4
d9362 str r0, [r1]
d9364 pop {r4, pc}
d9366 cmp r1, #1
d9368 beq #0x100d936e
d936a cmp r1, #2
d936c bne #0x100d937e
d936e ldr r0, [pc, #0x2dc] ; 0xc1806be0
d9370 movs r2, #0
d9372 movw r1, #0x800
d9376 subs r0, r0, #4
d9378 ldr r0, [r0]
d937a b.w #0x1011764e
d937e bx lr
d9380 cmp r1, #1
d9382 beq #0x100d9388
d9384 cmp r1, #2
d9386 bne #0x100d9396
d9388 movs r2, #1
d938a ldr r0, [pc, #0x2c0] ; 0xc1806be0
d938c lsls r1, r2, #0xb
d938e subs r0, r0, #4
d9390 ldr r0, [r0]
d9392 b.w #0x1011764e
d9396 bx lr
d9398 push {r4, r5, r6, lr}
d939a cmp r1, #1
d939c beq #0x100d93a2
d939e cmp r1, #2
d93a0 bne #0x100d93be
d93a2 ldr r4, [pc, #0x2a8] ; 0xc1806be0
d93a4 movs r2, #1
d93a6 subs r4, r4, #4
d93a8 lsls r5, r2, #0xb
d93aa mov r1, r5
d93ac ldr r0, [r4]
d93ae bl #0x1011764e
d93b2 ldr r0, [r4]
d93b4 mov r1, r5
d93b6 pop.w {r4, r5, r6, lr}
d93ba b.w #0x101176a2
d93be pop {r4, r5, r6, pc}
d93c0 bx lr
d93c2 bx lr
d93c4 bx lr
d93c6 push.w {r4, r5, r6, r7, r8, lr}
d93ca mov r4, r1
d93cc ldrh r1, [r1, #0xa]
d93ce ldr.w r8, [pc, #0x2b0] ; 0x20061000
d93d2 ldrb r2, [r4, #8]
d93d4 lsls r5, r1, #0x12
d93d6 ldrb r6, [r4, #7]
d93d8 and r2, r2, #0x3f
d93dc ldrb r0, [r4, #6]
d93de and r6, r6, #0x3f
d93e2 ldrb r3, [r4, #5]
d93e4 orr.w r5, r5, r2, lsl #12
d93e8 ldrb r1, [r4, #4]
d93ea orr.w r6, r5, r6, lsl #6
d93ee ldr r2, [r4]
d93f0 orr.w r6, r6, r0, lsl #3
d93f4 mov r0, r8
d93f6 orr.w r3, r6, r3, lsl #2
d93fa ldr r6, [pc, #0x284] ; 0x20061000
d93fc movs r5, #0
d93fe adds r6, #0xa0
d9400 orr.w r1, r3, r1, lsl #1
d9404 orrs r1, r2
d9406 str.w r1, [r8, #0x28]
d940a ldrb r2, [r4, #0x10]
d940c ldr r1, [r4, #0xc]
d940e orr.w r1, r1, r2, lsl #1
d9412 str.w r1, [r8, #0x2c]
d9416 ldrh r1, [r4, #0x14]
d9418 str.w r1, [r8, #0x30]
d941c ldrh r1, [r4, #0x18]
d941e str.w r1, [r8, #0x34]
d9422 ldrh r1, [r4, #0x16]
d9424 str.w r1, [r8, #0x38]
d9428 ldr r1, [r4, #0x1c]
d942a str r1, [r0, #0x3c]
d942c ldrb.w r1, [r4, #0x20]
d9430 str r1, [r0, #0x40]
d9432 ldrh r1, [r4, #0x24]
d9434 str r1, [r0, #0x44]
d9436 ldrb.w r1, [r4, #0x26]
d943a str r1, [r0, #0x48]
d943c adds r7, r4, r5
d943e add.w r0, r7, #0x28
d9442 bl #0x1020673c
d9446 ldrb.w r1, [r7, #0x27]
d944a adds r5, r5, #4
d944c uxtb r5, r5
d944e orr.w r0, r1, r0, lsl #8
d9452 cmp r5, #0x10
d9454 stm r6!, {r0}
d9456 blo #0x100d943c
d9458 ldr r1, [pc, #0x224] ; 0x20061000
d945a adds r1, #0xb8
d945c movs r0, #0
d945e adds r2, r4, r0
d9460 adds r3, r0, #2
d9462 uxtb r0, r3
d9464 ldrb.w r3, [r2, #0x37]
d9468 cmp r0, #0x10
d946a ldrb.w r2, [r2, #0x38]
d946e orr.w r2, r3, r2, lsl #16
d9472 stm r1!, {r2}
d9474 blo #0x100d945e
d9476 ldr r0, [r4, #0x50]
d9478 movs r1, #1
d947a movs r2, #0
d947c mov r5, r8
d947e str.w r0, [r8, #0xf8]
d9482 ldrb.w r0, [r4, #0x59]
d9486 ldrb.w r3, [r4, #0x58]
d948a ldr r6, [r4, #0x54]
d948c lsls r0, r0, #0x10
d948e orr.w r0, r0, r3, lsl #8
d9492 orrs r0, r6
d9494 str.w r0, [r8, #0x100]
d9498 ldr r0, [r4, #0x7c]
d949a cbz r0, #0x100d94a2
d949c str.w r1, [r5, #0x138]
d94a0 b #0x100d94a6
d94a2 str.w r2, [r5, #0x138]
d94a6 ldr.w r0, [r4, #0x80]
d94aa cbz r0, #0x100d94b2
d94ac str.w r1, [r5, #0x13c]
d94b0 b #0x100d94b6
d94b2 str.w r2, [r5, #0x13c]
d94b6 movs r6, #0
d94b8 ldr r7, [pc, #0x1c8] ; 0x20061104
d94ba add.w r0, r4, r6, lsl #1
d94be adds r0, #0x5a
d94c0 bl #0x1020673c
d94c4 stm r7!, {r0}
d94c6 adds r6, r6, #2
d94c8 uxtb r6, r6
d94ca cmp r6, #0x10
d94cc blo #0x100d94ba
d94ce ldr r0, [pc, #0x1ac] ; 0xc1d4407c
d94d0 bl #0x10172f44
d94d4 ldrb r1, [r4, #0x48]!
d94d8 ldr.w r0, [r5, #0xe8]
d94dc bfi r0, r1, #0, #1
d94e0 str.w r0, [r5, #0xe8]
d94e4 ldr.w r0, [r5, #0xf4]
d94e8 ldrb r1, [r4, #4]
d94ea bfi r0, r1, #0, #1
d94ee str.w r0, [r5, #0xf4]
d94f2 pop.w {r4, r5, r6, r7, r8, lr}
d94f6 ldr r0, [pc, #0x184] ; 0xc1d4407c
d94f8 b.w #0x10172f3e
d94fc ldr r0, [pc, #0x180] ; 0x20061000
d94fe str r1, [r0, #0x10]
d9500 bx lr
d9502 ldr r3, [pc, #0x17c] ; 0x20061000
d9504 push {r4, r5, r6, r7, lr}
d9506 adds r3, #0x14
d9508 movs r0, #0
d950a adds r2, r1, r0
d950c ldrb r4, [r1, r0]
d950e adds r0, r0, #6
d9510 ldrb r5, [r2, #5]
d9512 uxtb r0, r0
d9514 ldrb r7, [r2, #3]
d9516 and r4, r4, #0x1f
d951a ldrb r6, [r2, #4]
d951c lsls r5, r5, #0x1b
d951e ldrb.w ip, [r2, #2]
d9522 and r6, r6, #0x1f
d9526 ldrb r2, [r2, #1]
d9528 lsrs r5, r5, #2
d952a and lr, r7, #0x1f
d952e and r7, ip, #0x1f
d9532 orr.w r5, r5, r6, lsl #20
d9536 and r2, r2, #0x1f
d953a orr.w r5, r5, lr, lsl #15
d953e orr.w r5, r5, r7, lsl #10
d9542 orr.w r2, r5, r2, lsl #5
d9546 orr.w r2, r2, r4
d954a cmp r0, #0x18
d954c stm r3!, {r2}
d954e blo #0x100d950a
d9550 pop {r4, r5, r6, r7, pc}
d9552 push.w {r4, r5, r6, r7, r8, lr}
d9556 ldr r6, [pc, #0xf4] ; 0xc1806be0
d9558 movs r5, r2
d955a mov.w r7, #0x20000
d955e mov r4, r1
d9560 sub.w r6, r6, #4
d9564 beq #0x100d9570
d9566 ldr r0, [r6]
d9568 movs r2, #0
d956a mov r1, r7
d956c bl #0x1011761e
d9570 ldr r0, [pc, #0x10c] ; 0x20061000
d9572 cmp r5, #0
d9574 ldr r1, [r4]
d9576 str.w r1, [r0, #0x224]
d957a ldr r1, [r4, #4]
d957c str.w r1, [r0, #0x228]
d9580 ldrh r1, [r4, #8]
d9582 str.w r1, [r0, #0x22c]
d9586 ldrh r1, [r4, #0xa]
d9588 rev16 r1, r1
d958a str.w r1, [r0, #0x230]
d958e ldrh r2, [r4, #0x10]
d9590 ldrd r3, r1, [r4, #0x14]
d9594 ldrb r5, [r4, #0xc]
d9596 lsl.w r2, r2, #0x10
d959a orr.w r2, r2, r3, lsl #8
d959e orr.w r1, r1, r5, lsl #24
d95a2 orr.w r1, r1, r2
d95a6 str.w r1, [r0, #0x240]
d95aa ldrh r2, [r4, #0x1c]
d95ac ldrb r1, [r4, #0x1e]
d95ae orr.w r1, r1, r2, lsl #16
d95b2 str.w r1, [r0, #0x248]
d95b6 ldrh r1, [r4, #0x20]
d95b8 str.w r1, [r0, #0x24c]
d95bc beq #0x100d95cc
d95be ldr r0, [r6]
d95c0 mov r1, r7
d95c2 pop.w {r4, r5, r6, r7, r8, lr}
d95c6 movs r2, #1
d95c8 b.w #0x1011761e
d95cc pop.w {r4, r5, r6, r7, r8, pc}
d95d0 ldr r0, [pc, #0xac] ; 0x20061000
d95d2 str.w r1, [r0, #0x200]
d95d6 bx lr
d95d8 push {r4, r5, r6, lr}
d95da ldr r5, [pc, #0xac] ; 0x20061204
d95dc movs r4, #0
d95de mov r6, r1
d95e0 adds r0, r6, r4
d95e2 adds r0, r0, #1
d95e4 bl #0x1020673c
d95e8 ldrb r1, [r6, r4]
d95ea adds r4, r4, #4
d95ec uxtb r4, r4
d95ee orr.w r0, r1, r0, lsl #8
d95f2 cmp r4, #0x18
d95f4 stm r5!, {r0}
d95f6 blo #0x100d95e0
d95f8 pop {r4, r5, r6, pc}
d95fa ldr r0, [pc, #0x84] ; 0x20061000
d95fc str.w r1, [r0, #0x21c]
d9600 bx lr
d9602 ldr r0, [pc, #0x7c] ; 0x20061000
d9604 str.w r1, [r0, #0x220]
d9608 bx lr
d960a push {r4, r5, r6, lr}
d960c ldr r5, [pc, #0x70] ; 0x20061000
d960e mov r4, r1
d9610 ldrh r0, [r1]
d9612 rev16 r0, r0
d9614 str r0, [r5, #0x5c]
d9616 ldrb r0, [r1, #4]
d9618 str r0, [r5, #0x60]
d961a adds r0, r1, #6
d961c adds r5, #0x5c
d961e bl #0x1020673c
d9622 ldrb r1, [r4, #5]
d9624 orr.w r0, r1, r0, lsl #8
d9628 str r0, [r5, #8]
d962a ldrb r0, [r4, #9]
d962c str r0, [r5, #0xc]
d962e ldrb r0, [r4, #0xa]
d9630 str r0, [r5, #0x10]
d9632 ldr r1, [r4, #0xc]
d9634 ldrb r0, [r4, #0xb]
d9636 orr.w r0, r0, r1, lsl #8
d963a str r0, [r5, #0x58]
d963c ldrb r1, [r4, #0x10]
d963e ldrb r0, [r4, #0xf]
d9640 orr.w r0, r0, r1, lsl #16
d9644 b #0x100d968c
d9646 movs r0, r0
d9648 strb r4, [r4, r0]
d964a movs r0, #6
d964c ldr r0, [r4, #0x3c]
d964e stm r1!, {r7}
d9650 asrs r5, r0, #0x20
d9652 asrs r1, r1
d9654 str r0, [r0, r0]
d9656 movs r0, #6
d9658 ands r0, r0
d965a movs r0, #6
d965c str r2, [sp, #0x3fc]
d965e asrs r5, r1, #0x20
d9660 str r2, [sp, #0x394]
d9662 asrs r5, r1, #0x20
d9664 str r2, [sp, #0x28c]
d9666 asrs r5, r1, #0x20
d9668 str r2, [sp, #0x22c]
d966a asrs r5, r1, #0x20
d966c str r2, [sp, #0x134]
d966e asrs r5, r1, #0x20
d9670 add r3, sl
d9672 strh r5, [r0, r5]
d9674 add r0, r4
d9676 ldr r2, [r6, #0x14]
d9678 str r6, [r6, #0x54]
d967a lsls r2, r6, #1
d967c eors r4, r7
d967e stm r1!, {r2, r4, r6, r7}
d9680 asrs r0, r0, #0x20
d9682 movs r0, #6
d9684 asrs r4, r0, #4
d9686 movs r0, #6
d9688 asrs r4, r0, #8
d968a movs r0, #6
d968c str.w r0, [r5, #0x84]
d9690 ldrb r1, [r4, #0x12]
d9692 ldrb r0, [r4, #0x11]
d9694 orr.w r0, r0, r1, lsl #16
d9698 str.w r0, [r5, #0x88]
d969c ldrh r0, [r4, #0x18]
d969e str r0, [r5, #0x14]
d96a0 ldrh r0, [r4, #0x1c]
d96a2 str r0, [r5, #0x18]
d96a4 ldrh r0, [r4, #0x1a]
d96a6 str r0, [r5, #0x1c]
d96a8 ldr r0, [r4, #0x20]
d96aa str r0, [r5, #0x20]
d96ac ldr r0, [r4, #0x24]
d96ae str r0, [r5, #0x24]
d96b0 ldrh r0, [r4, #0x28]
d96b2 str r0, [r5, #0x28]
d96b4 ldrb.w r0, [r4, #0x2a]
d96b8 str r0, [r5, #0x2c]
d96ba ldr r1, [r4, #0x2c]
d96bc ldrb.w r0, [r4, #0x2b]
d96c0 orr.w r0, r0, r1, lsl #8
d96c4 str r0, [r5, #0x30]
d96c6 ldrb.w r0, [r4, #0x2f]
d96ca str r0, [r5, #0x34]
d96cc ldrh r0, [r4, #0x30]
d96ce rev16 r0, r0
d96d0 str r0, [r5, #0x38]
d96d2 ldr r0, [r4, #0x38]
d96d4 str.w r0, [r5, #0xa0]
d96d8 ldrb.w r0, [r4, #0x41]
d96dc ldrb.w r1, [r4, #0x40]
d96e0 ldr r2, [r4, #0x3c]
d96e2 lsls r0, r0, #0x10
d96e4 orr.w r0, r0, r1, lsl #8
d96e8 orrs r0, r2
d96ea str.w r0, [r5, #0xd0]
d96ee add.w r0, r4, #0x42
d96f2 bl #0x1020673c
d96f6 str.w r0, [r5, #0xd4]
d96fa add.w r0, r4, #0x46
d96fe bl #0x1020673c
d9702 str.w r0, [r5, #0xd8]
d9706 ldr r0, [pc, #0x3f8] ; 0xc1d4407c
d9708 bl #0x10172f44
d970c ldrb r1, [r4, #0x14]
d970e ldr.w r0, [r5, #0x8c]
d9712 bfi r0, r1, #1, #1
d9716 str.w r0, [r5, #0x8c]
d971a ldr.w r0, [r5, #0x98]
d971e ldrb.w r1, [r4, #0x34]
d9722 bfi r0, r1, #1, #1
d9726 str.w r0, [r5, #0x98]
d972a pop.w {r4, r5, r6, lr}
d972e ldr r0, [pc, #0x3d0] ; 0xc1d4407c
d9730 b.w #0x10172f3e
d9734 ldr r3, [pc, #0x3cc] ; 0x20061000
d9736 and r2, r2, #0xf
d973a push {r4, lr}
d973c ldr r0, [r3]
d973e cmp r1, #5
d9740 bhs #0x100d977a
d9742 tbb [pc, r1]
d9746 lsls r3, r0, #0x1c
d9748 asrs r4, r1, #4
d974a movs r6, r2
d974c bic r0, r0, #0xf
d9750 orrs r0, r2
d9752 b #0x100d977a
d9754 bic r0, r0, #0xf0
d9758 orr.w r0, r0, r2, lsl #4
d975c b #0x100d977a
d975e bic r0, r0, #0xf00
d9762 orr.w r0, r0, r2, lsl #8
d9766 b #0x100d977a
d9768 bic r0, r0, #0xf000
d976c orr.w r0, r0, r2, lsl #12
d9770 b #0x100d977a
d9772 bic r0, r0, #0xf00000
d9776 orr.w r0, r0, r2, lsl #20
d977a str r0, [r3]
d977c pop {r4, pc}
d977e ldr r0, [pc, #0x384] ; 0x20061000
d9780 str r1, [r0, #4]
d9782 str r2, [r0, #0x24]
d9784 bx lr
d9786 ldr r0, [pc, #0x37c] ; 0x20061000
d9788 ldr r2, [r1]
d978a str.w r2, [r0, #0x250]
d978e ldrh r2, [r1, #4]
d9790 str.w r2, [r0, #0x254]
d9794 ldr r2, [r1, #8]
d9796 str.w r2, [r0, #0x258]
d979a ldr r2, [r1, #0xc]
d979c ror.w r2, r2, #0x10
d97a0 str.w r2, [r0, #0x25c]
d97a4 ldr r1, [r1, #0x10]
d97a6 ror.w r1, r1, #0x10
d97aa str.w r1, [r0, #0x260]
d97ae bx lr
d97b0 ldr r0, [pc, #0x350] ; 0x20061000
d97b2 str.w r1, [r0, #0x264]
d97b6 str.w r2, [r0, #0x268]
d97ba bx lr
d97bc ldr r0, [pc, #0x344] ; 0x20061000
d97be push {r4, r5, lr}
d97c0 ldr r2, [r1]
d97c2 str.w r2, [r0, #0x234]
d97c6 ldr r2, [r1, #4]
d97c8 str.w r2, [r0, #0x238]
d97cc ldrh r2, [r1, #8]
d97ce str.w r2, [r0, #0x23c]
d97d2 ldrb r2, [r1, #0x11]
d97d4 ldr r4, [r1, #0xc]
d97d6 ldrb r3, [r1, #0x10]
d97d8 lsls r2, r2, #3
d97da orr.w r2, r2, r4, lsl #2
d97de orrs r2, r3
d97e0 str.w r2, [r0, #0x244]
d97e4 ldrb r3, [r1, #0x13]
d97e6 ldrb r2, [r1, #0x12]
d97e8 orr.w r2, r2, r3, lsl #16
d97ec str.w r2, [r0, #0x26c]
d97f0 ldrb r3, [r1, #0x15]
d97f2 ldrb r2, [r1, #0x14]
d97f4 orr.w r2, r2, r3, lsl #16
d97f8 str.w r2, [r0, #0x270]
d97fc ldrb r3, [r1, #0x17]
d97fe ldrb r2, [r1, #0x16]
d9800 orr.w r2, r2, r3, lsl #16
d9804 str.w r2, [r0, #0x274]
d9808 ldrh r3, [r1, #0x1a]
d980a ldrb r2, [r1, #0x1c]
d980c ldrh r4, [r1, #0x18]
d980e ubfx r5, r3, #0, #0xa
d9812 lsls r2, r2, #0x18
d9814 orr.w r2, r2, r5, lsl #12
d9818 ubfx r3, r4, #0, #0xa
d981c orrs r2, r3
d981e str.w r2, [r0, #0x278]
d9822 ldrh r2, [r1, #0x1e]
d9824 str.w r2, [r0, #0x27c]
d9828 ldrb.w r2, [r1, #0x20]
d982c str.w r2, [r0, #0x280]
d9830 ldrh r2, [r1, #0x22]
d9832 str.w r2, [r0, #0x284]
d9836 ldrh r2, [r1, #0x24]
d9838 str.w r2, [r0, #0x288]
d983c ldrh r1, [r1, #0x26]
d983e str.w r1, [r0, #0x28c]
d9842 pop {r4, r5, pc}
d9844 push {r4, r5, lr}
d9846 ldrd r0, r4, [sp, #0xc]
d984a lsls r5, r4, #4
d984c ldr r4, [pc, #0x2b4] ; 0x20061000
d984e orr.w r0, r5, r0, lsl #3
d9852 orr.w r0, r0, r3, lsl #2
d9856 orr.w r0, r0, r2, lsl #1
d985a orrs r0, r1
d985c str.w r0, [r4, #0xec]
d9860 pop {r4, r5, pc}
d9862 ldr r0, [pc, #0x2a0] ; 0x20061000
d9864 ldr r2, [r0]
d9866 ldr.w r3, [r0, #0x300]
d986a ands r3, r2
d986c str r3, [r1]
d986e ldr.w r3, [r0, #0x304]
d9872 ands r3, r2
d9874 str r3, [r1, #4]
d9876 ldr.w r3, [r0, #0x308]
d987a ands r3, r2
d987c str r3, [r1, #8]
d987e ldr.w r3, [r0, #0x30c]
d9882 ands r3, r2
d9884 str r3, [r1, #0xc]
d9886 ldr.w r0, [r0, #0x310]
d988a ands r0, r2
d988c str r0, [r1, #0x10]
d988e bx lr
d9890 push {r4, r5, r6, r7, lr}
d9892 ldr r2, [pc, #0x274] ; 0x20061314
d9894 movs r0, #0
d9896 ldm r2!, {r3}
d9898 adds r5, r1, r0
d989a adds r4, r0, #2
d989c strb r3, [r1, r0]
d989e lsrs r6, r3, #0x10
d98a0 strb r6, [r5, #1]
d98a2 uxtb r0, r4
d98a4 cmp r0, #0x18
d98a6 blo #0x100d9896
d98a8 ldr r3, [pc, #0x25c] ; 0x20061314
d98aa adds r3, #0x30
d98ac movs r0, #0
d98ae ldm r3!, {r2}
d98b0 adds r4, r1, r0
d98b2 adds r5, r0, #4
d98b4 uxtb r0, r5
d98b6 and r5, r2, #7
d98ba strb r5, [r4, #0x18]
d98bc ubfx r6, r2, #8, #3
d98c0 strb r6, [r4, #0x19]
d98c2 ubfx r7, r2, #0x10, #3
d98c6 strb r7, [r4, #0x1a]
d98c8 cmp r0, #0x18
d98ca ubfx r2, r2, #0x18, #3
d98ce strb r2, [r4, #0x1b]
d98d0 blo #0x100d98ae
d98d2 ldr r0, [pc, #0x230] ; 0x20061000
d98d4 ldr.w r2, [r0, #0x35c]
d98d8 strb.w r2, [r1, #0x30]
d98dc ldr.w r0, [r0, #0x360]
d98e0 strb.w r0, [r1, #0x31]
d98e4 pop {r4, r5, r6, r7, pc}
d98e6 ldr r0, [pc, #0x21c] ; 0x20061000
d98e8 ldr.w r3, [r0, #0x364]
d98ec strb r3, [r1]
d98ee ldr.w r0, [r0, #0x368]
d98f2 strb r0, [r2]
d98f4 bx lr
d98f6 ldr r0, [pc, #0x20c] ; 0x20061000
d98f8 ldr.w r3, [r0, #0x36c]
d98fc strh r3, [r1]
d98fe ldr.w r0, [r0, #0x370]
d9902 strb r0, [r2]
d9904 bx lr
d9906 ldr r1, [pc, #0x204] ; 0x1062aeac
d9908 ldr.w r0, [r1, r0, lsl #2]
d990c ldr r1, [pc, #0x200] ; 0xdff9ec00
d990e add r0, r1
d9910 bx lr
d9912 mov r0, r1
d9914 push {lr}
d9916 bl #0x100d9906
d991a ldr r1, [pc, #0x1e8] ; 0x20061000
d991c ldrb r3, [r2]
d991e add r0, r1
d9920 str.w r3, [r0, #0x400]
d9924 ldrb r1, [r2, #1]
d9926 str.w r1, [r0, #0x404]
d992a ldrb r1, [r2, #2]
d992c str.w r1, [r0, #0x408]
d9930 ldrb r1, [r2, #3]
d9932 str.w r1, [r0, #0x40c]
d9936 ldrb r1, [r2, #4]
d9938 str.w r1, [r0, #0x410]
d993c pop {pc}
d993e push {r4, r5, lr}
d9940 mov r0, r1
d9942 bl #0x100d9906
d9946 ldr r1, [pc, #0x1bc] ; 0x20061000
d9948 add r1, r0
d994a ldr.w r0, [r1, #0x414]
d994e and r3, r0, #3
d9952 strb r3, [r2]
d9954 ubfx r4, r0, #2, #2
d9958 strb r4, [r2, #1]
d995a ubfx r5, r0, #4, #2
d995e strb r5, [r2, #2]
d9960 ubfx r0, r0, #6, #2
d9964 strb r0, [r2, #3]
d9966 ldr.w r0, [r1, #0x418]
d996a and r1, r0, #0x7f
d996e strb r1, [r2, #4]
d9970 ubfx r3, r0, #7, #7
d9974 strb r3, [r2, #5]
d9976 ubfx r4, r0, #0xe, #7
d997a strb r4, [r2, #6]
d997c ubfx r0, r0, #0x15, #7
d9980 strb r0, [r2, #7]
d9982 pop {r4, r5, pc}
d9984 ldr r0, [pc, #0x18c] ; 0x20065000
d9986 cmp r1, #1
d9988 bne #0x100d998c
d998a ldr r0, [pc, #0x18c] ; 0x20065400
d998c ldr r1, [r0]
d998e cbz r2, #0x100d9996
d9990 orr r1, r1, #1
d9994 b #0x100d999a
d9996 bic r1, r1, #1
d999a cbz r3, #0x100d99a2
d999c orr r1, r1, #0x10000
d99a0 b #0x100d99a6
d99a2 bic r1, r1, #0x10000
d99a6 str r1, [r0]
d99a8 bx lr
d99aa ldr r0, [pc, #0x168] ; 0x20065000
d99ac cmp r1, #1
d99ae bne #0x100d99b2
d99b0 ldr r0, [pc, #0x164] ; 0x20065400
d99b2 ldr r1, [r0]
d99b4 cbz r2, #0x100d99bc
d99b6 orr r1, r1, #0x10
d99ba b #0x100d99c0
d99bc bic r1, r1, #0x10
d99c0 cbz r3, #0x100d99c8
d99c2 orr r1, r1, #0x100000
d99c6 b #0x100d99cc
d99c8 bic r1, r1, #0x100000
d99cc str r1, [r0]
d99ce bx lr
d99d0 ldr r0, [pc, #0x148] ; 0x20065104
d99d2 cmp r1, #1
d99d4 bne #0x100d99d8
d99d6 ldr r0, [pc, #0x148] ; 0x20065504
d99d8 ldr r1, [r0]
d99da bic r1, r1, #0xc000
d99de orr.w r1, r1, r2, lsl #14
d99e2 str r1, [r0]
d99e4 bx lr
d99e6 ldr r0, [pc, #0x134] ; 0x20065104
d99e8 cmp r1, #1
d99ea bne #0x100d99ee
d99ec ldr r0, [pc, #0x130] ; 0x20065504
d99ee ldr r0, [r0]
d99f0 ubfx r0, r0, #0xe, #8
d99f4 bx lr
d99f6 ldr r0, [pc, #0x12c] ; 0x20065004
d99f8 cmp r1, #1
d99fa bne #0x100d9a00
d99fc ldr r0, [pc, #0x118] ; 0x20065400
d99fe adds r0, r0, #4
d9a00 ldrb r3, [r2]
d9a02 ldrb r1, [r2, #1]
d9a04 bfi r1, r3, #4, #0x1c
d9a08 str r1, [r0]
d9a0a bx lr
d9a0c ldr r0, [pc, #0x118] ; 0x20065008
d9a0e cmp r1, #1
d9a10 bne #0x100d9a16
d9a12 ldr r0, [pc, #0x104] ; 0x20065400
d9a14 adds r0, #8
d9a16 ldrb r1, [r2, #1]
d9a18 ldrb r2, [r2]
d9a1a and r1, r1, #7
d9a1e orr.w r1, r1, r2, lsl #8
d9a22 str r1, [r0]
d9a24 bx lr
d9a26 ldr r0, [pc, #0x104] ; 0x2006500c
d9a28 cmp r1, #1
d9a2a bne #0x100d9a30
d9a2c ldr r0, [pc, #0xe8] ; 0x20065400
d9a2e adds r0, #0xc
d9a30 ldrb r1, [r2]
d9a32 ldrb r3, [r2, #1]
d9a34 ldrb r2, [r2, #2]
d9a36 and r3, r3, #1
d9a3a lsls r1, r1, #0xc
d9a3c orr.w r1, r1, r3, lsl #8
d9a40 orrs r1, r2
d9a42 str r1, [r0]
d9a44 bx lr
d9a46 push.w {r4, r5, r6, r7, r8, lr}
d9a4a ldr r4, [pc, #0xe4] ; 0x20065014
d9a4c cmp r1, #1
d9a4e mov r5, r2
d9a50 mov.w r6, #0
d9a54 bne #0x100d9a5a
d9a56 ldr r4, [pc, #0xc0] ; 0x20065400
d9a58 adds r4, #0x14
d9a5a ldrb r0, [r5]
d9a5c ldrb r1, [r5, #1]
d9a5e ldrb r2, [r5, #2]
d9a60 lsls r0, r0, #0x10
d9a62 orr.w r0, r0, r1, lsl #8
d9a66 orrs r0, r2
d9a68 str r0, [r4]
d9a6a adds r0, r5, #3
d9a6c bl #0x1020673c
d9a70 rev r0, r0
d9a72 ldrb r1, [r5, #6]
d9a74 bic r0, r0, #0xff
d9a78 orrs r0, r1
d9a7a str r0, [r4, #4]
d9a7c adds r4, #8
d9a7e adds r0, r5, r6
d9a80 adds r6, r6, #2
d9a82 uxtb r6, r6
d9a84 ldrb r3, [r0, #0xc]
d9a86 ldrb r2, [r0, #8]
d9a88 ldrb r1, [r0, #0xb]
d9a8a ldrb r7, [r0, #7]
d9a8c lsls r3, r3, #0x10
d9a8e orr.w r0, r1, r2, lsl #24
d9a92 cmp r6, #4
d9a94 orr.w r1, r3, r7, lsl #8
d9a98 orr.w r0, r0, r1
d9a9c stm r4!, {r0}
d9a9e blo #0x100d9a7e
d9aa0 b #0x100d95cc
d9aa2 push.w {r0, r1, r2, r4, r5, r6, r7, r8, sb, sl, fp, lr}
d9aa6 sub sp, #0x14
d9aa8 mov r8, r2
d9aaa mov.w sl, #0
d9aae ldr r0, [sp, #0x18]
d9ab0 cbz r0, #0x100d9ac2
d9ab2 ldr r0, [pc, #0x6c] ; 0x20065504
d9ab4 ldr r0, [r0]
d9ab6 ldr.w r1, [r8]
d9aba cbz r1, #0x100d9aca
d9abc orr r0, r0, #1
d9ac0 b #0x100d9ace
d9ac2 ldr r0, [pc, #0x50] ; 0x20065000
d9ac4 ldr.w r0, [r0, #0x104]
d9ac8 b #0x100d9ab6
d9aca bic r0, r0, #1
d9ace ldrb.w r4, [r8, #4]
d9ad2 ldrb.w r1, [r8, #5]
d9ad6 mov fp, r0
d9ad8 ldrb.w r2, [r8, #6]
d9adc ldrh.w r0, [r8, #8]
d9ae0 lsls r4, r4, #8
d9ae2 ldr.w r3, [r8, #0xc]
d9ae6 orr.w r1, r4, r1, lsl #4
d9aea str r0, [sp, #8]
d9aec orrs r1, r2
d9aee ldrb.w r0, [r8, #0x10]
d9af2 str r1, [sp, #0xc]
d9af4 cbz r3, #0x100d9afa
d9af6 orr r0, r0, #0x10
d9afa mov sb, r0
d9afc b #0x100d9b34
d9afe movs r0, r0
d9b00 eors r4, r7
d9b02 stm r1!, {r2, r4, r6, r7}
d9b04 asrs r0, r0, #0x20
d9b06 movs r0, #6
d9b08 asrs r4, r2, #0xc
d9b0a movs r0, #6
d9b0c add r6, sp, #0x2b0
d9b0e asrs r2, r4, #1
d9b10 .byte 0x00, 0xec
d9b12 svc #0xf9
d9b14 str r0, [r0, r0]
d9b16 movs r0, #6
d9b18 strb r0, [r0, r0]
d9b1a movs r0, #6
d9b1c str r4, [r0, r4]
d9b1e movs r0, #6
d9b20 strb r4, [r0, r4]
d9b22 movs r0, #6
d9b24 str r4, [r0, r0]
d9b26 movs r0, #6
d9b28 str r0, [r1, r0]
d9b2a movs r0, #6
d9b2c str r4, [r1, r0]
d9b2e movs r0, #6
d9b30 str r4, [r2, r0]
d9b32 movs r0, #6
d9b34 ldrh.w r0, [r8, #0x22]
d9b38 str r0, [sp, #4]
d9b3a ldrh.w r0, [r8, #0x24]
d9b3e str r0, [sp]
d9b40 ldrb.w r2, [r8, #0x13]
d9b44 ldrb.w r3, [r8, #0x14]
d9b48 ldrb.w ip, [r8, #0x12]
d9b4c ldrb.w r0, [r8, #0x11]
d9b50 lsls r2, r2, #8
d9b52 ldrb.w r4, [r8, #0x15]
d9b56 orr.w r2, r2, r3, lsl #12
d9b5a ldrb.w r1, [r8, #0x16]
d9b5e orr.w r0, r0, ip, lsl #4
d9b62 str r1, [sp, #0x10]
d9b64 orrs r0, r2
d9b66 ldrb.w r1, [r8, #0x1b]
d9b6a ldrb.w r7, [r8, #0x1a]
d9b6e ldrb.w lr, [r8, #0x1c]
d9b72 ldrb.w r6, [r8, #0x19]
d9b76 lsl.w ip, r1, #2
d9b7a ldrb.w r5, [r8, #0x17]
d9b7e orr.w r6, r6, r7, lsl #1
d9b82 ldrb.w r7, [r8, #0x1d]
d9b86 orr.w r3, ip, lr, lsl #3
d9b8a ldrb.w ip, [r8, #0x1e]
d9b8e orrs r6, r3
d9b90 ldrb.w r1, [r8, #0x18]
d9b94 orr.w r3, r0, r4, lsl #16
d9b98 ldr r0, [sp, #0x10]
d9b9a ldr.w r2, [r8, #0x28]
d9b9e orr.w r4, r6, r7, lsl #4
d9ba2 ldrb.w r7, [r8, #0x1f]
d9ba6 orr.w r0, r3, r0, lsl #20
d9baa ldrb.w r6, [r8, #0x20]
d9bae cmp r2, #0
d9bb0 orr.w r3, r4, ip, lsl #5
d9bb4 orr.w r0, r0, r5, lsl #24
d9bb8 orr.w r3, r3, r7, lsl #6
d9bbc orr.w r2, r0, r1, lsl #28
d9bc0 orr.w r1, r3, r6, lsl #7
d9bc4 beq #0x100d9bca
d9bc6 mov.w sl, #1
d9bca ldr r0, [sp, #0x18]
d9bcc cbz r0, #0x100d9c0e
d9bce ldr r3, [pc, #0x290] ; 0x20065504
d9bd0 ldr r6, [pc, #0x28c] ; 0x20065504
d9bd2 adds r6, #0x24
d9bd4 adds r4, r6, #4
d9bd6 str.w fp, [r3]
d9bda ldr r0, [sp, #0xc]
d9bdc adds r5, r4, #4
d9bde adds r3, r5, #4
d9be0 str r0, [r6]
d9be2 ldr r0, [sp, #8]
d9be4 adds r6, r3, #4
d9be6 adds r7, r6, #4
d9be8 str r0, [r4]
d9bea ldr.w ip, [pc, #0x274] ; 0x20065504
d9bee adds r4, r7, #4
d9bf0 str.w sb, [r5]
d9bf4 add.w ip, ip, #0x4c
d9bf8 str r2, [r3]
d9bfa str r1, [r6]
d9bfc ldr r0, [sp, #4]
d9bfe str r0, [r7]
d9c00 ldr r0, [sp]
d9c02 str r0, [r4]
d9c04 str.w sl, [ip]
d9c08 add sp, #0x20
d9c0a pop.w {r4, r5, r6, r7, r8, sb, sl, fp, pc}
d9c0e ldr r0, [pc, #0x254] ; 0x20065000
d9c10 str.w fp, [r0, #0x104]
d9c14 ldr r3, [sp, #0xc]
d9c16 str.w r3, [r0, #0x128]
d9c1a ldr r3, [sp, #8]
d9c1c str.w r3, [r0, #0x12c]
d9c20 str.w sb, [r0, #0x130]
d9c24 str.w r2, [r0, #0x134]
d9c28 str.w r1, [r0, #0x138]
d9c2c ldr r1, [sp, #4]
d9c2e str.w r1, [r0, #0x13c]
d9c32 ldr r1, [sp]
d9c34 str.w r1, [r0, #0x140]
d9c38 str.w sl, [r0, #0x150]
d9c3c b #0x100d9c08
d9c3e cbz r1, #0x100d9c5e
d9c40 ldr r1, [pc, #0x21c] ; 0x20065504
d9c42 adds r1, #0x40
d9c44 adds r0, r1, #4
d9c46 ldr r1, [r1]
d9c48 ldr r0, [r0]
d9c4a movs r3, #0
d9c4c ubfx r1, r1, #0, #0xd
d9c50 strh r1, [r2, #2]
d9c52 ubfx r0, r0, #0, #0xd
d9c56 strh r0, [r2, #6]
d9c58 strb r3, [r2]
d9c5a strh r3, [r2, #4]
d9c5c bx lr
d9c5e ldr r0, [pc, #0x204] ; 0x20065000
d9c60 ldr.w r1, [r0, #0x144]
d9c64 ldr.w r0, [r0, #0x148]
d9c68 b #0x100d9c4a
d9c6a mov.w r0, #0
d9c6e cbz r1, #0x100d9c72
d9c70 movs r0, #1
d9c72 ldr r1, [pc, #0x1f4] ; 0x20064000
d9c74 str r0, [r1]
d9c76 bx lr
d9c78 ldr r0, [pc, #0x1ec] ; 0x20064000
d9c7a str r1, [r0, #4]
d9c7c bx lr
d9c7e ldr r0, [pc, #0x1e8] ; 0x20064000
d9c80 ldr r0, [r0, #4]
d9c82 uxtb r0, r0
d9c84 bx lr
d9c86 ldr r0, [pc, #0x1e0] ; 0x20064000
d9c88 cbz r1, #0x100d9c8e
d9c8a movs r1, #1
d9c8c b #0x100d9c90
d9c8e movs r1, #0
d9c90 str r1, [r0, #8]
d9c92 bx lr
d9c94 ldr r0, [pc, #0x1d0] ; 0x20064000
d9c96 str r1, [r0, #0x18]
d9c98 bx lr
d9c9a ldrb r0, [r1]
d9c9c ldrb r2, [r1, #1]
d9c9e ldrb r3, [r1, #2]
d9ca0 ldr r1, [pc, #0x1c4] ; 0x20064000
d9ca2 lsls r0, r0, #8
d9ca4 orr.w r0, r0, r2, lsl #4
d9ca8 orrs r0, r3
d9caa str r0, [r1, #0x1c]
d9cac bx lr
d9cae ldrb r2, [r1]
d9cb0 movw r3, #0x7e0
d9cb4 ldrb r0, [r1, #1]
d9cb6 ldr r1, [pc, #0x1b0] ; 0x20064000
d9cb8 orr.w r2, r3, r2, lsl #14
d9cbc orrs r0, r2
d9cbe str r0, [r1, #0x24]
d9cc0 bx lr
d9cc2 ldr r0, [pc, #0x1a4] ; 0x20064000
d9cc4 push {r4, r5, lr}
d9cc6 ldr r0, [r0, #0x28]
d9cc8 lsrs r2, r0, #0x1f
d9cca strb r2, [r1]
d9ccc lsrs r3, r0, #0x1e
d9cce strb r3, [r1, #1]
d9cd0 lsrs r4, r0, #0x1d
d9cd2 strb r4, [r1, #2]
d9cd4 lsrs r5, r0, #0x1c
d9cd6 strb r5, [r1, #3]
d9cd8 lsrs r0, r0, #0x1b
d9cda strb r0, [r1, #4]
d9cdc pop {r4, r5, pc}
d9cde ldr r0, [pc, #0x188] ; 0x20064000
d9ce0 str r1, [r0, #0x30]
d9ce2 bx lr
d9ce4 ldr r0, [pc, #0x180] ; 0x20064000
d9ce6 str.w r1, [r0, #0x100]
d9cea bx lr
d9cec ldr r0, [pc, #0x178] ; 0x20064000
d9cee ldr.w r0, [r0, #0x100]
d9cf2 uxtb r0, r0
d9cf4 bx lr
d9cf6 ldrb r0, [r1, #1]
d9cf8 ldrb r2, [r1]
d9cfa ldr r1, [pc, #0x16c] ; 0x20064000
d9cfc orr.w r0, r0, r2, lsl #4
d9d00 str.w r0, [r1, #0x104]
d9d04 bx lr
d9d06 ldr r0, [pc, #0x160] ; 0x20064000
d9d08 str.w r1, [r0, #0x110]
d9d0c bx lr
d9d0e ldr r0, [pc, #0x158] ; 0x20064000
d9d10 str.w r1, [r0, #0x114]
d9d14 bx lr
d9d16 ldr r0, [pc, #0x150] ; 0x20064000
d9d18 str.w r1, [r0, #0x118]
d9d1c bx lr
d9d1e ldr r0, [pc, #0x148] ; 0x20064000
d9d20 str.w r1, [r0, #0x11c]
d9d24 bx lr
d9d26 ldr r0, [pc, #0x140] ; 0x20064000
d9d28 str r1, [r0, #0x10]
d9d2a bx lr
d9d2c ldr r0, [pc, #0x134] ; 0x20065000
d9d2e str.w r1, [r0, #0x10c]
d9d32 bx lr
d9d34 ldr r0, [pc, #0x12c] ; 0x20065000
d9d36 ldr r2, [r1]
d9d38 str r2, [r0, #0x28]
d9d3a ldr r2, [r1, #4]
d9d3c str.w r2, [r0, #0x114]
d9d40 ldr r2, [r1, #8]
d9d42 str.w r2, [r0, #0x120]
d9d46 ldr r1, [r1, #0xc]
d9d48 str.w r1, [r0, #0x124]
d9d4c bx lr
d9d4e ldr r0, [pc, #0x110] ; 0x20065504
d9d50 adds r0, #8
d9d52 str r1, [r0]
d9d54 bx lr
d9d56 push {r4, r5, lr}
d9d58 ldr r5, [pc, #0x104] ; 0x20065504
d9d5a ldr r3, [pc, #0x104] ; 0x20065504
d9d5c ldr r2, [pc, #0x100] ; 0x20065504
d9d5e subs r5, #0xdc
d9d60 ldr r4, [r1]
d9d62 adds r3, #0x10
d9d64 adds r2, #0x1c
d9d66 adds r0, r2, #4
d9d68 str r4, [r5]
d9d6a ldr r4, [r1, #4]
d9d6c str r4, [r3]
d9d6e ldr r3, [r1, #8]
d9d70 str r3, [r2]
d9d72 ldr r1, [r1, #0xc]
d9d74 str r1, [r0]
d9d76 pop {r4, r5, pc}
d9d78 ldr r0, [pc, #0xec] ; 0x20064000
d9d7a ldr r0, [r0, #0x14]
d9d7c str r0, [r1]
d9d7e bx lr
d9d80 cbz r1, #0x100d9d8c
d9d82 ldr r0, [pc, #0xdc] ; 0x20065504
d9d84 adds r0, r0, #4
d9d86 ldr r0, [r0]
d9d88 str r0, [r2]
d9d8a bx lr
d9d8c ldr r0, [pc, #0xd4] ; 0x20065000
d9d8e ldr.w r0, [r0, #0x108]
d9d92 b #0x100d9d88
d9d94 cbz r1, #0x100d9da0
d9d96 ldr r0, [pc, #0xc8] ; 0x20065504
d9d98 subs r0, #0xe0
d9d9a ldr r0, [r0]
d9d9c str r0, [r2]
d9d9e bx lr
d9da0 ldr r0, [pc, #0xc0] ; 0x20065000
d9da2 ldr r0, [r0, #0x24]
d9da4 b #0x100d9d9c
d9da6 cbz r1, #0x100d9db2
d9da8 ldr r0, [pc, #0xb4] ; 0x20065504
d9daa adds r0, #0xc
d9dac ldr r0, [r0]
d9dae str r0, [r2]
d9db0 bx lr
d9db2 ldr r0, [pc, #0xb0] ; 0x20065000
d9db4 ldr.w r0, [r0, #0x110]
d9db8 b #0x100d9dae
d9dba cbz r1, #0x100d9dc6
d9dbc ldr r0, [pc, #0xa0] ; 0x20065504
d9dbe adds r0, #0x14
d9dc0 ldr r0, [r0]
d9dc2 str r0, [r2]
d9dc4 bx lr
d9dc6 ldr r0, [pc, #0x9c] ; 0x20065000
d9dc8 ldr.w r0, [r0, #0x118]
d9dcc b #0x100d9dc2
d9dce cbz r1, #0x100d9dda
d9dd0 ldr r0, [pc, #0x8c] ; 0x20065504
d9dd2 adds r0, #0x18
d9dd4 ldr r0, [r0]
d9dd6 str r0, [r2]
d9dd8 bx lr
d9dda ldr r0, [pc, #0x88] ; 0x20065000
d9ddc ldr.w r0, [r0, #0x11c]
d9de0 b #0x100d9dd6
d9de2 ldr r0, [pc, #0x84] ; 0x20064000
d9de4 str r1, [r0, #0x14]
d9de6 bx lr
d9de8 cbz r1, #0x100d9df2
d9dea ldr r0, [pc, #0x74] ; 0x20065504
d9dec adds r0, r0, #4
d9dee str r2, [r0]
d9df0 bx lr
d9df2 ldr r0, [pc, #0x70] ; 0x20065000
d9df4 str.w r2, [r0, #0x108]
d9df8 bx lr
d9dfa cbz r1, #0x100d9e04
d9dfc ldr r0, [pc, #0x60] ; 0x20065504
d9dfe subs r0, #0xe0
d9e00 str r2, [r0]
d9e02 bx lr
d9e04 ldr r0, [pc, #0x5c] ; 0x20065000
d9e06 str r2, [r0, #0x24]
d9e08 bx lr
d9e0a cbz r1, #0x100d9e14
d9e0c ldr r0, [pc, #0x50] ; 0x20065504
d9e0e adds r0, #0xc
d9e10 str r2, [r0]
d9e12 bx lr
d9e14 ldr r0, [pc, #0x4c] ; 0x20065000
d9e16 str.w r2, [r0, #0x110]
d9e1a bx lr
d9e1c cbz r1, #0x100d9e26
d9e1e ldr r0, [pc, #0x40] ; 0x20065504
d9e20 adds r0, #0x14
d9e22 str r2, [r0]
d9e24 bx lr
d9e26 ldr r0, [pc, #0x3c] ; 0x20065000
d9e28 str.w r2, [r0, #0x118]
d9e2c bx lr
d9e2e cbz r1, #0x100d9e38
d9e30 ldr r0, [pc, #0x2c] ; 0x20065504
d9e32 adds r0, #0x18
d9e34 str r2, [r0]
d9e36 bx lr
d9e38 ldr r0, [pc, #0x28] ; 0x20065000
d9e3a str.w r2, [r0, #0x11c]
d9e3e bx lr
d9e40 push {r4, r5, lr}
d9e42 ldrd r5, r4, [sp, #0xc]
d9e46 cbz r1, #0x100d9e4a
d9e48 str r1, [r0, #4]
d9e4a cbz r2, #0x100d9e4e
d9e4c str r2, [r0, #8]
d9e4e cbz r3, #0x100d9e52
d9e50 str r3, [r0, #0xc]
d9e52 cbz r5, #0x100d9e56
d9e54 str r5, [r0, #0x10]
d9e56 cmp r4, #0
d9e58 beq #0x100d9e5c
d9e5a str r4, [r0, #0x14]
d9e5c pop {r4, r5, pc}
d9e5e movs r0, r0
d9e60 strb r4, [r0, r4]
d9e62 movs r0, #6
d9e64 str r0, [r0, r0]
d9e66 movs r0, #6
d9e68 ands r0, r0
d9e6a movs r0, #6
d9e6c ldr r0, [pc, #0x364] ; 0xc1d44094
d9e6e movs r1, #0
d9e70 push {r4, lr}
d9e72 bl #0x10172e9c
d9e76 pop.w {r4, lr}
d9e7a ldr r1, [pc, #0x35c] ; 0xc1806c48
d9e7c movw r0, #0x11b
d9e80 b.w #0x101bbf9e
d9e84 movs r0, #0xe8
d9e86 push {r4, lr}
d9e88 bl #0x101bbfb4
d9e8c ldr r1, [pc, #0x348] ; 0xc1806c48
d9e8e subs r1, r1, #4
d9e90 str r0, [r1]
d9e92 pop {r4, pc}
d9e94 push {r4, r5, r6, lr}
d9e96 ldr r2, [pc, #0x344] ; 0x1062af94
d9e98 movs r3, #1
d9e9a movs r0, #0
d9e9c mov r4, r1
d9e9e add.w r1, r0, r0, lsl #2
d9ea2 ldrh.w r5, [r2, r1, lsl #2]
d9ea6 tst r5, r4
d9ea8 beq #0x100d9eb2
d9eaa add.w r1, r2, r1, lsl #2
d9eae ldr r1, [r1, #0xc]
d9eb0 str r3, [r1]
d9eb2 adds r0, r0, #1
d9eb4 uxtb r0, r0
d9eb6 cmp r0, #0xb
d9eb8 blo #0x100d9e9e
d9eba movw r0, #0x11a
d9ebe bl #0x101bbfb4
d9ec2 mov r1, r4
d9ec4 pop.w {r4, r5, r6, lr}
d9ec8 movs r2, #0
d9eca b.w #0x1011764e
d9ece push {r4, lr}
d9ed0 mov r4, r1
d9ed2 movw r0, #0x11a
d9ed6 bl #0x101bbfb4
d9eda mov r1, r4
d9edc pop.w {r4, lr}
d9ee0 movs r2, #1
d9ee2 b.w #0x1011764e
d9ee6 bx lr
d9ee8 ldr r0, [pc, #0x2f4] ; 0x20063000
d9eea movs r3, #1
d9eec ldr.w r2, [r0, #0x2d0]
d9ef0 orrs r1, r2
d9ef2 str.w r1, [r0, #0x2d0]
d9ef6 str.w r3, [r0, #0x2d4]
d9efa bx lr
d9efc ldr r0, [pc, #0x2e0] ; 0x20063000
d9efe movs r3, #1
d9f00 ldr.w r2, [r0, #0x2e0]
d9f04 orrs r1, r2
d9f06 str.w r1, [r0, #0x2e0]
d9f0a str.w r3, [r0, #0x2e4]
d9f0e bx lr
d9f10 push.w {r4, r5, r6, r7, r8, lr}
d9f14 ldr r6, [pc, #0x2cc] ; 0x30016
d9f16 mov r7, r1
d9f18 mov r4, r0
d9f1a bl #0x10117a14
d9f1e cmp r0, #1
d9f20 bne #0x100d9f24
d9f22 ldr r6, [pc, #0x2c4] ; 0x2000b
d9f24 ldr r0, [pc, #0x2ac] ; 0xc1d44094
d9f26 bl #0x10172f44
d9f2a ldr r5, [pc, #0x2ac] ; 0xc1806c48
d9f2c subs r5, r5, #4
d9f2e ldr r0, [r5]
d9f30 bl #0x101d91d6
d9f34 ldr r0, [r4, #4]
d9f36 cbnz r0, #0x100d9f40
d9f38 ldr r0, [r5]
d9f3a mov r1, r6
d9f3c bl #0x101d9250
d9f40 ldr r0, [r4, #4]
d9f42 orrs r0, r7
d9f44 str r0, [r4, #4]
d9f46 ldr r0, [r5]
d9f48 bl #0x101d91d8
d9f4c pop.w {r4, r5, r6, r7, r8, lr}
d9f50 ldr r0, [pc, #0x280] ; 0xc1d44094
d9f52 b.w #0x10172f3e
d9f56 push.w {r4, r5, r6, r7, r8, lr}
d9f5a ldr r5, [pc, #0x288] ; 0x30016
d9f5c mov r7, r1
d9f5e mov r6, r0
d9f60 bl #0x10117a14
d9f64 cmp r0, #1
d9f66 bne #0x100d9f6a
d9f68 ldr r5, [pc, #0x27c] ; 0x2000b
d9f6a ldr r0, [pc, #0x268] ; 0xc1d44094
d9f6c bl #0x10172f44
d9f70 ldr r4, [pc, #0x264] ; 0xc1806c48
d9f72 subs r4, r4, #4
d9f74 ldr r0, [r4]
d9f76 bl #0x101d91d6
d9f7a ldr r0, [r6, #4]
d9f7c bics r0, r7
d9f7e str r0, [r6, #4]
d9f80 bne #0x100d9f8a
d9f82 ldr r0, [r4]
d9f84 mov r1, r5
d9f86 bl #0x101d9288
d9f8a ldr r0, [r4]
d9f8c bl #0x101d91d8
d9f90 pop.w {r4, r5, r6, r7, r8, lr}
d9f94 ldr r0, [pc, #0x23c] ; 0xc1d44094
d9f96 b.w #0x10172f3e
d9f9a push {r4, r5, lr}
d9f9c ldr r2, [pc, #0x23c] ; 0x1062af94
d9f9e movs r3, #0
d9fa0 mov r4, r0
d9fa2 mov r0, r3
d9fa4 ldrh r5, [r2]
d9fa6 cmp r5, r4
d9fa8 bne #0x100d9fc8
d9faa cbz r1, #0x100d9fbc
d9fac cmp r1, #1
d9fae beq #0x100d9fc0
d9fb0 cmp r1, #2
d9fb2 beq #0x100d9fc4
d9fb4 cmp r1, #3
d9fb6 bne #0x100d9fba
d9fb8 ldr r0, [r2, #0x10]
d9fba pop {r4, r5, pc}
d9fbc ldr r0, [r2, #4]
d9fbe pop {r4, r5, pc}
d9fc0 ldr r0, [r2, #8]
d9fc2 pop {r4, r5, pc}
d9fc4 ldr r0, [r2, #0xc]
d9fc6 pop {r4, r5, pc}
d9fc8 adds r3, r3, #1
d9fca adds r2, #0x14
d9fcc uxtb r3, r3
d9fce cmp r3, #0xb
d9fd0 blo #0x100d9fa4
d9fd2 pop {r4, r5, pc}
d9fd4 push {r4, r5, r6, lr}
d9fd6 mov r6, r1
d9fd8 mov r4, r2
d9fda movs r1, #0
d9fdc mov r0, r6
d9fde bl #0x100d9f9a
d9fe2 ldrh r1, [r4]
d9fe4 mov r5, r0
d9fe6 ldrh r0, [r4, #0xa]
d9fe8 cmp r6, #4
d9fea mov.w r6, #4
d9fee orr.w r1, r0, r1, lsl #16
d9ff2 str r1, [r5]
d9ff4 bne #0x100da020
d9ff6 ldrh r1, [r4, #2]
d9ff8 movs r6, #0x14
d9ffa ldrh r0, [r4, #0xc]
d9ffc orr.w r0, r0, r1, lsl #16
da000 str r0, [r5, #4]
da002 ldrh r1, [r4, #4]
da004 ldrh r0, [r4, #0xe]
da006 orr.w r0, r0, r1, lsl #16
da00a str r0, [r5, #8]
da00c ldrh r1, [r4, #6]
da00e ldrh r0, [r4, #0x10]
da010 orr.w r0, r0, r1, lsl #16
da014 str r0, [r5, #0xc]
da016 ldrh r1, [r4, #8]
da018 ldrh r0, [r4, #0x12]
da01a orr.w r0, r0, r1, lsl #16
da01e str r0, [r5, #0x10]
da020 ldr r0, [r4, #0x14]
da022 str r0, [r5, r6]
da024 adds r6, r6, #4
da026 ldrh r0, [r4, #0x18]
da028 str r0, [r5, r6]
da02a adds r6, r6, #4
da02c add.w r0, r4, #0x1a
da030 bl #0x1020673c
da034 str r0, [r5, r6]
da036 adds r6, r6, #4
da038 ldr r0, [r4, #0x20]
da03a str r0, [r5, r6]
da03c adds r6, r6, #4
da03e ldr r0, [r4, #0x24]
da040 str r0, [r5, r6]
da042 adds r6, r6, #4
da044 ldr r0, [r4, #0x28]
da046 str r0, [r5, r6]
da048 pop {r4, r5, r6, pc}
da04a push.w {r4, r5, r6, r7, r8, sb, sl, lr}
da04e mov sl, r1
da050 mov r5, r3
da052 movs r1, #1
da054 mov r4, r2
da056 mov r0, sl
da058 bl #0x100d9f9a
da05c cmp.w sl, #4
da060 mov r8, r0
da062 mov.w sb, #0
da066 bne #0x100da072
da068 ldrb r1, [r4]
da06a mov.w sb, #4
da06e str.w r1, [r8]
da072 ldrb r1, [r4, #1]
da074 ldrb r0, [r4, #2]
da076 ldrb r7, [r4, #4]
da078 lsls r3, r1, #0x1b
da07a ldrb.w lr, [r4, #8]
da07e ldrh r1, [r4, #0xc]
da080 orr.w r0, r3, r0, lsl #26
da084 ldrb r2, [r4, #0x10]
da086 orr.w r0, r0, r7, lsl #25
da08a orr.w r0, r0, lr, lsl #23
da08e ldrb r3, [r4, #0x11]
da090 orr.w r0, r0, r1, lsl #21
da094 ldrb r6, [r4, #0x12]
da096 orr.w r0, r0, r2, lsl #19
da09a ldr r7, [r4, #0x14]
da09c ldrb.w ip, [r4, #0x18]
da0a0 orr.w r0, r0, r3, lsl #16
da0a4 ldr.w lr, [r4, #0x1c]
da0a8 orr.w r0, r0, r6, lsl #13
da0ac ldrb.w r1, [r4, #0x20]
da0b0 cmp r5, #0
da0b2 orr.w r0, r0, r7, lsl #12
da0b6 ldrb.w r3, [r4, #0x2c]
da0ba ldrd r5, r2, [r4, #0x24]
da0be orr.w r0, r0, ip, lsl #9
da0c2 orr.w r0, r0, lr, lsl #8
da0c6 orr.w r0, r0, r1, lsl #4
da0ca orr.w r0, r0, r5, lsl #2
da0ce orr.w r0, r0, r2, lsl #1
da0d2 orr.w r0, r0, r3
da0d6 str.w r0, [r8, sb]
da0da beq #0x100da0e8
da0dc movs r1, #2
da0de mov r0, sl
da0e0 bl #0x100d9f9a
da0e4 movs r1, #1
da0e6 str r1, [r0]
da0e8 pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
da0ec push {r4, lr}
da0ee mov r4, r2
da0f0 mov r0, r1
da0f2 movs r1, #3
da0f4 bl #0x100d9f9a
da0f8 str r4, [r0]
da0fa pop {r4, pc}
da0fc cbnz r2, #0x100da100
da0fe lsls r1, r1, #0xc
da100 ldr r0, [pc, #0xdc] ; 0x20063000
da102 movs r2, #1
da104 str.w r1, [r0, #0x2d8]
da108 str.w r2, [r0, #0x2dc]
da10c bx lr
da10e ldr r0, [pc, #0xd0] ; 0x20063000
da110 str.w r1, [r0, #0x2e8]
da114 bx lr
da116 ldrb r0, [r1, #1]
da118 ldrb r2, [r1]
da11a ldr r1, [pc, #0xc4] ; 0x20063000
da11c orr.w r0, r0, r2, lsl #4
da120 str.w r0, [r1, #0x2ec]
da124 bx lr
da126 ldrb r0, [r1, #1]
da128 ldrb r2, [r1]
da12a ldr r1, [pc, #0xb4] ; 0x20063000
da12c orr.w r0, r0, r2, lsl #4
da130 str.w r0, [r1, #0x2f0]
da134 bx lr
da136 ldr r0, [pc, #0xa8] ; 0x20063000
da138 str.w r1, [r0, #0x2f4]
da13c bx lr
da13e ldr r0, [pc, #0xa0] ; 0x20063000
da140 str.w r1, [r0, #0x2f8]
da144 bx lr
da146 ldr r0, [pc, #0x98] ; 0x20063000
da148 cbz r1, #0x100da14e
da14a movs r1, #1
da14c b #0x100da150
da14e movs r1, #0
da150 str.w r1, [r0, #0x2fc]
da154 bx lr
da156 ldr r0, [pc, #0x88] ; 0x20063000
da158 cbz r1, #0x100da15e
da15a movs r1, #1
da15c b #0x100da160
da15e movs r1, #0
da160 str.w r1, [r0, #0x300]
da164 bx lr
da166 push {r4, r5, r6, lr}
da168 ldr r5, [pc, #0x6c] ; 0xc1806c48
da16a movs r4, #1
da16c ldr r3, [pc, #0x70] ; 0x20063000
da16e adds r5, #8
da170 movs r0, #0
da172 ldrh.w r6, [r5, r0, lsl #1]
da176 cmp r6, r1
da178 bne #0x100da184
da17a str.w r0, [r3, #0x304]
da17e str.w r4, [r3, #0x308]
da182 b #0x100da18c
da184 adds r0, r0, #1
da186 uxtb r0, r0
da188 cmp r0, #0xa
da18a blo #0x100da172
da18c cmp r2, #0
da18e beq #0x100da194
da190 str.w r4, [r3, #0x318]
da194 pop {r4, r5, r6, pc}
da196 ldr r0, [pc, #0x48] ; 0x20063000
da198 ldr.w r3, [r0, #0x30c]
da19c strh r3, [r1]
da19e ldr.w r3, [r0, #0x310]
da1a2 str r3, [r1, #4]
da1a4 ldr.w r3, [r0, #0x314]
da1a8 strh r3, [r1, #8]
da1aa ldr.w r1, [r0, #0x31c]
da1ae strh r1, [r2]
da1b0 ldr.w r1, [r0, #0x320]
da1b4 str r1, [r2, #4]
da1b6 ldr.w r0, [r0, #0x324]
da1ba strh r0, [r2, #8]
da1bc bx lr
da1be ldr r0, [pc, #0x20] ; 0x20063000
da1c0 ldrh r1, [r2]
da1c2 str.w r1, [r0, #0x328]
da1c6 ldr r1, [r2, #4]
da1c8 str.w r1, [r0, #0x32c]
da1cc ldrh r1, [r2, #8]
da1ce str.w r1, [r0, #0x330]
da1d2 bx lr
da1d4 lsls r4, r2
da1d6 stm r1!, {r2, r4, r6, r7}
da1d8 ldr r0, [r1, #0x44]
da1da stm r1!, {r7}
da1dc add r7, sp, #0x250
da1de asrs r2, r4, #1
da1e0 adds r0, #0
da1e2 movs r0, #6
da1e4 movs r6, r2
da1e6 movs r3, r0
da1e8 movs r3, r1
da1ea movs r2, r0
da1ec ldr r0, [pc, #0x30c] ; 0xc1806d44
da1ee ldr r2, [r0, #0x10]
da1f0 cmp r2, #0
da1f2 beq #0x100da1fa
da1f4 movs r1, #0
da1f6 movs r0, #0xe5
da1f8 bx r2
da1fa bx lr
da1fc ldr r1, [pc, #0x2fc] ; 0xc1806d44
da1fe movw r0, #0x14b
da202 push {r4, lr}
da204 bl #0x101bbf9e
da208 ldr r1, [pc, #0x2f4] ; 0x100da1ed
da20a movs r0, #0xe5
da20c bl #0x101aeea6
da210 pop.w {r4, lr}
da214 ldr r0, [pc, #0x2ec] ; 0xc1d440fc
da216 movs r1, #0
da218 b.w #0x101730f4
da21c push {r4, r5, r6, lr}
da21e sub sp, #0x28
da220 ldr r4, [pc, #0x2d8] ; 0xc1806d44
da222 sxtb r5, r0
da224 mov r6, r1
da226 movs r0, #0
da228 str r0, [sp, #0x24]
da22a cbz r5, #0x100da27e
da22c cmp r5, #1
da22e bne #0x100da27a
da230 movs r1, #0x24
da232 mov r0, sp
da234 bl #0x10173018
da238 ldr r0, [pc, #0x2c8] ; 0xc1d440fc
da23a movs r2, #9
da23c mov r1, sp
da23e subs r0, #0x14
da240 strb r6, [r0, #5]
da242 bl #0x101bc2f4
da246 ldr r0, [pc, #0x2bc] ; 0xc1d440fc
da248 mov r1, r5
da24a subs r0, #0x14
da24c bl #0x101bc360
da250 ldr r1, [r4, #0x14]
da252 cmp r1, #0
da254 beq #0x100da27a
da256 ldr r2, [pc, #0x2ac] ; 0xc1d440fc
da258 movs r0, #9
da25a mov r3, sp
da25c adds r2, #0xc
da25e strb r0, [r2]
da260 movs r0, #0
da262 adds r4, r0, #1
da264 add.w r6, r2, r0, lsl #2
da268 ldr.w r5, [r3, r0, lsl #2]
da26c uxtb r0, r4
da26e cmp r0, #9
da270 str r5, [r6, #4]
da272 blo #0x100da262
da274 ldr r0, [pc, #0x28c] ; 0xc1d440fc
da276 adds r0, #0xc
da278 blx r1
da27a add sp, #0x28
da27c pop {r4, r5, r6, pc}
da27e ldr r0, [r4, #8]
da280 add r1, sp, #0x24
da282 bl #0x101bc410
da286 ldr r1, [sp, #0x24]
da288 ldr r0, [r4, #8]
da28a bl #0x101bc420
da28e ldr r0, [pc, #0x274] ; 0xc1d440fc
da290 movs r1, #1
da292 bl #0x10173180
da296 b #0x100da27a
da298 movs r0, #0xe5
da29a mov.w r1, #-1
da29e push {r4, lr}
da2a0 bl #0x101ab994
da2a4 movs r0, #0xe8
da2a6 bl #0x101bbfb4
da2aa ldr r4, [pc, #0x250] ; 0xc1806d44
da2ac str r0, [r4, #4]
da2ae movw r0, #0x154
da2b2 bl #0x101bbfb4
da2b6 str r0, [r4, #8]
da2b8 movw r0, #0x152
da2bc bl #0x101bbfb4
da2c0 str r0, [r4, #0xc]
da2c2 ldr r0, [r4, #8]
da2c4 ldr r1, [pc, #0x240] ; 0x100da21d
da2c6 str r1, [r0, #0xc]
da2c8 bl #0x101bc434
da2cc ldr r0, [pc, #0x234] ; 0xc1d440fc
da2ce movs r2, #0x14
da2d0 ldr r1, [r4, #8]
da2d2 pop.w {r4, lr}
da2d6 subs r0, #0x14
da2d8 b.w #0x10172fb0
da2dc bx lr
da2de push {r4, lr}
da2e0 ldr r4, [pc, #0x218] ; 0xc1806d44
da2e2 ldr r0, [r4, #4]
da2e4 bl #0x101d91d6
da2e8 ldr r0, [r4, #0xc]
da2ea bl #0x10206780
da2ee ldr r0, [r4, #4]
da2f0 movs r1, #5
da2f2 bl #0x101d9250
da2f6 ldr r0, [r4, #4]
da2f8 movs r1, #6
da2fa bl #0x101d9250
da2fe ldr r1, [pc, #0x20c] ; 0x4001c
da300 ldr r0, [r4, #4]
da302 bl #0x101d9250
da306 ldr r0, [r4, #4]
da308 movs r1, #0x1a
da30a bl #0x101d961c
da30e ldr r0, [r4, #4]
da310 bl #0x101d91d8
da314 ldr r0, [r4, #0xc]
da316 pop.w {r4, lr}
da31a b.w #0x10206782
da31e push {r4, lr}
da320 ldr r4, [pc, #0x1d8] ; 0xc1806d44
da322 ldr r0, [r4, #4]
da324 bl #0x101d91d6
da328 ldr r0, [r4, #0xc]
da32a bl #0x10206780
da32e ldr r1, [pc, #0x1dc] ; 0x4001c
da330 ldr r0, [r4, #4]
da332 bl #0x101d9288
da336 ldr r0, [r4, #4]
da338 movs r1, #6
da33a bl #0x101d9288
da33e ldr r0, [r4, #4]
da340 movs r1, #5
da342 bl #0x101d9288
da346 ldr r0, [r4, #4]
da348 movs r1, #0x1a
da34a bl #0x101d9616
da34e ldr r0, [r4, #4]
da350 bl #0x101d91d8
da354 ldr r0, [r4, #0xc]
da356 pop.w {r4, lr}
da35a b.w #0x10206782
da35e push {r4, r5, r6, lr}
da360 ldr r4, [pc, #0x198] ; 0xc1806d44
da362 mov r5, r1
da364 ldr r0, [r4, #4]
da366 bl #0x101d91d6
da36a ldr r0, [r4, #0xc]
da36c bl #0x10206780
da370 ldr r0, [r4, #4]
da372 movs r1, #4
da374 bl #0x101d9250
da378 ldr r0, [r4, #0xc]
da37a movs r2, #0
da37c movs r1, #0x7d
da37e bl #0x1020681a
da382 ldr r0, [pc, #0x18c] ; 0x24060000
da384 movs r1, #0
da386 str r1, [r0]
da388 str r5, [r0, #0x14]
da38a movs r1, #4
da38c ldr r0, [r4, #4]
da38e bl #0x101d9288
da392 ldr r0, [r4, #4]
da394 movs r1, #0x18
da396 bl #0x101d961c
da39a ldr r0, [r4, #4]
da39c movs r1, #4
da39e bl #0x101d9250
da3a2 ldr r0, [r4, #4]
da3a4 bl #0x101d91d8
da3a8 ldr r0, [r4, #0xc]
da3aa pop.w {r4, r5, r6, lr}
da3ae b.w #0x10206782
da3b2 push {r4, lr}
da3b4 ldr r4, [pc, #0x144] ; 0xc1806d44
da3b6 ldr r0, [r4, #4]
da3b8 bl #0x101d91d6
da3bc ldr r0, [r4, #0xc]
da3be bl #0x10206780
da3c2 ldr r0, [r4, #4]
da3c4 movs r1, #0x18
da3c6 bl #0x101d9616
da3ca ldr r0, [r4, #0xc]
da3cc movs r2, #1
da3ce movs r1, #0x7d
da3d0 bl #0x1020681a
da3d4 ldr r1, [pc, #0x138] ; 0x24060000
da3d6 movs r0, #1
da3d8 str r0, [r1]
da3da movs r1, #4
da3dc ldr r0, [r4, #4]
da3de bl #0x101d9288
da3e2 ldr r0, [r4, #4]
da3e4 bl #0x101d91d8
da3e8 ldr r0, [r4, #0xc]
da3ea pop.w {r4, lr}
da3ee b.w #0x10206782
da3f2 ldr r0, [pc, #0x11c] ; 0x24060000
da3f4 push {r4, lr}
da3f6 ldr r1, [r0, #0x24]
da3f8 movs r0, #0
da3fa tst.w r1, #0x3fc
da3fe beq #0x100da406
da400 bl #0x100da3b2
da404 movs r0, #1
da406 pop {r4, pc}
da408 b #0x100da3b2
da40a ldr r2, [pc, #0x104] ; 0x24060000
da40c movs r0, #0
da40e ldr r3, [r2, #0x24]
da410 ubfx r3, r3, #2, #8
da414 cmp r3, #0
da416 beq #0x100da432
da418 cmp r3, r1
da41a beq #0x100da432
da41c ldr r0, [r2, #0x20]
da41e cmp r1, #3
da420 beq #0x100da434
da422 bic r0, r0, #1
da426 str r0, [r2, #0x20]
da428 ldr r0, [r2, #0x24]
da42a tst.w r0, #1
da42e beq #0x100da428
da430 movs r0, #1
da432 bx lr
da434 orr r0, r0, #1
da438 b #0x100da426
da43a ldr r0, [pc, #0xd4] ; 0x24060000
da43c ldr r1, [r0, #0x24]
da43e tst.w r1, #0x3fc
da442 beq #0x100da45c
da444 ldr r1, [r0, #0x20]
da446 orr r1, r1, #0x10000
da44a str r1, [r0, #0x20]
da44c ldr r1, [r0, #0x24]
da44e tst.w r1, #0x3fc
da452 bne #0x100da44c
da454 ldr r1, [r0, #0x20]
da456 bic r1, r1, #0x10000
da45a str r1, [r0, #0x20]
da45c bx lr
da45e ldr r0, [pc, #0xb0] ; 0x24060000
da460 ldr r2, [r1]
da462 str r2, [r0, #8]
da464 ldrb r1, [r1, #4]
da466 str r1, [r0, #0xc]
da468 bx lr
da46a ldr r0, [pc, #0xa4] ; 0x24060000
da46c str r1, [r0, #0x10]
da46e bx lr
da470 push {r3, r4, r5, r6, r7, lr}
da472 ldr r4, [pc, #0x88] ; 0xc1806d44
da474 movs r6, #0
da476 mov r5, r1
da478 mov r1, r6
da47a str r6, [sp]
da47c ldr r0, [r4, #8]
da47e bl #0x101bc19e
da482 cbnz r0, #0x100da4be
da484 ldr r0, [r4, #8]
da486 movs r1, #3
da488 bl #0x101bc266
da48c ldr r0, [r4, #8]
da48e movs r1, #4
da490 bl #0x101bc27a
da494 ldrb r2, [r5]
da496 adds r1, r5, #4
da498 ldr r0, [r4, #8]
da49a bl #0x101bc2c8
da49e ldr r0, [pc, #0x64] ; 0xc1d440fc
da4a0 movs r1, #1
da4a2 bl #0x10173186
da4a6 ldr r0, [r4, #8]
da4a8 bl #0x101bc320
da4ac ldr r0, [pc, #0x54] ; 0xc1d440fc
da4ae movs r1, #1
da4b0 mov r2, sp
da4b2 bl #0x1017318e
da4b6 ldr r0, [r4, #8]
da4b8 bl #0x101bc236
da4bc movs r6, #1
da4be mov r0, r6
da4c0 pop {r3, r4, r5, r6, r7, pc}
da4c2 ldr r0, [pc, #0x38] ; 0xc1806d44
da4c4 str r1, [r0, #0x14]
da4c6 bx lr
da4c8 ldr r0, [pc, #0x30] ; 0xc1806d44
da4ca str r1, [r0, #0x10]
da4cc bx lr
da4ce ldr r2, [pc, #0x40] ; 0x24060000
da4d0 push {r4, lr}
da4d2 ldr r0, [r2, #0x24]
da4d4 and r3, r0, #1
da4d8 ubfx r4, r0, #1, #1
da4dc ubfx r0, r0, #2, #2
da4e0 strd r3, r4, [r1]
da4e4 strb r0, [r1, #8]
da4e6 ldr r0, [r2, #0x30]
da4e8 and r2, r0, #1
da4ec str r2, [r1, #0xc]
da4ee ubfx r3, r0, #4, #1
da4f2 ubfx r0, r0, #8, #1
da4f6 strd r3, r0, [r1, #0x10]
da4fa pop {r4, pc}
da4fc ldr r4, [r0, #0x54]
da4fe stm r1!, {r7}
da500 adr r1, #0x3b4
da502 asrs r5, r1, #0x20
da504 lsrs r4, r7
da506 stm r1!, {r2, r4, r6, r7}
da508 adr r2, #0x74
da50a asrs r5, r1, #0x20
da50c movs r4, r3
da50e movs r4, r0
da510 movs r0, r0
da512 movs r4, #6
da514 ldr r1, [pc, #0x380] ; 0xc1806d5c
da516 movw r0, #0x14c
da51a push {r4, lr}
da51c bl #0x101bbf9e
da520 pop.w {r4, lr}
da524 ldr r0, [pc, #0x374] ; 0xc1d44144
da526 movs r1, #0
da528 b.w #0x101730f4
da52c push {r4, r5, r6, lr}
da52e sub sp, #0x28
da530 ldr r4, [pc, #0x364] ; 0xc1806d5c
da532 sxtb r5, r0
da534 mov r6, r1
da536 movs r0, #0
da538 str r0, [sp, #0x24]
da53a cbz r5, #0x100da58e
da53c cmp r5, #1
da53e bne #0x100da58a
da540 movs r1, #0x24
da542 mov r0, sp
da544 bl #0x10173018
da548 ldr r0, [pc, #0x350] ; 0xc1d44144
da54a movs r2, #9
da54c mov r1, sp
da54e subs r0, #0x14
da550 strb r6, [r0, #5]
da552 bl #0x101bc2f4
da556 ldr r0, [pc, #0x344] ; 0xc1d44144
da558 mov r1, r5
da55a subs r0, #0x14
da55c bl #0x101bc360
da560 ldr r1, [r4, #0x10]
da562 cmp r1, #0
da564 beq #0x100da58a
da566 ldr r2, [pc, #0x334] ; 0xc1d44144
da568 movs r0, #9
da56a mov r3, sp
da56c adds r2, #0xc
da56e strb r0, [r2]
da570 movs r0, #0
da572 adds r4, r0, #1
da574 add.w r6, r2, r0, lsl #2
da578 ldr.w r5, [r3, r0, lsl #2]
da57c uxtb r0, r4
da57e cmp r0, #9
da580 str r5, [r6, #4]
da582 blo #0x100da572
da584 ldr r0, [pc, #0x314] ; 0xc1d44144
da586 adds r0, #0xc
da588 blx r1
da58a add sp, #0x28
da58c pop {r4, r5, r6, pc}
da58e ldr r0, [r4, #8]
da590 add r1, sp, #0x24
da592 bl #0x101bc410
da596 ldr r1, [sp, #0x24]
da598 ldr r0, [r4, #8]
da59a bl #0x101bc420
da59e ldr r0, [pc, #0x2fc] ; 0xc1d44144
da5a0 movs r1, #1
da5a2 bl #0x10173180
da5a6 b #0x100da58a
da5a8 movs r0, #0xe8
da5aa push {r4, lr}
da5ac bl #0x101bbfb4
da5b0 ldr r4, [pc, #0x2e4] ; 0xc1806d5c
da5b2 str r0, [r4, #4]
da5b4 movw r0, #0x155
da5b8 bl #0x101bbfb4
da5bc str r0, [r4, #8]
da5be movw r0, #0x152
da5c2 bl #0x101bbfb4
da5c6 str r0, [r4, #0xc]
da5c8 ldr r0, [r4, #8]
da5ca ldr r1, [pc, #0x2d4] ; 0x100da52d
da5cc str r1, [r0, #0xc]
da5ce bl #0x101bc434
da5d2 ldr r0, [pc, #0x2c8] ; 0xc1d44144
da5d4 movs r2, #0x14
da5d6 ldr r1, [r4, #8]
da5d8 pop.w {r4, lr}
da5dc subs r0, #0x14
da5de b.w #0x10172fb0
da5e2 bx lr
da5e4 push {r4, lr}
da5e6 ldr r4, [pc, #0x2b0] ; 0xc1806d5c
da5e8 ldr r0, [r4, #4]
da5ea bl #0x101d91d6
da5ee ldr r0, [r4, #0xc]
da5f0 bl #0x10206780
da5f4 ldr r1, [pc, #0x2ac] ; 0x20005
da5f6 ldr r0, [r4, #4]
da5f8 bl #0x101d9250
da5fc ldr r1, [pc, #0x2a4] ; 0x20005
da5fe ldr r0, [r4, #4]
da600 adds r1, r1, #1
da602 bl #0x101d9250
da606 ldr r0, [r4, #4]
da608 movs r1, #0x1c
da60a bl #0x101d961c
da60e ldr r0, [r4, #4]
da610 bl #0x101d91d8
da614 ldr r0, [r4, #0xc]
da616 pop.w {r4, lr}
da61a b.w #0x10206782
da61e push {r4, lr}
da620 ldr r4, [pc, #0x274] ; 0xc1806d5c
da622 ldr r0, [r4, #4]
da624 bl #0x101d91d6
da628 ldr r0, [r4, #0xc]
da62a bl #0x10206780
da62e ldr r1, [pc, #0x274] ; 0x20005
da630 ldr r0, [r4, #4]
da632 adds r1, r1, #1
da634 bl #0x101d9288
da638 ldr r1, [pc, #0x268] ; 0x20005
da63a ldr r0, [r4, #4]
da63c bl #0x101d9288
da640 ldr r0, [r4, #4]
da642 movs r1, #0x1c
da644 bl #0x101d9616
da648 ldr r0, [r4, #4]
da64a bl #0x101d91d8
da64e ldr r0, [r4, #0xc]
da650 pop.w {r4, lr}
da654 b.w #0x10206782
da658 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
da65c ldr r4, [pc, #0x238] ; 0xc1806d5c
da65e mov r7, r2
da660 mov sb, r1
da662 ldr r0, [r4, #4]
da664 bl #0x101d91d6
da668 ldr r0, [r4, #0xc]
da66a bl #0x10206780
da66e ldr.w r8, [pc, #0x234] ; 0x20005
da672 ldr r0, [r4, #4]
da674 sub.w r8, r8, #1
da678 mov r1, r8
da67a bl #0x101d9250
da67e ldr r1, [pc, #0x228] ; 0x4001d
da680 ldr r0, [r4, #4]
da682 bl #0x101d9250
da686 ldr r0, [r4, #0xc]
da688 movs r2, #0
da68a movs r1, #0x8a
da68c bl #0x1020681a
da690 ldr r5, [pc, #0x218] ; 0x2c040000
da692 movs r6, #0
da694 movs r0, #1
da696 str r6, [r5]
da698 str r0, [r5, #4]
da69a str r0, [r5, #8]
da69c cbnz r7, #0x100da6a2
da69e str.w sb, [r5, #0x14]
da6a2 mov r1, r8
da6a4 ldr r0, [r4, #4]
da6a6 bl #0x101d9288
da6aa ldr r0, [r4, #4]
da6ac movs r1, #0x1e
da6ae bl #0x101d961c
da6b2 movs r0, #1
da6b4 bl #0x10172d3e
da6b8 ldr r0, [r4, #4]
da6ba mov r1, r8
da6bc bl #0x101d9250
da6c0 cbz r7, #0x100da6d0
da6c2 ldr r0, [pc, #0x1ec] ; 0x4294000
da6c4 movw r2, #0x4000
da6c8 mov r1, sb
da6ca blx #0x1017306c
da6ce str r6, [r5, #0x14]
da6d0 movs r0, #1
da6d2 bl #0x10172d3e
da6d6 str r6, [r5, #8]
da6d8 ldr r0, [r4, #4]
da6da bl #0x101d91d8
da6de ldr r0, [r4, #0xc]
da6e0 pop.w {r4, r5, r6, r7, r8, sb, sl, lr}
da6e4 b.w #0x10206782
da6e8 push {r4, lr}
da6ea ldr r4, [pc, #0x1ac] ; 0xc1806d5c
da6ec ldr r0, [r4, #4]
da6ee bl #0x101d91d6
da6f2 ldr r0, [r4, #0xc]
da6f4 bl #0x10206780
da6f8 ldr r0, [r4, #4]
da6fa movs r1, #0x1e
da6fc bl #0x101d9616
da700 ldr r0, [r4, #0xc]
da702 movs r2, #1
da704 movs r1, #0x8a
da706 bl #0x1020681a
da70a ldr r1, [pc, #0x1a0] ; 0x2c040000
da70c movs r0, #1
da70e str r0, [r1]
da710 ldr r1, [pc, #0x194] ; 0x4001d
da712 ldr r0, [r4, #4]
da714 bl #0x101d9288
da718 ldr r1, [pc, #0x188] ; 0x20005
da71a ldr r0, [r4, #4]
da71c subs r1, r1, #1
da71e bl #0x101d9288
da722 ldr r0, [r4, #4]
da724 bl #0x101d91d8
da728 ldr r0, [r4, #0xc]
da72a pop.w {r4, lr}
da72e b.w #0x10206782
da732 ldr r0, [pc, #0x178] ; 0x2c040000
da734 push {r4, lr}
da736 ldr r1, [r0, #0x24]
da738 movs r0, #0
da73a ubfx r1, r1, #0x10, #8
da73e cmp r1, #4
da740 beq #0x100da748
da742 bl #0x100da6e8
da746 movs r0, #1
da748 pop {r4, pc}
da74a b #0x100da6e8
da74c ldr r2, [pc, #0x15c] ; 0x2c040000
da74e movs r0, #0
da750 ldr r3, [r2, #0x24]
da752 ubfx r3, r3, #0x10, #8
da756 cmp r3, #4
da758 beq #0x100da774
da75a cmp r3, r1
da75c beq #0x100da774
da75e ldr r0, [r2, #0x20]
da760 cmp r1, #2
da762 beq #0x100da776
da764 bic r0, r0, #1
da768 str r0, [r2, #0x20]
da76a ldr r0, [r2, #0x24]
da76c tst.w r0, #1
da770 beq #0x100da76a
da772 movs r0, #1
da774 bx lr
da776 orr r0, r0, #1
da77a b #0x100da768
da77c ldr r0, [pc, #0x12c] ; 0x2c040000
da77e ldr r1, [r0, #0x24]
da780 ubfx r1, r1, #0x10, #8
da784 cmp r1, #4
da786 beq #0x100da7a2
da788 ldr r1, [r0, #0x20]
da78a orr r1, r1, #0x10000
da78e str r1, [r0, #0x20]
da790 ldr r1, [r0, #0x24]
da792 ubfx r1, r1, #0x10, #8
da796 cmp r1, #4
da798 bne #0x100da790
da79a ldr r1, [r0, #0x20]
da79c bic r1, r1, #0x10000
da7a0 str r1, [r0, #0x20]
da7a2 bx lr
da7a4 ldrb r0, [r1, #4]
da7a6 ldr r1, [pc, #0x104] ; 0x2c040000
da7a8 str r0, [r1, #0xc]
da7aa bx lr
da7ac ldr r0, [pc, #0xfc] ; 0x2c040000
da7ae mov.w r3, #0x10000
da7b2 cmp r1, r3
da7b4 push {r4, lr}
da7b6 bne #0x100da7c2
da7b8 cbz r2, #0x100da7c2
da7ba ldr r4, [r0, #0x10]
da7bc orr r4, r4, #0x20000
da7c0 str r4, [r0, #0x10]
da7c2 ldr r4, [pc, #0xf0] ; 0xfefefffe
da7c4 cmp r1, r3
da7c6 ldr r3, [r0, #0x10]
da7c8 and.w r3, r3, r4
da7cc str r3, [r0, #0x10]
da7ce ldr r3, [r0, #0x10]
da7d0 orr.w r3, r3, r1
da7d4 str r3, [r0, #0x10]
da7d6 bne #0x100da7ea
da7d8 cmp r2, #0
da7da beq #0x100da7ea
da7dc ldr r1, [r0, #0x10]
da7de lsls r1, r1, #0xf
da7e0 bmi #0x100da7dc
da7e2 ldr r1, [r0, #0x10]
da7e4 bic r1, r1, #0x20000
da7e8 str r1, [r0, #0x10]
da7ea pop {r4, pc}
da7ec push {r3, r4, r5, r6, r7, lr}
da7ee ldr r4, [pc, #0xa8] ; 0xc1806d5c
da7f0 movs r6, #0
da7f2 mov r5, r1
da7f4 mov r1, r6
da7f6 str r6, [sp]
da7f8 ldr r0, [r4, #8]
da7fa bl #0x101bc19e
da7fe cbnz r0, #0x100da83a
da800 ldr r0, [r4, #8]
da802 movs r1, #3
da804 bl #0x101bc266
da808 ldr r0, [r4, #8]
da80a movs r1, #4
da80c bl #0x101bc27a
da810 ldrb r2, [r5]
da812 adds r1, r5, #4
da814 ldr r0, [r4, #8]
da816 bl #0x101bc2c8
da81a ldr r0, [pc, #0x80] ; 0xc1d44144
da81c movs r1, #1
da81e bl #0x10173186
da822 ldr r0, [r4, #8]
da824 bl #0x101bc320
da828 ldr r0, [pc, #0x70] ; 0xc1d44144
da82a movs r1, #1
da82c mov r2, sp
da82e bl #0x1017318e
da832 ldr r0, [r4, #8]
da834 bl #0x101bc236
da838 movs r6, #1
da83a mov r0, r6
da83c pop {r3, r4, r5, r6, r7, pc}
da83e ldr r0, [pc, #0x58] ; 0xc1806d5c
da840 str r1, [r0, #0x10]
da842 bx lr
da844 ldr r0, [pc, #0x64] ; 0x2c040000
da846 ldr r2, [r0, #0x24]
da848 and r3, r2, #1
da84c ubfx r2, r2, #1, #1
da850 strd r3, r2, [r1]
da854 ldr r2, [r0, #0x24]
da856 lsrs r2, r2, #0x10
da858 strb r2, [r1, #8]
da85a ldr r2, [r0, #0x30]
da85c and r3, r2, #1
da860 ubfx r2, r2, #8, #1
da864 strd r3, r2, [r1, #0xc]
da868 ldr r0, [r0, #0x40]
da86a ubfx r2, r0, #0x10, #4
da86e strb r2, [r1, #0x14]
da870 ubfx r3, r0, #0x14, #4
da874 strb r3, [r1, #0x15]
da876 ubfx r0, r0, #0x18, #1
da87a str r0, [r1, #0x18]
da87c bx lr
da87e ldr r0, [pc, #0x2c] ; 0x2c040000
da880 push {r4, lr}
da882 movw r4, #0x101
da886 ldr r3, [r0, #0x40]
da888 orr.w r2, r1, r2, lsl #8
da88c bics r3, r4
da88e str r3, [r0, #0x40]
da890 ldr r1, [r0, #0x40]
da892 orrs r1, r2
da894 str r1, [r0, #0x40]
da896 pop {r4, pc}
da898 ldr r4, [r3, #0x54]
da89a stm r1!, {r7}
da89c adcs r4, r0
da89e stm r1!, {r2, r4, r6, r7}
da8a0 adr r5, #0xb4
da8a2 asrs r5, r1, #0x20
da8a4 movs r5, r0
da8a6 movs r2, r0
da8a8 movs r5, r3
da8aa movs r4, r0
da8ac movs r0, r0
da8ae cmp r4, #4
da8b0 ands r0, r0
da8b2 lsls r1, r5, #0x10
da8b4 .byte 0xfe, 0xff
da8b6 mrc2 p5, #7, fp, c14, c0, #3
da8ba mov r4, r0
da8bc str r1, [r0]
da8be lsls r0, r1, #1
da8c0 mov r5, r2
da8c2 movs r1, #0
da8c4 bl #0x10172348
da8c8 mov r1, r0
da8ca str r1, [r4, #4]
da8cc movs r0, #0
da8ce strb r0, [r4, #0x18]
da8d0 str r0, [r4, #0x14]
da8d2 mov r1, r5
da8d4 str r0, [r4, #0x1c]
da8d6 add.w r0, r4, #8
da8da pop.w {r4, r5, r6, lr}
da8de b.w #0x10172e9c
da8e2 push {r4, r5, r6, lr}
da8e4 mov r4, r0
da8e6 adds r0, #8
da8e8 mov r5, r0
da8ea bl #0x10172f44
da8ee movs r0, #0
da8f0 strb r0, [r4, #0x18]
da8f2 str r0, [r4, #0x14]
da8f4 str r0, [r4, #0x1c]
da8f6 mov r0, r5
da8f8 pop.w {r4, r5, r6, lr}
da8fc b.w #0x10172f3e
da900 push.w {r4, r5, r6, r7, r8, lr}
da904 mov r4, r0
da906 ldr r0, [r0, #4]
da908 movs r5, #0
da90a mov r6, r1
da90c cbz r0, #0x100da948
da90e ldr r0, [r4, #0x1c]
da910 cbz r0, #0x100da948
da912 add.w r0, r4, #8
da916 mov r7, r0
da918 bl #0x10172f44
da91c ldr r0, [r4, #0x14]
da91e cbz r0, #0x100da92c
da920 ldrb r1, [r4, #0x18]
da922 movs r0, #0
da924 str r0, [r4, #0x14]
da926 cbz r1, #0x100da94c
da928 movs r5, #1
da92a strb r0, [r4, #0x18]
da92c mov r0, r4
da92e bl #0x100da9d6
da932 ldr r2, [r4]
da934 mov r1, r0
da936 mov r0, r6
da938 blx #0x1017306c
da93c mov r0, r7
da93e bl #0x10172f3e
da942 mov r0, r5
da944 pop.w {r4, r5, r6, r7, r8, pc}
da948 movs r0, #0
da94a b #0x100da944
da94c movs r0, #1
da94e b #0x100da928
da950 ldr r1, [r0, #4]
da952 cbz r1, #0x100da95c
da954 ldr r0, [r0, #0x1c]
da956 cbz r0, #0x100da95c
da958 movs r0, #1
da95a bx lr
da95c movs r0, #0
da95e bx lr
da960 ldr r0, [r0, #0x14]
da962 bx lr
da964 push {r4, r5, r6, lr}
da966 mov r4, r0
da968 ldr r0, [r0, #4]
da96a cbz r0, #0x100da998
da96c ldr r0, [r4, #0x1c]
da96e cbz r0, #0x100da998
da970 add.w r0, r4, #8
da974 mov r5, r0
da976 bl #0x10172f44
da97a ldr r0, [r4, #0x14]
da97c cbz r0, #0x100da988
da97e ldrb r1, [r4, #0x18]
da980 movs r0, #0
da982 str r0, [r4, #0x14]
da984 cbz r1, #0x100da99c
da986 strb r0, [r4, #0x18]
da988 mov r0, r5
da98a bl #0x10172f3e
da98e mov r0, r4
da990 pop.w {r4, r5, r6, lr}
da994 b.w #0x100da9d6
da998 movs r0, #0
da99a pop {r4, r5, r6, pc}
da99c movs r0, #1
da99e b #0x100da986
da9a0 push {r4, r5, r6, lr}
da9a2 mov r4, r0
da9a4 ldr r0, [r0, #4]
da9a6 mov r6, r1
da9a8 cmp r0, #0
da9aa beq #0x100da9d4
da9ac add.w r0, r4, #8
da9b0 mov r5, r0
da9b2 bl #0x10172f44
da9b6 ldrb r1, [r4, #0x18]
da9b8 ldrd r2, r0, [r4]
da9bc mla r0, r1, r2, r0
da9c0 mov r1, r6
da9c2 blx #0x1017306c
da9c6 movs r0, #1
da9c8 str r0, [r4, #0x14]
da9ca str r0, [r4, #0x1c]
da9cc mov r0, r5
da9ce bl #0x10172f3e
da9d2 movs r0, #1
da9d4 pop {r4, r5, r6, pc}
da9d6 ldrb r1, [r0, #0x18]
da9d8 cbz r1, #0x100da9e6
da9da movs r1, #0
da9dc ldrd r0, r2, [r0]
da9e0 mla r0, r1, r0, r2
da9e4 bx lr
da9e6 movs r1, #1
da9e8 b #0x100da9dc
da9ea push {r4, r5, r6, lr}
da9ec mov r4, r0
da9ee str r1, [r0]
da9f0 lsls r0, r1, #1
da9f2 mov r5, r2
da9f4 movs r1, #0
da9f6 bl #0x10172348
da9fa mov r1, r0
da9fc str r1, [r4, #4]
da9fe movs r0, #0
daa00 strb r0, [r4, #0x18]
daa02 str r0, [r4, #0x14]
daa04 mov r1, r5
daa06 str r0, [r4, #0x1c]
daa08 str r0, [r4, #0x20]
daa0a add.w r0, r4, #8
daa0e pop.w {r4, r5, r6, lr}
daa12 b.w #0x10172e9c
daa16 push.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, lr}
daa1a movs r5, #0
daa1c mov r4, r0
daa1e adds r0, #8
daa20 mov r6, r3
daa22 ldr.w sl, [sp, #0x28]
daa26 mov sb, r2
daa28 str r5, [r1]
daa2a mov r7, r1
daa2c mov fp, r0
daa2e str r5, [r3]
daa30 bl #0x10172f44
daa34 mov r0, r4
daa36 bl #0x100dac12
daa3a mov.w r8, #1
daa3e cbz r0, #0x100daa5a
daa40 cmp.w sb, #0
daa44 str.w r8, [r7]
daa48 beq #0x100daa5a
daa4a mov r0, r4
daa4c bl #0x100dabfe
daa50 ldr r2, [r4]
daa52 mov r1, r0
daa54 mov r0, sb
daa56 blx #0x1017306c
daa5a mov r0, r4
daa5c bl #0x100dabf4
daa60 cbz r0, #0x100daa7c
daa62 cmp.w sl, #0
daa66 str.w r8, [r6]
daa6a beq #0x100daa7c
daa6c mov r0, r4
daa6e bl #0x100dabea
daa72 ldr r2, [r4]
daa74 mov r1, r0
daa76 mov r0, sl
daa78 blx #0x1017306c
daa7c strb r5, [r4, #0x18]
daa7e mov r0, fp
daa80 str r5, [r4, #0x14]
daa82 str r5, [r4, #0x1c]
daa84 str r5, [r4, #0x20]
daa86 pop.w {r4, r5, r6, r7, r8, sb, sl, fp, ip, lr}
daa8a b.w #0x10172f3e
daa8e push {r4, lr}
daa90 ldr r1, [r0, #4]
daa92 cbz r1, #0x100daa9a
daa94 ldr r1, [r0, #0x14]
daa96 cbz r1, #0x100daa9e
daa98 b #0x100daaa6
daa9a movs r0, #0
daa9c pop {r4, pc}
daa9e bl #0x100dac12
daaa2 cmp r0, #0
daaa4 beq #0x100daa9c
daaa6 movs r0, #1
daaa8 pop {r4, pc}
daaaa push.w {r4, r5, r6, r7, r8, sb, sl, lr}
daaae movs r5, #0
daab0 mov r8, r3
daab2 mov r7, r2
daab4 mov sb, r1
daab6 mov r4, r0
daab8 mov r6, r5
daaba str r5, [r2]
daabc bl #0x100daa8e
daac0 cmp r0, #0
daac2 beq #0x100dab20
daac4 add.w r0, r4, #8
daac8 mov sl, r0
daaca bl #0x10172f44
daace ldr r0, [r4, #0x14]
daad0 cbz r0, #0x100dab08
daad2 ldrb r0, [r4, #0x18]
daad4 str r5, [r4, #0x14]
daad6 cbz r0, #0x100dab24
daad8 movs r0, #0
daada strb r0, [r4, #0x18]
daadc movs r6, #1
daade mov r0, r4
daae0 bl #0x100dabf4
daae4 cbz r0, #0x100dab08
daae6 movs r1, #1
daae8 str r1, [r7]
daaea cmp.w r8, #0
daaee beq #0x100dab00
daaf0 mov r0, r4
daaf2 bl #0x100dabea
daaf6 ldr r2, [r4]
daaf8 mov r1, r0
daafa mov r0, r8
daafc blx #0x1017306c
dab00 ldrb r0, [r4, #0x18]
dab02 add.w r0, r4, r0, lsl #2
dab06 str r5, [r0, #0x1c]
dab08 mov r0, r4
dab0a bl #0x100dabfe
dab0e ldr r2, [r4]
dab10 mov r1, r0
dab12 mov r0, sb
dab14 blx #0x1017306c
dab18 mov r0, sl
dab1a bl #0x10172f3e
dab1e mov r0, r6
dab20 pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
dab24 movs r0, #1
dab26 b #0x100daada
dab28 push.w {r4, r5, r6, r7, r8, lr}
dab2c movs r5, #0
dab2e mov r6, r1
dab30 mov r4, r0
dab32 str r5, [r1]
dab34 bl #0x100daa8e
dab38 cmp r0, #0
dab3a beq #0x100dab80
dab3c add.w r0, r4, #8
dab40 mov r7, r0
dab42 bl #0x10172f44
dab46 ldr r0, [r4, #0x14]
dab48 cbz r0, #0x100dab6c
dab4a ldrb r0, [r4, #0x18]
dab4c str r5, [r4, #0x14]
dab4e cbz r0, #0x100dab7c
dab50 movs r0, #0
dab52 strb r0, [r4, #0x18]
dab54 mov r0, r4
dab56 bl #0x100dabf4
dab5a cbz r0, #0x100dab6c
dab5c mov r0, r4
dab5e bl #0x100dabea
dab62 str r0, [r6]
dab64 ldrb r0, [r4, #0x18]
dab66 add.w r0, r4, r0, lsl #2
dab6a str r5, [r0, #0x1c]
dab6c mov r0, r7
dab6e bl #0x10172f3e
dab72 mov r0, r4
dab74 pop.w {r4, r5, r6, r7, r8, lr}
dab78 b.w #0x100dabfe
dab7c movs r0, #1
dab7e b #0x100dab52
dab80 pop.w {r4, r5, r6, r7, r8, pc}
dab84 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
dab88 mov r4, r0
dab8a mov r7, r3
dab8c movs r0, #0
dab8e str r0, [r2]
dab90 mov r6, r2
dab92 mov r8, r1
dab94 ldr r0, [r4, #4]
dab96 cmp r0, #0
dab98 beq #0x100dab20
dab9a add.w r0, r4, #8
dab9e mov sb, r0
daba0 bl #0x10172f44
daba4 mov r0, r4
daba6 bl #0x100dabf4
dabaa mov.w r5, #1
dabae cbz r0, #0x100dabc4
dabb0 str r5, [r6]
dabb2 cbz r7, #0x100dabc4
dabb4 mov r0, r4
dabb6 bl #0x100dabea
dabba ldr r2, [r4]
dabbc mov r1, r0
dabbe mov r0, r7
dabc0 blx #0x1017306c
dabc4 mov r0, r4
dabc6 bl #0x100dabea
dabca ldr r2, [r4]
dabcc mov r1, r8
dabce blx #0x1017306c
dabd2 ldrb r0, [r4, #0x18]
dabd4 add.w r0, r4, r0, lsl #2
dabd8 str r5, [r0, #0x1c]
dabda mov r0, sb
dabdc str r5, [r4, #0x14]
dabde bl #0x10172f3e
dabe2 movs r0, #1
dabe4 b #0x100dab20
dabe6 ldr r0, [r0, #0x14]
dabe8 bx lr
dabea ldrb r2, [r0, #0x18]
dabec ldm r0, {r0, r1}
dabee mla r0, r2, r0, r1
dabf2 bx lr
dabf4 ldrb r1, [r0, #0x18]
dabf6 add.w r0, r0, r1, lsl #2
dabfa ldr r0, [r0, #0x1c]
dabfc bx lr
dabfe ldrb r1, [r0, #0x18]
dac00 cbz r1, #0x100dac0e
dac02 movs r1, #0
dac04 ldrd r0, r2, [r0]
dac08 mla r0, r1, r0, r2
dac0c bx lr
dac0e movs r1, #1
dac10 b #0x100dac04
dac12 ldrb r1, [r0, #0x18]
dac14 cbz r1, #0x100dac20
dac16 movs r1, #0
dac18 add.w r0, r0, r1, lsl #2
dac1c ldr r0, [r0, #0x1c]
dac1e bx lr
dac20 movs r1, #1
dac22 b #0x100dac18
dac24 movs r1, #0
dac26 str r0, [r0]
dac28 strd r0, r1, [r0, #4]
dac2c bx lr
dac2e ldr r1, [r0]
dac30 cmp r1, r0
dac32 bne #0x100dac38
dac34 movs r0, #1
dac36 bx lr
dac38 movs r0, #0
dac3a bx lr
dac3c str r1, [r0, #8]
dac3e bx lr
dac40 ldr r0, [r0, #8]
dac42 bx lr
dac44 str r1, [r0]
dac46 bx lr
dac48 ldr r0, [r0]
dac4a bx lr
dac4c str r1, [r0, #4]
dac4e bx lr
dac50 ldr r0, [r0, #4]
dac52 bx lr
dac54 str r0, [r1, #4]
dac56 ldr r2, [r0]
dac58 str r2, [r1]
dac5a str r1, [r0]
dac5c ldr r0, [r1]
dac5e str r1, [r0, #4]
dac60 bx lr
dac62 str r0, [r1]
dac64 ldr r2, [r0, #4]
dac66 str r2, [r1, #4]
dac68 str r1, [r0, #4]
dac6a ldr r0, [r1, #4]
dac6c str r1, [r0]
dac6e bx lr
dac70 ldrd r1, r2, [r0]
dac74 str r2, [r1, #4]
dac76 ldrd r1, r0, [r0]
dac7a str r1, [r0]
dac7c bx lr
dac7e b #0x100dac54
dac80 b #0x100dac62
dac82 push {lr}
dac84 ldr r3, [r0]
dac86 mov r0, r3
dac88 bl #0x100dac70
dac8c mov r0, r3
dac8e pop {pc}
dac90 push {lr}
dac92 ldr r3, [r0, #4]
dac94 mov r0, r3
dac96 bl #0x100dac70
dac9a mov r0, r3
dac9c pop {pc}
dac9e ldr r1, [r0, #4]
daca0 mov r2, r0
daca2 movs r0, #0
daca4 b #0x100daca8
daca6 adds r0, r0, #1
daca8 cmp r1, r2
dacaa bne #0x100daca6
dacac bx lr
dacae movs r0, r0
dacb0 push {r4, lr}
dacb2 ldr r4, [pc, #0x3ec] ; 0xc1d495bc
dacb4 ldr r3, [pc, #0x3ec] ; 0xc1808a58
dacb6 ldrd r1, r2, [r4]
dacba ldr r0, [r4, #0x28]
dacbc ldr r3, [r3, #0x1c]
dacbe mla r1, r2, r0, r1
dacc2 blx r3
dacc4 ldr r0, [r4, #0x28]
dacc6 adds r0, r0, #1
dacc8 str r0, [r4, #0x28]
dacca ldr r1, [r4, #8]
daccc cmp r0, r1
dacce bne #0x100dacd4
dacd0 movs r0, #0
dacd2 str r0, [r4, #0x28]
dacd4 pop {r4, pc}
dacd6 mov r3, r0
dacd8 ldr r0, [pc, #0x3c4] ; 0xc1d495bc
dacda push {r4, r5, r6, lr}
dacdc rsb r1, r3, r3, lsl #3
dace0 subs r0, #0x70
dace2 add.w r4, r0, r1, lsl #3
dace6 ldr.w r1, [r0, r1, lsl #3]
dacea ldr r0, [r4, #0x28]
dacec ldrd r2, r5, [r4, #4]
dacf0 mla r1, r2, r0, r1
dacf4 cmp r0, r5
dacf6 bhs #0x100dad1a
dacf8 cmp r3, #0
dacfa ldr r3, [pc, #0x3a8] ; 0xc1808a58
dacfc beq #0x100dad1c
dacfe ldr r3, [r3, #0x14]
dad00 cbz r3, #0x100dad04
dad02 blx r3
dad04 ldr r0, [r4, #0x28]
dad06 ldr r1, [r4, #0x10]
dad08 adds r0, r0, #1
dad0a str r0, [r4, #0x28]
dad0c cmp r1, #1
dad0e bne #0x100dad1a
dad10 ldr r1, [r4, #8]
dad12 cmp r0, r1
dad14 bne #0x100dad1a
dad16 movs r0, #0
dad18 str r0, [r4, #0x28]
dad1a pop {r4, r5, r6, pc}
dad1c ldr r3, [r3, #0x10]
dad1e b #0x100dad00
dad20 ldr r3, [pc, #0x380] ; 0xc1808a58
dad22 push {r4, lr}
dad24 adds r3, #0x38
dad26 ldr.w r2, [r3, r0, lsl #2]
dad2a cbz r2, #0x100dad38
dad2c bics r2, r1
dad2e str.w r2, [r3, r0, lsl #2]
dad32 beq #0x100dad3c
dad34 movs r0, #0
dad36 pop {r4, pc}
dad38 movs r0, #2
dad3a pop {r4, pc}
dad3c ldr r1, [pc, #0x360] ; 0xc1d495bc
dad3e rsb r0, r0, r0, lsl #3
dad42 subs r1, #0x70
dad44 add.w r0, r1, r0, lsl #3
dad48 ldr r0, [r0, #0x18]
dad4a bl #0x100d7bb0
dad4e cmp r0, #0
dad50 beq #0x100dad3a
dad52 movs r0, #1
dad54 pop {r4, pc}
dad56 push {r4, r5, r6, lr}
dad58 ldr r5, [pc, #0x348] ; 0xc1808a58
dad5a mov r4, r0
dad5c mov r6, r1
dad5e adds r5, #0x38
dad60 ldr.w r0, [r5, r4, lsl #2]
dad64 cbz r0, #0x100dad74
dad66 movs r0, #2
dad68 ldr.w r1, [r5, r4, lsl #2]
dad6c orrs r1, r6
dad6e str.w r1, [r5, r4, lsl #2]
dad72 pop {r4, r5, r6, pc}
dad74 ldr r1, [pc, #0x328] ; 0xc1d495bc
dad76 rsb r0, r4, r4, lsl #3
dad7a subs r1, #0x70
dad7c add.w r0, r1, r0, lsl #3
dad80 adds r1, #0xe0
dad82 add.w r1, r1, r4, lsl #3
dad86 ldr r0, [r0, #0x18]
dad88 bl #0x100d7ade
dad8c cmp r0, #0
dad8e beq #0x100dad68
dad90 movs r0, #1
dad92 pop {r4, r5, r6, pc}
dad94 push {r4, r5, r6, lr}
dad96 mov r4, r0
dad98 ldr r5, [r0, #0x24]
dad9a ldrd r2, r0, [r4]
dad9e mov r3, r0
dada0 mla r2, r0, r5, r2
dada4 cbz r1, #0x100dadae
dada6 cmp r1, #1
dada8 beq #0x100dadb8
dadaa movs r0, #2
dadac pop {r4, r5, r6, pc}
dadae ldrd r0, r1, [r4, #0x18]
dadb2 bl #0x100d8256
dadb6 b #0x100dadc0
dadb8 ldrd r0, r1, [r4, #0x18]
dadbc bl #0x100d82aa
dadc0 ldr r0, [r4, #0x24]
dadc2 ldr r1, [r4, #8]
dadc4 adds r0, r0, #1
dadc6 str r0, [r4, #0x24]
dadc8 cmp r0, r1
dadca bne #0x100dadd0
dadcc movs r0, #0
dadce str r0, [r4, #0x24]
dadd0 movs r0, #0
dadd2 pop {r4, r5, r6, pc}
dadd4 movs r0, #1
dadd6 b.w #0x100db65e
dadda movs r0, #0
daddc b.w #0x100db65e
dade0 push {r4, r5, r6, r7, lr}
dade2 ldr r5, [pc, #0x2bc] ; 0xc1d495bc
dade4 movs r4, #0
dade6 sub sp, #0x24
dade8 mov r7, r3
dadea movs r1, #2
dadec str r4, [r5, #0x30]
dadee str r0, [r5, #0x20]
dadf0 ldr r0, [r5, #0xc]
dadf2 str r0, [r5, #0x28]
dadf4 str r0, [r5, #0x2c]
dadf6 str r0, [r5, #0x24]
dadf8 mov r0, r4
dadfa bl #0x100dad56
dadfe cmp r0, #1
dae00 beq #0x100dae0c
dae02 cbnz r0, #0x100dae0c
dae04 ldr r0, [r5, #0x18]
dae06 movs r1, #1
dae08 bl #0x100d7c2a
dae0c movs r6, #1
dae0e strb.w r4, [sp, #4]
dae12 strb.w r4, [sp]
dae16 movs r0, #0xa
dae18 strb.w r0, [sp, #1]
dae1c mov r1, sp
dae1e strb.w r4, [sp, #5]
dae22 strb.w r6, [sp, #2]
dae26 strb.w r6, [sp, #6]
dae2a strb.w r4, [sp, #8]
dae2e strb.w r4, [sp, #3]
dae32 strb.w r4, [sp, #7]
dae36 strb.w r6, [sp, #9]
dae3a ldr r0, [r5, #0x18]
dae3c bl #0x100d7cc2
dae40 movs r0, #3
dae42 strb.w r0, [sp, #0xc]
dae46 ldr r0, [pc, #0x260] ; 0x100daddb
dae48 add r1, sp, #0xc
dae4a str r0, [sp, #0x10]
dae4c ldr r0, [pc, #0x25c] ; 0x100dadd5
dae4e strb.w r6, [sp, #0xd]
dae52 str r0, [sp, #0x14]
dae54 ldr r0, [r5, #0x14]
dae56 str r0, [sp, #0x18]
dae58 ldr r0, [r5, #0x18]
dae5a bl #0x100d8016
dae5e strb.w r4, [sp, #0x1c]
dae62 add r1, sp, #0x1c
dae64 strb.w r4, [sp, #0x1d]
dae68 strb.w r4, [sp, #0x1e]
dae6c strb.w r6, [sp, #0x1f]
dae70 strb.w r4, [sp, #0x20]
dae74 ldr r0, [r5, #0x18]
dae76 bl #0x100d8684
dae7a ldr r4, [pc, #0x228] ; 0xc1808a58
dae7c cmp r7, #1
dae7e bne #0x100dae88
dae80 ldr r0, [r5, #0x18]
dae82 bl #0x100d8584
dae86 str r6, [r4, #0x30]
dae88 ldr r0, [r5, #0x18]
dae8a bl #0x100d84ac
dae8e str r0, [r5, #0x1c]
dae90 bl #0x100dacb0
dae94 ldr r0, [pc, #0x208] ; 0xc1d495bc
dae96 movs r1, #0
dae98 bl #0x100dad94
dae9c ldr r0, [pc, #0x200] ; 0xc1d495bc
dae9e movs r1, #1
daea0 bl #0x100dad94
daea4 ldr r0, [r5, #0x18]
daea6 bl #0x100d7f7a
daeaa ldr r2, [r4, #0x2c]
daeac cbz r2, #0x100daeb4
daeae movs r1, #0
daeb0 ldr r0, [pc, #0x1fc] ; 0x42040720
daeb2 blx r2
daeb4 add sp, #0x24
daeb6 movs r0, #0
daeb8 pop {r4, r5, r6, r7, pc}
daeba mov r1, r0
daebc ldr r0, [pc, #0x1e0] ; 0xc1d495bc
daebe push {r4, lr}
daec0 subs r0, #0xa0
daec2 bl #0x101ee9c8
daec6 movs r0, #1
daec8 pop {r4, pc}
daeca push {r4, r5, r6, lr}
daecc mov r4, r0
daece ldr r0, [r0, #8]
daed0 ldr r3, [r4, #0x24]
daed2 cmp r3, r0
daed4 bne #0x100daeda
daed6 movs r0, #9
daed8 pop {r4, r5, r6, pc}
daeda ldr r0, [r4, #4]
daedc ldr r5, [r4]
daede mov r2, r0
daee0 ldr r6, [r4, #0x34]
daee2 mla r0, r0, r3, r5
daee6 cmp r6, #1
daee8 beq #0x100daef2
daeea cbz r1, #0x100daf20
daeec cmp r1, #1
daeee beq #0x100daf3c
daef0 b #0x100daef8
daef2 cbz r1, #0x100daefc
daef4 cmp r1, #1
daef6 beq #0x100daf0e
daef8 movs r0, #2
daefa pop {r4, r5, r6, pc}
daefc ldrd r5, r1, [r4, #0x18]
daf00 mov r3, r2
daf02 mov r2, r1
daf04 mov r1, r0
daf06 mov r0, r5
daf08 bl #0x100d8166
daf0c b #0x100daf2e
daf0e ldrd r5, r1, [r4, #0x18]
daf12 mov r3, r2
daf14 mov r2, r1
daf16 mov r1, r0
daf18 mov r0, r5
daf1a bl #0x100d81ee
daf1e b #0x100daf2e
daf20 ldr r3, [pc, #0x180] ; 0xc1808a58
daf22 mov r1, r0
daf24 ldr r5, [r4, #0x18]
daf26 adds r3, #0x34
daf28 mov r0, r5
daf2a bl #0x100d80c4
daf2e ldr r0, [r4, #0x24]
daf30 ldr r1, [r4, #0x10]
daf32 adds r0, r0, #1
daf34 str r0, [r4, #0x24]
daf36 cmp r1, #1
daf38 beq #0x100daf40
daf3a b #0x100daf4a
daf3c movs r0, #5
daf3e pop {r4, r5, r6, pc}
daf40 ldr r1, [r4, #8]
daf42 cmp r0, r1
daf44 bne #0x100daf4a
daf46 movs r0, #0
daf48 str r0, [r4, #0x24]
daf4a movs r0, #0
daf4c pop {r4, r5, r6, pc}
daf4e push {r4, r5, r6, lr}
daf50 movs r4, r0
daf52 mov r5, r1
daf54 beq #0x100daf80
daf56 movs r1, #4
daf58 ldr r0, [pc, #0x158] ; 0xc1d49468
daf5a bl #0x10173180
daf5e ldr r0, [pc, #0x140] ; 0xc1d495bc
daf60 rsb r1, r4, r4, lsl #3
daf64 subs r0, #0x70
daf66 add.w r0, r0, r1, lsl #3
daf6a ldr r2, [r0, #8]
daf6c ldr r1, [r0, #0x24]
daf6e cmp r1, r2
daf70 bhs #0x100daf84
daf72 ldr r1, [r0, #0x30]
daf74 cmp r1, #1
daf76 beq #0x100daf84
daf78 mov r1, r5
daf7a pop.w {r4, r5, r6, lr}
daf7e b #0x100daeca
daf80 movs r1, #2
daf82 b #0x100daf58
daf84 pop {r4, r5, r6, pc}
daf86 ldr r0, [pc, #0x118] ; 0xc1d495bc
daf88 subs r0, #0x70
daf8a ldr r0, [r0, #0x64]
daf8c cmp r0, #1
daf8e beq #0x100daf96
daf90 movs r1, #1
daf92 mov r0, r1
daf94 b #0x100daf4e
daf96 bx lr
daf98 ldr r0, [pc, #0x104] ; 0xc1d495bc
daf9a subs r0, #0x70
daf9c ldr r0, [r0, #0x64]
daf9e cmp r0, #1
dafa0 beq #0x100dafa8
dafa2 movs r1, #0
dafa4 movs r0, #1
dafa6 b #0x100daf4e
dafa8 bx lr
dafaa ldr r0, [pc, #0xf4] ; 0xc1d495bc
dafac subs r0, #0x70
dafae ldr r0, [r0, #0x2c]
dafb0 cmp r0, #1
dafb2 beq #0x100dafba
dafb4 movs r1, #1
dafb6 movs r0, #0
dafb8 b #0x100daf4e
dafba bx lr
dafbc ldr r0, [pc, #0xe0] ; 0xc1d495bc
dafbe subs r0, #0x70
dafc0 ldr r0, [r0, #0x2c]
dafc2 cmp r0, #1
dafc4 beq #0x100dafcc
dafc6 movs r1, #0
dafc8 mov r0, r1
dafca b #0x100daf4e
dafcc bx lr
dafce push.w {r4, r5, r6, r7, r8, lr}
dafd2 mov r6, r1
dafd4 mov r1, r0
dafd6 ldr r0, [pc, #0xc8] ; 0xc1d495bc
dafd8 sub sp, #0x28
dafda rsb r2, r6, r6, lsl #3
dafde subs r0, #0x70
dafe0 ldr r7, [sp, #0x40]
dafe2 add.w r4, r0, r2, lsl #3
dafe6 movs r5, #0
dafe8 str r5, [r0, #0x30]
dafea str r5, [r0, #0x68]
dafec str r7, [r4, #0x34]
dafee str r5, [r4, #0x2c]
daff0 str r1, [r4, #0x20]
daff2 movs r1, #1
daff4 ldr r0, [r4, #0xc]
daff6 str r0, [r4, #0x24]
daff8 str r0, [r4, #0x28]
daffa mov r0, r6
daffc bl #0x100dad56
db000 cmp r0, #1
db002 beq #0x100db00e
db004 cbnz r0, #0x100db00e
db006 ldr r0, [r4, #0x18]
db008 movs r1, #1
db00a bl #0x100d7c2a
db00e mov.w r8, #1
db012 strb.w r5, [sp, #3]
db016 strb.w r5, [sp, #4]
db01a movs r1, #0x45
db01c strb.w r5, [sp]
db020 strb.w r5, [sp, #5]
db024 strb.w r1, [sp, #1]
db028 mov r1, sp
db02a strb.w r8, [sp, #6]
db02e strb.w r5, [sp, #8]
db032 strb.w r8, [sp, #2]
db036 strb.w r5, [sp, #7]
db03a strb.w r8, [sp, #9]
db03e ldr r0, [r4, #0x18]
db040 bl #0x100d7c46
db044 movs r0, #3
db046 strb.w r0, [sp, #0xc]
db04a cmp r7, #1
db04c beq #0x100db0c0
db04e movs r0, #0
db050 strb.w r0, [sp, #0xd]
db054 ldr r0, [r4, #0x14]
db056 str r0, [sp, #0x18]
db058 cbz r6, #0x100db09e
db05a ldr r0, [pc, #0x5c] ; 0x100daf99
db05c str r0, [sp, #0x10]
db05e ldr r0, [pc, #0x5c] ; 0x100daf87
db060 add r1, sp, #0xc
db062 str r0, [sp, #0x14]
db064 ldr r0, [r4, #0x18]
db066 bl #0x100d7fbc
db06a strb.w r5, [sp, #0x1c]
db06e add r1, sp, #0x1c
db070 strb.w r5, [sp, #0x1d]
db074 strb.w r5, [sp, #0x1e]
db078 strb.w r8, [sp, #0x1f]
db07c strb.w r5, [sp, #0x20]
db080 ldr r0, [r4, #0x18]
db082 bl #0x100d862c
db086 ldr r0, [r4, #0x18]
db088 bl #0x100d848e
db08c movs r1, #0
db08e str r0, [r4, #0x1c]
db090 mov r0, r4
db092 bl #0x100daeca
db096 ldr r0, [r4, #0x34]
db098 cmp r0, #1
db09a beq #0x100db0cc
db09c b #0x100db0d4
db09e b #0x100db0c4
db0a0 str r5, [sp, #0x2f0]
db0a2 stm r1!, {r2, r4, r6, r7}
db0a4 ldrh r0, [r3, #0x12]
db0a6 stm r1!, {r7}
db0a8 add r5, sp, #0x36c
db0aa asrs r5, r1, #0x20
db0ac add r5, sp, #0x354
db0ae asrs r5, r1, #0x20
db0b0 lsls r0, r4, #0x1c
db0b2 tst r4, r0
db0b4 str r4, [sp, #0x1a0]
db0b6 stm r1!, {r2, r4, r6, r7}
db0b8 add r7, sp, #0x264
db0ba asrs r5, r1, #0x20
db0bc add r7, sp, #0x21c
db0be asrs r5, r1, #0x20
db0c0 movs r0, #1
db0c2 b #0x100db050
db0c4 ldr r0, [pc, #0x3f8] ; 0x100dafbd
db0c6 str r0, [sp, #0x10]
db0c8 ldr r0, [pc, #0x3f8] ; 0x100dafab
db0ca b #0x100db060
db0cc movs r1, #1
db0ce mov r0, r4
db0d0 bl #0x100daeca
db0d4 ldr r0, [r4, #0x18]
db0d6 bl #0x100d7f44
db0da add sp, #0x28
db0dc movs r0, #0
db0de pop.w {r4, r5, r6, r7, r8, pc}
db0e2 push {r3, r4, r5, r6, r7, lr}
db0e4 ldr r2, [pc, #0x3e0] ; 0xbdfbf8fe
db0e6 mov r4, r0
db0e8 ldr r1, [r0, #0x10]
db0ea ldr r5, [pc, #0x3e0] ; 0xc1d4954c
db0ec ldr r0, [pc, #0x3e0] ; 0xc1808a58
db0ee add r1, r2
db0f0 cmp r1, #0xe
db0f2 bhs #0x100db1f0
db0f4 tbb [pc, r1]
db0f8 movs r1, #7
db0fa subs r6, #0x2a
db0fc ldrsh r7, [r0, r1]
db0fe strh r1, [r5, #0x2a]
db100 ldr r1, [sp, #0x368]
db102 sub sp, #0x90
db104 ldm r2!, {r0, r3, r4, r5, r7}
db106 ldr r5, [r4, #0x14]
db108 ldr r1, [r5]
db10a cmp r1, #0
db10c ldr r1, [r5, #0x18]
db10e beq #0x100db132
db110 str r1, [r0, #0x14]
db112 ldr r1, [r5, #0x1c]
db114 str r1, [r0, #0x24]
db116 ldr r0, [r5, #0x10]
db118 str r0, [sp]
db11a ldm r5!, {r1}
db11c ldm.w r5, {r0, r2, r3}
db120 bl #0x100dafce
db124 ldr r2, [r4, #0xc]
db126 cmp r2, #0
db128 beq #0x100db1f0
db12a ldr r0, [pc, #0x39c] ; 0xbdfbf8fe
db12c ldr r1, [r4, #0x18]
db12e rsbs r0, r0, #0
db130 b #0x100db2a4
db132 str r1, [r0, #0x10]
db134 ldr r1, [r5, #0x1c]
db136 str r1, [r0, #0x20]
db138 b #0x100db116
db13a ldr r0, [r4, #0x14]
db13c bl #0x100db688
db140 ldr r2, [r4, #0xc]
db142 cmp r2, #0
db144 beq #0x100db1f0
db146 ldr r0, [pc, #0x38c] ; 0x42040703
db148 ldr r1, [r4, #0x18]
db14a b #0x100db2a4
db14c ldr r5, [r4, #0x14]
db14e ldr r1, [r5, #0x10]
db150 str r1, [r0, #0x18]
db152 ldr r1, [r5, #0x14]
db154 str r1, [r0, #0x1c]
db156 ldr r1, [r5, #0x18]
db158 str r1, [r0, #0x28]
db15a ldr r1, [r5, #0x1c]
db15c str r1, [r0, #0x2c]
db15e ldm.w r5, {r0, r1, r2, r3}
db162 bl #0x100dade0
db166 ldr r2, [r4, #0xc]
db168 cmp r2, #0
db16a beq #0x100db1f0
db16c ldr r0, [pc, #0x364] ; 0x42040703
db16e ldr r1, [r4, #0x18]
db170 adds r0, r0, #1
db172 b #0x100db2a4
db174 bl #0x100db616
db178 ldr r2, [r4, #0xc]
db17a cmp r2, #0
db17c beq #0x100db1f0
db17e ldr r0, [pc, #0x354] ; 0x42040703
db180 ldr r1, [r4, #0x18]
db182 adds r0, r0, #2
db184 b #0x100db2a4
db186 ldr r6, [r4, #0x14]
db188 movs r1, #4
db18a mov r0, r6
db18c bl #0x100dad56
db190 cmp r0, #1
db192 beq #0x100db1a6
db194 cbnz r0, #0x100db1a6
db196 rsb r0, r6, r6, lsl #3
db19a movs r1, #1
db19c add.w r0, r5, r0, lsl #3
db1a0 ldr r0, [r0, #0x18]
db1a2 bl #0x100d7c2a
db1a6 ldr r2, [r4, #0xc]
db1a8 cmp r2, #0
db1aa beq #0x100db2ac
db1ac ldr r0, [pc, #0x324] ; 0x42040703
db1ae ldr r1, [r4, #0x18]
db1b0 adds r0, r0, #3
db1b2 b #0x100db2a4
db1b4 ldr r0, [r4, #0x14]
db1b6 movs r1, #4
db1b8 bl #0x100dad20
db1bc ldr r2, [r4, #0xc]
db1be cmp r2, #0
db1c0 beq #0x100db2ac
db1c2 ldr r0, [pc, #0x310] ; 0x42040703
db1c4 ldr r1, [r4, #0x18]
db1c6 adds r0, r0, #4
db1c8 b #0x100db2a4
db1ca ldr r0, [r4, #0x14]
db1cc ldrd r1, r2, [r0]
db1d0 rsb r1, r1, r1, lsl #3
db1d4 str.w r2, [r5, r1, lsl #3]
db1d8 add.w r1, r5, r1, lsl #3
db1dc ldr r2, [r0, #8]
db1de str r2, [r1, #4]
db1e0 ldr r2, [r0, #0xc]
db1e2 str r2, [r1, #8]
db1e4 ldr r2, [r0, #0x10]
db1e6 str r2, [r1, #0xc]
db1e8 ldr r2, [r0, #0x14]
db1ea str r2, [r1, #0x10]
db1ec ldr r0, [r0, #0x18]
db1ee b #0x100db1f2
db1f0 b #0x100db2ac
db1f2 str r0, [r1, #0x14]
db1f4 ldr r2, [r4, #0xc]
db1f6 cmp r2, #0
db1f8 beq #0x100db2ac
db1fa ldr r0, [pc, #0x2d8] ; 0x42040703
db1fc ldr r1, [r4, #0x18]
db1fe adds r0, r0, #5
db200 b #0x100db2a4
db202 ldr r0, [pc, #0x2c8] ; 0xc1d4954c
db204 movs r2, #0
db206 ldr r1, [r4, #0x14]
db208 adds r0, #0x70
db20a ldr r3, [r1]
db20c str r3, [r0]
db20e ldr r3, [r1, #4]
db210 str r3, [r0, #4]
db212 ldr r3, [r1, #8]
db214 strd r3, r2, [r0, #8]
db218 ldr r1, [r1, #0xc]
db21a str r1, [r0, #0x14]
db21c ldr r2, [r4, #0xc]
db21e cmp r2, #0
db220 beq #0x100db2ac
db222 ldr r0, [pc, #0x2b0] ; 0x42040703
db224 ldr r1, [r4, #0x18]
db226 adds r0, r0, #6
db228 b #0x100db2a4
db22a ldr r0, [r4, #0x14]
db22c ldr r0, [r0]
db22e bl #0x100dacd6
db232 ldr r2, [r4, #0xc]
db234 cmp r2, #0
db236 beq #0x100db2ac
db238 ldr r0, [pc, #0x298] ; 0x42040703
db23a ldr r1, [r4, #0x18]
db23c adds r0, #8
db23e b #0x100db2a4
db240 ldr r2, [r4, #0x14]
db242 ldr r3, [r0, #0x18]
db244 ldm r2, {r0, r1, r2}
db246 cbz r3, #0x100db24a
db248 blx r3
db24a ldr r2, [r4, #0xc]
db24c cmp r2, #0
db24e beq #0x100db2ac
db250 ldr r0, [pc, #0x280] ; 0x42040703
db252 ldr r1, [r4, #0x18]
db254 adds r0, #9
db256 b #0x100db2a4
db258 bl #0x100dacb0
db25c ldr r2, [r4, #0xc]
db25e cmp r2, #0
db260 beq #0x100db2ac
db262 ldr r0, [pc, #0x270] ; 0x42040703
db264 ldr r1, [r4, #0x18]
db266 adds r0, #0xa
db268 b #0x100db2a4
db26a ldr r1, [r4, #0x14]
db26c cbz r1, #0x100db288
db26e ldr r3, [r0, #0x24]
db270 cbz r3, #0x100db27a
db272 movs r2, #0
db274 mov r1, r2
db276 mov r0, r2
db278 blx r3
db27a ldr r2, [r4, #0xc]
db27c cmp r2, #0
db27e beq #0x100db2ac
db280 ldr r0, [pc, #0x250] ; 0x42040703
db282 ldr r1, [r4, #0x18]
db284 adds r0, #0xb
db286 b #0x100db2a4
db288 ldr r3, [r0, #0x20]
db28a b #0x100db270
db28c ldr r3, [r0, #0x28]
db28e cbz r3, #0x100db298
db290 movs r2, #0
db292 mov r1, r2
db294 mov r0, r2
db296 blx r3
db298 ldr r2, [r4, #0xc]
db29a cmp r2, #0
db29c beq #0x100db2ac
db29e ldr r0, [pc, #0x234] ; 0x42040703
db2a0 ldr r1, [r4, #0x18]
db2a2 adds r0, #0xc
db2a4 add sp, #4
db2a6 pop.w {r4, r5, r6, r7, lr}
db2aa bx r2
db2ac pop {r3, r4, r5, r6, r7, pc}
db2ae mov r2, r0
db2b0 ldr r0, [pc, #0x218] ; 0xc1d4954c
db2b2 ldr r1, [pc, #0x224] ; 0x100db0e3
db2b4 subs r0, #0x30
db2b6 b.w #0x101ee9a0
db2ba movs r0, #4
db2bc push {r4, lr}
db2be bl #0x1018bfd4
db2c2 ldr r4, [pc, #0x208] ; 0xc1d4954c
db2c4 adds r4, #0xe0
db2c6 strh r0, [r4]
db2c8 movs r0, #5
db2ca bl #0x1018bfd4
db2ce strh r0, [r4, #2]
db2d0 movs r0, #6
db2d2 bl #0x1018bfd4
db2d6 strh r0, [r4, #4]
db2d8 movs r0, #7
db2da bl #0x1018bfd4
db2de strh r0, [r4, #6]
db2e0 movs r0, #8
db2e2 bl #0x1018bfd4
db2e6 strh r0, [r4, #8]
db2e8 movs r0, #9
db2ea bl #0x1018bfd4
db2ee strh r0, [r4, #0xa]
db2f0 movw r1, #0x158
db2f4 strh r1, [r4, #0xc]
db2f6 strh r1, [r4, #0xe]
db2f8 pop {r4, pc}
db2fa ldr r0, [pc, #0x1d0] ; 0xc1d4954c
db2fc subs r0, #0x30
db2fe b.w #0x101ee9c2
db302 bx lr
db304 bx lr
db306 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
db30a movs r0, #0x4f
db30c bl #0x1018bf62
db310 mov r4, r0
db312 movs r0, #0x50
db314 bl #0x1018bf62
db318 mov r7, r0
db31a movs r0, #0x51
db31c bl #0x1018bf62
db320 mov r8, r0
db322 movs r0, #0x52
db324 bl #0x1018bf62
db328 movs r1, #0x38
db32a mov sb, r0
db32c ldr r0, [pc, #0x19c] ; 0xc1d4954c
db32e bl #0x10173018
db332 ldr r0, [pc, #0x198] ; 0xc1d4954c
db334 movs r1, #0x38
db336 adds r0, #0x38
db338 bl #0x10173018
db33c ldr r0, [pc, #0x18c] ; 0xc1d4954c
db33e movs r1, #0x38
db340 adds r0, #0x70
db342 bl #0x10173018
db346 movw r6, #0x108
db34a mov r0, r6
db34c bl #0x101bbfb4
db350 ldr r5, [pc, #0x178] ; 0xc1d4954c
db352 str r0, [r5, #0x18]
db354 adds r0, r6, #1
db356 bl #0x101bbfb4
db35a str r0, [r5, #0x50]
db35c mov r0, r6
db35e bl #0x101bbfb4
db362 add.w r6, r5, #0x70
db366 str r0, [r6, #0x18]
db368 mov r0, r4
db36a bl #0x101bbfb4
db36e ldr r4, [pc, #0x160] ; 0xc1808a58
db370 str r0, [r4]
db372 mov r0, r7
db374 bl #0x101bbfb4
db378 str r0, [r4, #4]
db37a mov r0, r8
db37c bl #0x101bbfb4
db380 str r0, [r4, #8]
db382 mov r0, sb
db384 bl #0x101bbfb4
db388 str r0, [r4, #0xc]
db38a movs r1, #1
db38c ldr r0, [r4]
db38e bl #0x101af110
db392 ldr r0, [r4]
db394 movs r1, #1
db396 bl #0x101af144
db39a ldr r0, [r4]
db39c movs r1, #0
db39e bl #0x101af0d4
db3a2 ldr r0, [r4, #4]
db3a4 movs r1, #0
db3a6 bl #0x101af110
db3aa ldr r0, [r4, #4]
db3ac movs r1, #1
db3ae bl #0x101af144
db3b2 ldr r0, [r4, #4]
db3b4 movs r1, #0
db3b6 bl #0x101af0d4
db3ba ldr r0, [r4, #8]
db3bc movs r1, #1
db3be bl #0x101af110
db3c2 ldr r0, [r4, #8]
db3c4 movs r1, #1
db3c6 bl #0x101af144
db3ca ldr r0, [r4, #8]
db3cc movs r1, #0
db3ce bl #0x101af0d4
db3d2 ldr r0, [r4, #0xc]
db3d4 movs r1, #1
db3d6 bl #0x101af110
db3da ldr r0, [r4, #0xc]
db3dc movs r1, #1
db3de bl #0x101af144
db3e2 ldr r0, [r4, #0xc]
db3e4 movs r1, #0
db3e6 bl #0x101af0d4
db3ea bl #0x100dbd16
db3ee cbz r0, #0x100db3f4
db3f0 bl #0x100d86da
db3f4 movs r0, #1
db3f6 str r0, [r5, #0x2c]
db3f8 str r0, [r5, #0x64]
db3fa movs r7, #0
db3fc str r0, [r6, #0x30]
db3fe str r7, [r5, #0x30]
db400 str r7, [r5, #0x68]
db402 ldr r1, [pc, #0xd8] ; 0x100db305
db404 ldr r0, [r5, #0x18]
db406 bl #0x100d8626
db40a ldr r1, [pc, #0xd4] ; 0x100db303
db40c ldr r0, [r5, #0x50]
db40e bl #0x100d8626
db412 ldr r0, [pc, #0xbc] ; 0xc1808a58
db414 str r7, [r4, #0x30]
db416 adds r0, #0x38
db418 str r7, [r0]
db41a str r7, [r0, #4]
db41c pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
db420 bx lr
db422 ldr r1, [pc, #0xa8] ; 0xc1d4954c
db424 movs r0, #1
db426 str r0, [r1, #0x30]
db428 bx lr
db42a ldr r1, [pc, #0xa0] ; 0xc1d4954c
db42c movs r0, #1
db42e str r0, [r1, #0x68]
db430 bx lr
db432 push {r2, r3, r4, lr}
db434 mov r4, r0
db436 ldr r0, [pc, #0x94] ; 0xc1d4954c
db438 mov r1, sp
db43a adds r0, #0x70
db43c ldr r0, [r0, #0x18]
db43e bl #0x100d85f4
db442 ldr r0, [sp]
db444 strh r0, [r4]
db446 ldr r0, [sp, #4]
db448 strh r0, [r4, #2]
db44a pop {r2, r3, r4, pc}
db44c ldr r2, [pc, #0x78] ; 0xbdfbf8fe
db44e push {r4, lr}
db450 subs r2, #0xa
db452 mov r4, r1
db454 cmn r0, r2
db456 bne #0x100db466
db458 cmp r4, #0
db45a beq #0x100db474
db45c ldr r0, [r4, #0x14]
db45e cbz r0, #0x100db46a
db460 bl #0x1017235a
db464 b #0x100db46a
db466 cmp r4, #0
db468 beq #0x100db474
db46a mov r0, r4
db46c pop.w {r4, lr}
db470 b.w #0x1017235a
db474 pop {r4, pc}
db476 push.w {r3, r4, r5, r6, r7, r8, sb, lr}
db47a ldr r5, [pc, #0x58] ; 0x42040703
db47c movs r4, #0
db47e ldr r1, [pc, #0x4c] ; 0xc1d4954c
db480 movs r6, #1
db482 adds r5, #8
db484 str r4, [sp]
db486 adds r2, r5, #2
db488 subs r1, #0xa0
db48a add.w r3, r1, #0x148
db48e add.w r0, r1, #0x1c
db492 strd r4, r2, [r1, #0xc]
db496 str r4, [r1, #0x14]
db498 add.w r7, r0, #0x148
db49c str r4, [r1, #0x18]
db49e adds r1, #0x38
db4a0 str r4, [r3]
db4a2 add.w r2, r0, #0x38
db4a6 str r4, [r0, #0xc]
db4a8 strd r5, r3, [r0, #0x10]
db4ac str r4, [r0, #0x18]
db4ae add.w r0, r1, #0xc
db4b2 str r6, [r7]
db4b4 adds r3, r5, #4
db4b6 stm.w r0, {r4, r5, r7}
db4ba str r4, [r1, #0x18]
db4bc b #0x100db4e4
db4be movs r0, r0
db4c0 add r7, sp, #0x2f4
db4c2 asrs r5, r1, #0x20
db4c4 add r7, sp, #0x2ac
db4c6 asrs r5, r1, #0x20
db4c8 .byte 0xfe, 0xf8
db4ca pop {r0, r1, r3, r4, r5, r6, r7, pc}
db4cc str r5, [sp, #0x130]
db4ce stm r1!, {r2, r4, r6, r7}
db4d0 ldrh r0, [r3, #0x12]
db4d2 stm r1!, {r7}
db4d4 lsls r3, r0, #0x1c
db4d6 tst r4, r0
db4d8 sub sp, #0x18c
db4da asrs r5, r1, #0x20
db4dc cbz r5, #0x100db520
db4de asrs r5, r1, #0x20
db4e0 cbz r3, #0x100db524
db4e2 asrs r5, r1, #0x20
db4e4 strd r4, r3, [r2, #0xc]
db4e8 ldr.w r8, [pc, #0x1f0] ; 0x100db44d
db4ec subs r7, r3, #3
db4ee str r4, [r2, #0x14]
db4f0 add.w r5, r1, #0xd8
db4f4 mov.w sb, #0x3f
db4f8 str r4, [r2, #0x18]
db4fa ldr r0, [pc, #0x1e4] ; 0xc1d49468
db4fc mov r2, sp
db4fe mov r1, sb
db500 bl #0x1017318e
db504 ldr r0, [pc, #0x1d8] ; 0xc1d49468
db506 ldr r1, [sp]
db508 bl #0x10173186
db50c ldr r0, [sp]
db50e lsls r0, r0, #0x1f
db510 beq #0x100db51a
db512 ldr r0, [pc, #0x1cc] ; 0xc1d49468
db514 adds r0, #0x44
db516 bl #0x100daeba
db51a ldr r0, [sp]
db51c lsls r0, r0, #0x1e
db51e bpl #0x100db528
db520 ldr r0, [pc, #0x1bc] ; 0xc1d49468
db522 adds r0, #0x60
db524 bl #0x100daeba
db528 ldr r0, [sp]
db52a lsls r0, r0, #0x1d
db52c bpl #0x100db536
db52e ldr r0, [pc, #0x1b0] ; 0xc1d49468
db530 adds r0, #0x7c
db532 bl #0x100daeba
db536 ldr r0, [sp]
db538 lsls r0, r0, #0x1c
db53a bpl #0x100db582
db53c movs r1, #0
db53e movs r0, #0x1c
db540 bl #0x10172348
db544 movs r6, r0
db546 beq #0x100db5e8
db548 movs r1, #0
db54a movs r0, #0xc
db54c bl #0x10172348
db550 cbz r0, #0x100db5d0
db552 ldr r1, [r5, #0x2c]
db554 str r1, [r0]
db556 ldr r1, [r5, #4]
db558 str r1, [r0, #8]
db55a ldrd r1, r2, [r5]
db55e ldr r3, [r5, #0x2c]
db560 mla r1, r2, r3, r1
db564 str r1, [r0, #4]
db566 strd r0, r6, [r6, #0x14]
db56a strd r8, r7, [r6, #0xc]
db56e mov r0, r6
db570 bl #0x100daeba
db574 ldr r0, [r5, #0x2c]
db576 adds r0, r0, #1
db578 str r0, [r5, #0x2c]
db57a ldr r1, [r5, #8]
db57c cmp r0, r1
db57e bne #0x100db582
db580 str r4, [r5, #0x2c]
db582 ldr r0, [sp]
db584 lsls r0, r0, #0x1b
db586 bpl #0x100db5ce
db588 movs r1, #0
db58a movs r0, #0x1c
db58c bl #0x10172348
db590 movs r6, r0
db592 beq #0x100db5e8
db594 movs r1, #0
db596 movs r0, #0xc
db598 bl #0x10172348
db59c cbz r0, #0x100db5d0
db59e ldr r1, [r5, #0x2c]
db5a0 str r1, [r0]
db5a2 ldr r1, [r5, #0x34]
db5a4 str r1, [r0, #8]
db5a6 ldrd r1, r2, [r5]
db5aa ldr r3, [r5, #0x2c]
db5ac mla r1, r2, r3, r1
db5b0 str r1, [r0, #4]
db5b2 strd r0, r6, [r6, #0x14]
db5b6 strd r8, r7, [r6, #0xc]
db5ba mov r0, r6
db5bc bl #0x100daeba
db5c0 ldr r0, [r5, #0x2c]
db5c2 adds r0, r0, #1
db5c4 str r0, [r5, #0x2c]
db5c6 ldr r1, [r5, #8]
db5c8 cmp r0, r1
db5ca bne #0x100db5ce
db5cc str r4, [r5, #0x2c]
db5ce b #0x100db5d2
db5d0 b #0x100db5e2
db5d2 ldr r0, [sp]
db5d4 lsls r0, r0, #0x1a
db5d6 bpl #0x100db4fa
db5d8 ldr r0, [pc, #0x104] ; 0xc1d49468
db5da adds r0, #0x98
db5dc bl #0x100daeba
db5e0 b #0x100db4fa
db5e2 mov r0, r6
db5e4 bl #0x1017235a
db5e8 pop.w {r3, r4, r5, r6, r7, r8, sb, pc}
db5ec push {r4, lr}
db5ee adr r1, #0xf4
db5f0 mov r4, r0
db5f2 ldr r0, [pc, #0xec] ; 0xc1d49468
db5f4 bl #0x101730f4
db5f8 ldr r0, [pc, #0xe4] ; 0xc1d49468
db5fa mov r2, r4
db5fc pop.w {r4, lr}
db600 ldr r1, [pc, #0xec] ; 0x100db477
db602 subs r0, #0x20
db604 b.w #0x10172c6a
db608 bx lr
db60a ldr r0, [pc, #0xd4] ; 0xc1d49468
db60c movs r1, #0
db60e subs r0, #0x20
db610 b.w #0x10172d14
db614 bx lr
db616 push {r4, r5, r6, lr}
db618 ldr r4, [pc, #0xd8] ; 0xc1d495bc
db61a ldr r0, [r4, #0x30]
db61c cbnz r0, #0x100db652
db61e movs r0, #1
db620 str r0, [r4, #0x30]
db622 ldr r0, [r4, #0x18]
db624 bl #0x100d83ca
db628 str r0, [r4, #0x34]
db62a movs r1, #0x10
db62c ldr r0, [pc, #0xb0] ; 0xc1d49468
db62e bl #0x10173180
db632 ldr r0, [r4, #0x18]
db634 bl #0x100d7f98
db638 ldr r5, [pc, #0xbc] ; 0xc1808a58
db63a ldr r0, [r5, #0x30]
db63c cmp r0, #1
db63e bne #0x100db64a
db640 ldr r0, [r4, #0x18]
db642 bl #0x100d8594
db646 movs r0, #0
db648 str r0, [r5, #0x30]
db64a movs r1, #2
db64c movs r0, #0
db64e bl #0x100dad20
db652 ldr r0, [pc, #0x8c] ; 0xc1d49468
db654 movs r1, #0x20
db656 bl #0x10173180
db65a movs r0, #0
db65c pop {r4, r5, r6, pc}
db65e push {r4, lr}
db660 mov r4, r0
db662 ldr r0, [pc, #0x90] ; 0xc1d495bc
db664 ldr r0, [r0, #0x30]
db666 cmp r0, #1
db668 beq #0x100db686
db66a ldr r0, [pc, #0x74] ; 0xc1d49468
db66c movs r1, #8
db66e bl #0x10173180
db672 ldr r0, [pc, #0x6c] ; 0xc1d49468
db674 movs r1, #1
db676 bl #0x10173180
db67a mov r1, r4
db67c ldr r0, [pc, #0x74] ; 0xc1d495bc
db67e pop.w {r4, lr}
db682 b.w #0x100dad94
db686 pop {r4, pc}
db688 push.w {r4, r5, r6, r7, r8, lr}
db68c mov r6, r0
db68e ldr r0, [pc, #0x64] ; 0xc1d495bc
db690 rsb r7, r6, r6, lsl #3
db694 subs r0, #0x70
db696 add.w r4, r0, r7, lsl #3
db69a ldr r0, [r4, #0x2c]
db69c cbnz r0, #0x100db6b8
db69e ldr r0, [r4, #0x18]
db6a0 bl #0x100d82f0
db6a4 ldr r0, [r4, #0x18]
db6a6 bl #0x100d7f5c
db6aa movs r0, #1
db6ac bl #0x10172d3e
db6b0 movs r1, #1
db6b2 mov r0, r6
db6b4 bl #0x100dad20
db6b8 ldr r0, [pc, #0x24] ; 0xc1d49468
db6ba movs r5, #0
db6bc ldr r1, [pc, #0x3c] ; 0x4204070e
db6be adds r0, #0xc
db6c0 add.w r0, r0, r7, lsl #2
db6c4 strd r5, r1, [r0, #0xc]
db6c8 strd r6, r5, [r0, #0x14]
db6cc bl #0x100daeba
db6d0 movs r0, #1
db6d2 strd r0, r5, [r4, #0x2c]
db6d6 movs r0, #0
db6d8 b #0x100db0de
db6da movs r0, r0
db6dc push {r0, r2, r3, r6}
db6de asrs r5, r1, #0x20
db6e0 str r4, [sp, #0x1a0]
db6e2 stm r1!, {r2, r4, r6, r7}
db6e4 strb r1, [r0, #0x15]
db6e6 strh r4, [r4, r5]
db6e8 cmp r6, lr
db6ea adds r1, #0x76
db6ec movs r0, r0
db6ee movs r0, r0
db6f0 push {r0, r1, r2, r4, r5, r6}
db6f2 asrs r5, r1, #0x20
db6f4 str r5, [sp, #0x2f0]
db6f6 stm r1!, {r2, r4, r6, r7}
db6f8 ldrh r0, [r3, #0x12]
db6fa stm r1!, {r7}
db6fc lsls r6, r1, #0x1c
db6fe tst r4, r0
db700 cmp r0, #7
db702 mov r2, r0
db704 push {r3, r4, r5, lr}
db706 mov.w r0, #0
db70a mov r5, r1
db70c mov r4, r0
db70e beq #0x100db734
db710 mov r1, sp
db712 strb.w r0, [sp]
db716 mov r0, r2
db718 bl #0x100dbb44
db71c cmp r0, #0
db71e bne #0x100db732
db720 cbz r5, #0x100db728
db722 cmp r5, #1
db724 bne #0x100db738
db726 movs r4, #1
db728 ldrb.w r0, [sp]
db72c mov r1, r4
db72e bl #0x101183b4
db732 pop {r3, r4, r5, pc}
db734 cmp r1, #2
db736 beq #0x100db732
db738 movs r0, #2
db73a pop {r3, r4, r5, pc}
db73c push {r1, r2, r3, r4, r5, r6, r7, lr}
db73e cmp r0, #7
db740 mov r7, r2
db742 mov r5, r3
db744 mov r6, r1
db746 mov r2, r0
db748 mov.w r0, #0
db74c beq #0x100db798
db74e mov r1, sp
db750 strb.w r0, [sp]
db754 strb.w r0, [sp, #4]
db758 strb.w r0, [sp, #8]
db75c mov r0, r2
db75e bl #0x100dbb44
db762 add r1, sp, #4
db764 mov r4, r0
db766 mov r0, r6
db768 bl #0x100dbb9e
db76c add r1, sp, #8
db76e mov r6, r0
db770 mov r0, r7
db772 bl #0x100dbb9e
db776 cmp r5, #5
db778 mov r1, r0
db77a mov.w r0, #0
db77e mov.w r3, #4
db782 bhs #0x100db78c
db784 ldr r2, [pc, #0x3d8] ; 0x1062eaf0
db786 ldrb r3, [r2, r5]
db788 cmp r3, #5
db78a bne #0x100db78e
db78c movs r0, #2
db78e orrs r4, r6
db790 orrs r4, r1
db792 orrs r4, r0
db794 beq #0x100db79a
db796 movs r0, #2
db798 pop {r1, r2, r3, r4, r5, r6, r7, pc}
db79a ldrb.w r2, [sp, #8]
db79e ldrb.w r1, [sp, #4]
db7a2 ldrb.w r0, [sp]
db7a6 bl #0x101182dc
db7aa pop {r1, r2, r3, r4, r5, r6, r7, pc}
db7ac push.w {r4, r5, r6, r7, r8, sb, sl, fp, lr}
db7b0 sub sp, #0x24
db7b2 mov r4, r0
db7b4 ldr r0, [pc, #0x3ac] ; 0xc1d4966c
db7b6 bl #0x101f3dc2
db7ba ldr r1, [pc, #0x3ac] ; 0xbdfbf6fe
db7bc mov.w sb, #1
db7c0 ldr r0, [r4, #0x10]
db7c2 mov.w r8, #0
db7c6 ldr r7, [pc, #0x3a4] ; 0xc1808a98
db7c8 add r0, r1
db7ca cmp r0, #0xe
db7cc bhs #0x100db8cc
db7ce tbb [pc, r0]
db7d2 movs r0, #7
db7d4 strh r5, [r6, r4]
db7d6 str r5, [sp, #0x19c]
db7d8 add r7, sp, #0x28c
db7da mrc2 p12, #6, apsr_nzcv, c13, c13, #7
db7de .byte 0x7d, 0xfb
db7e0 ldrb r0, [r4, #0x14]
db7e2 cmp r0, #7
db7e4 beq #0x100db804
db7e6 ldr r1, [r7, #4]
db7e8 cbnz r1, #0x100db804
db7ea add r1, sp, #4
db7ec strb.w r8, [sp, #4]
db7f0 bl #0x100dbb44
db7f4 cbnz r0, #0x100db804
db7f6 ldrb.w r0, [sp, #4]
db7fa bl #0x10118444
db7fe cbnz r0, #0x100db804
db800 str.w sb, [r7, #4]
db804 ldr r2, [r4, #0xc]
db806 cmp r2, #0
db808 beq #0x100db8cc
db80a ldr r0, [pc, #0x35c] ; 0xbdfbf6fe
db80c ldr r1, [r4, #0x18]
db80e rsbs r0, r0, #0
db810 b #0x100dba4a
db812 ldrb r0, [r4, #0x14]
db814 cmp r0, #7
db816 beq #0x100db830
db818 mov r1, sp
db81a strb.w r8, [sp]
db81e bl #0x100dbb44
db822 cbnz r0, #0x100db830
db824 ldrb.w r0, [sp]
db828 bl #0x1011846c
db82c str.w r8, [r7, #4]
db830 ldr r2, [r4, #0xc]
db832 cmp r2, #0
db834 beq #0x100db808
db836 ldr r0, [pc, #0x338] ; 0x42040903
db838 ldr r1, [r4, #0x18]
db83a b #0x100dba4a
db83c ldr r0, [r4, #0x14]
db83e movs r5, #1
db840 ldrb r1, [r0, #4]
db842 ldrb r0, [r0]
db844 strb.w r8, [sp]
db848 uxtb r6, r1
db84a ldr r1, [r7]
db84c cbnz r1, #0x100db86a
db84e mov r1, sp
db850 bl #0x100dbb44
db854 cbnz r0, #0x100db86a
db856 cbnz r6, #0x100db85a
db858 movs r5, #0
db85a ldrb.w r0, [sp]
db85e mov r1, r5
db860 bl #0x101185ba
db864 cbnz r0, #0x100db86a
db866 str.w sb, [r7]
db86a ldr r2, [r4, #0xc]
db86c cmp r2, #0
db86e beq #0x100db808
db870 ldr r0, [pc, #0x2fc] ; 0x42040903
db872 ldr r1, [r4, #0x18]
db874 adds r0, r0, #1
db876 b #0x100dba4a
db878 ldrb r0, [r4, #0x14]
db87a mov r1, sp
db87c strb.w r8, [sp]
db880 bl #0x100dbb44
db884 cbnz r0, #0x100db892
db886 ldrb.w r0, [sp]
db88a bl #0x101185d8
db88e str.w r8, [r7]
db892 ldr r2, [r4, #0xc]
db894 cmp r2, #0
db896 beq #0x100db808
db898 ldr r0, [pc, #0x2d4] ; 0x42040903
db89a ldr r1, [r4, #0x18]
db89c adds r0, r0, #2
db89e b #0x100dba4a
db8a0 ldr r0, [r4, #0x14]
db8a2 ldrb r2, [r0]
db8a4 ldrb r6, [r0, #1]
db8a6 ldrb r5, [r0, #2]
db8a8 cmp r2, #7
db8aa beq #0x100db8ee
db8ac mov r1, sp
db8ae mov r0, r2
db8b0 strb.w r8, [sp]
db8b4 strb.w r8, [sp, #4]
db8b8 strb.w r8, [sp, #8]
db8bc bl #0x100dbb44
db8c0 add r1, sp, #4
db8c2 mov r7, r0
db8c4 mov r0, r6
db8c6 bl #0x100dbb9e
db8ca b #0x100db8ce
db8cc b #0x100db9d0
db8ce add r1, sp, #8
db8d0 mov r6, r0
db8d2 mov r0, r5
db8d4 bl #0x100dbb9e
db8d8 orrs r7, r6
db8da orrs r7, r0
db8dc bne #0x100db8ee
db8de ldrb.w r2, [sp, #8]
db8e2 ldrb.w r1, [sp, #4]
db8e6 ldrb.w r0, [sp]
db8ea bl #0x1011818a
db8ee ldr r2, [r4, #0xc]
db8f0 cmp r2, #0
db8f2 beq #0x100db9d0
db8f4 ldr r0, [pc, #0x278] ; 0x42040903
db8f6 ldr r1, [r4, #0x18]
db8f8 adds r0, r0, #3
db8fa b #0x100dba4a
db8fc ldr r0, [r4, #0x14]
db8fe ldrb r3, [r0, #3]
db900 ldrb r2, [r0, #2]
db902 ldrb r1, [r0, #1]
db904 ldrb r0, [r0]
db906 bl #0x100db73c
db90a ldr r2, [r4, #0xc]
db90c cmp r2, #0
db90e beq #0x100db9d0
db910 ldr r0, [pc, #0x25c] ; 0x42040903
db912 ldr r1, [r4, #0x18]
db914 adds r0, r0, #4
db916 b #0x100dba4a
db918 ldr r0, [r4, #0x14]
db91a ldrb r1, [r0, #1]
db91c ldrb r0, [r0]
db91e bl #0x100db700
db922 ldr r2, [r4, #0xc]
db924 cmp r2, #0
db926 beq #0x100db9d0
db928 ldr r0, [pc, #0x244] ; 0x42040903
db92a ldr r1, [r4, #0x18]
db92c adds r0, r0, #5
db92e b #0x100dba4a
db930 ldr r5, [r4, #0x14]
db932 ldrb r7, [r5, #1]
db934 ldrb r6, [r5, #2]
db936 ldrb r0, [r5]
db938 strb.w r8, [sp, #4]
db93c cmp r0, #7
db93e strb.w r8, [sp]
db942 beq #0x100db974
db944 add r1, sp, #8
db946 strb.w r8, [sp, #8]
db94a bl #0x100dbb44
db94e cbnz r0, #0x100db974
db950 add r1, sp, #4
db952 mov r0, r7
db954 bl #0x100dbb84
db958 cbnz r0, #0x100db974
db95a mov r1, sp
db95c mov r0, r6
db95e bl #0x100dbb84
db962 cbnz r0, #0x100db974
db964 ldrb.w r2, [sp]
db968 ldrb.w r1, [sp, #4]
db96c ldrb.w r0, [sp, #8]
db970 bl #0x10118494
db974 ldr r2, [r5, #4]
db976 cbz r2, #0x100db980
db978 ldr r0, [pc, #0x1f4] ; 0x42040903
db97a movs r1, #0
db97c adds r0, #0xb
db97e blx r2
db980 ldr r2, [r4, #0xc]
db982 cbz r2, #0x100db9d0
db984 ldr r0, [pc, #0x1e8] ; 0x42040903
db986 ldr r1, [r4, #0x18]
db988 adds r0, r0, #6
db98a b #0x100dba4a
db98c ldr r5, [r4, #0x14]
db98e ldrb r1, [r5, #5]
db990 ldrb r6, [r5, #2]
db992 ldrb.w fp, [r5, #4]
db996 cmp r1, #2
db998 ldrb r0, [r5]
db99a ldrb.w sl, [r5, #1]
db99e ldrb r2, [r5, #3]
db9a0 str r6, [sp, #0x14]
db9a2 mov.w r6, #0
db9a6 bhs #0x100db9f4
db9a8 ldr r3, [pc, #0x1b4] ; 0x1062eaf0
db9aa subs r3, r3, #4
db9ac cmp r2, #2
db9ae ldrb.w sb, [r3, r1]
db9b2 bhs #0x100db9f4
db9b4 adds r1, r3, #2
db9b6 cmp r0, #7
db9b8 ldrb r7, [r1, r2]
db9ba beq #0x100db9f4
db9bc add r1, sp, #8
db9be strb.w r8, [sp, #8]
db9c2 bl #0x100dbb44
db9c6 b #0x100db9d2
db9c8 b #0x100dba38
db9ca b #0x100dba28
db9cc b #0x100dba1c
db9ce b #0x100dba0c
db9d0 b #0x100dba4c
db9d2 cbnz r0, #0x100db9f4
db9d4 movs.w r0, sl
db9d8 beq #0x100db9e2
db9da cmp.w sl, #1
db9de bne #0x100db9e2
db9e0 movs r6, #1
db9e2 ldrb.w r0, [sp, #8]
db9e6 strd sb, r7, [sp]
db9ea ldr r2, [sp, #0x14]
db9ec mov r3, fp
db9ee mov r1, r6
db9f0 bl #0x1011853c
db9f4 ldr r2, [r5, #8]
db9f6 cbz r2, #0x100dba00
db9f8 ldr r0, [pc, #0x174] ; 0x42040903
db9fa movs r1, #0
db9fc adds r0, #0xd
db9fe blx r2
dba00 ldr r2, [r4, #0xc]
dba02 cbz r2, #0x100dba4c
dba04 ldr r0, [pc, #0x168] ; 0x42040903
dba06 ldr r1, [r4, #0x18]
dba08 adds r0, r0, #7
dba0a b #0x100dba4a
dba0c bl #0x101185f6
dba10 ldr r2, [r4, #0xc]
dba12 cbz r2, #0x100dba4c
dba14 ldr r0, [pc, #0x158] ; 0x42040903
dba16 ldr r1, [r4, #0x18]
dba18 adds r0, #8
dba1a b #0x100dba4a
dba1c ldr r2, [r4, #0xc]
dba1e cbz r2, #0x100dba4c
dba20 ldr r0, [pc, #0x14c] ; 0x42040903
dba22 ldr r1, [r4, #0x18]
dba24 adds r0, #9
dba26 b #0x100dba4a
dba28 bl #0x101185f6
dba2c ldr r2, [r4, #0xc]
dba2e cbz r2, #0x100dba4c
dba30 ldr r0, [pc, #0x13c] ; 0x42040903
dba32 ldr r1, [r4, #0x18]
dba34 adds r0, #0xa
dba36 b #0x100dba4a
dba38 ldr r0, [r4, #0x14]
dba3a ldr r0, [r0]
dba3c bl #0x10118662
dba40 ldr r2, [r4, #0xc]
dba42 cbz r2, #0x100dba4c
dba44 ldr r0, [pc, #0x128] ; 0x42040903
dba46 ldr r1, [r4, #0x18]
dba48 adds r0, #0xc
dba4a blx r2
dba4c add sp, #0x24
dba4e ldr r0, [pc, #0x114] ; 0xc1d4966c
dba50 pop.w {r4, r5, r6, r7, r8, sb, sl, fp, lr}
dba54 b.w #0x101f3dae
dba58 mov r2, r0
dba5a ldr r0, [pc, #0x108] ; 0xc1d4966c
dba5c ldr r1, [pc, #0x114] ; 0x100db7ad
dba5e subs r0, #0x30
dba60 push {r4, lr}
dba62 bl #0x101ee9a0
dba66 pop.w {r4, lr}
dba6a ldr r0, [pc, #0xf8] ; 0xc1d4966c
dba6c adr r1, #0x108
dba6e b.w #0x101f3d24
dba72 bx lr
dba74 ldr r0, [pc, #0xec] ; 0xc1d4966c
dba76 subs r0, #0x30
dba78 b.w #0x101ee9c2
dba7c mov r1, r0
dba7e ldr r0, [pc, #0xe4] ; 0xc1d4966c
dba80 push {r4, lr}
dba82 subs r0, #0x30
dba84 bl #0x101ee9c8
dba88 movs r0, #1
dba8a pop {r4, pc}
dba8c push {r4, lr}
dba8e bl #0x10118120
dba92 bl #0x1011816c
dba96 ldr r1, [pc, #0xd4] ; 0xc1808a98
dba98 movs r0, #0
dba9a str r0, [r1, #8]
dba9c pop {r4, pc}
dba9e ldr r0, [pc, #0xc4] ; 0xc1d4966c
dbaa0 push {r4, lr}
dbaa2 bl #0x101f3dc2
dbaa6 bl #0x10118126
dbaaa bl #0x1011810e
dbaae ldr r1, [pc, #0xbc] ; 0xc1808a98
dbab0 movs r0, #1
dbab2 str r0, [r1, #8]
dbab4 ldr r0, [pc, #0xac] ; 0xc1d4966c
dbab6 bl #0x101f3dae
dbaba movs r0, #0
dbabc pop {r4, pc}
dbabe ldr r0, [pc, #0xac] ; 0xc1808a98
dbac0 ldr r0, [r0, #8]
dbac2 bx lr
dbac4 ldr r0, [pc, #0x9c] ; 0xc1d4966c
dbac6 push {r4, lr}
dbac8 bl #0x101f3dc2
dbacc bl #0x10118024
dbad0 bl #0x10118126
dbad4 bl #0x1011810e
dbad8 ldr r1, [pc, #0x90] ; 0xc1808a98
dbada movs r0, #1
dbadc str r0, [r1, #8]
dbade pop.w {r4, lr}
dbae2 ldr r0, [pc, #0x80] ; 0xc1d4966c
dbae4 b.w #0x101f3dae
dbae8 movs r1, r0
dbaea mov.w r0, #2
dbaee beq #0x100dbaf6
dbaf0 mov r0, r1
dbaf2 b.w #0x10118182
dbaf6 bx lr
dbaf8 push {r3, r4, r5, r6, r7, lr}
dbafa movs r5, #2
dbafc mov r4, r1
dbafe mov r6, r0
dbb00 ldr r0, [pc, #0x60] ; 0xc1d4966c
dbb02 bl #0x101f3dc2
dbb06 cmp r6, #7
dbb08 beq #0x100dbb3a
dbb0a movs r0, #0
dbb0c mov r1, sp
dbb0e strb.w r0, [sp]
dbb12 mov r0, r6
dbb14 bl #0x100dbb44
dbb18 mov.w r2, #0
dbb1c cmp r4, #0xc
dbb1e mov r1, r2
dbb20 bhs #0x100dbb2a
dbb22 ldr r1, [pc, #0x3c] ; 0x1062eaf0
dbb24 adds r1, #0x4f
dbb26 ldrb r1, [r1, r4]
dbb28 b #0x100dbb2c
dbb2a movs r2, #2
dbb2c orrs r0, r2
dbb2e bne #0x100dbb3a
dbb30 ldrb.w r0, [sp]
dbb34 bl #0x1011840c
dbb38 mov r5, r0
dbb3a ldr r0, [pc, #0x28] ; 0xc1d4966c
dbb3c bl #0x101f3dae
dbb40 mov r0, r5
dbb42 pop {r3, r4, r5, r6, r7, pc}
dbb44 cmp r0, #0xe
dbb46 mov r3, r0
dbb48 mov.w r0, #0
dbb4c mov r2, r0
dbb4e bhs #0x100dbb5a
dbb50 ldr r2, [pc, #0xc] ; 0x1062eaf0
dbb52 adds r2, r2, #5
dbb54 ldrb r2, [r2, r3]
dbb56 cmp r2, #0xc
dbb58 bne #0x100dbb5c
dbb5a movs r0, #2
dbb5c strb r2, [r1]
dbb5e bx lr
dbb60 .byte 0xf0, 0xea
dbb62 asrs r2, r4, #1
dbb64 str r6, [sp, #0x1b0]
dbb66 stm r1!, {r2, r4, r6, r7}
dbb68 b.w #0xffda762
dbb6c ldrh r0, [r3, #0x14]
dbb6e stm r1!, {r7}
dbb70 lsrs r3, r0, #4
dbb72 tst r4, r0
dbb74 .byte 0xad, 0xb7
dbb76 asrs r5, r1, #0x20
dbb78 strb r1, [r0, #0x15]
dbb7a strh r4, [r4, r5]
dbb7c strh r6, [r6, r5]
dbb7e adds r0, #0x65
dbb80 movs r0, r0
dbb82 movs r0, r0
dbb84 cmp r0, #0x19
dbb86 mov r3, r0
dbb88 mov.w r0, #0
dbb8c mov r2, r0
dbb8e bhs #0x100dbb98
dbb90 ldr r2, [pc, #0x28] ; 0x1062eb4b
dbb92 ldrb r2, [r2, r3]
dbb94 cmp r2, #0x19
dbb96 bne #0x100dbb9a
dbb98 movs r0, #2
dbb9a strb r2, [r1]
dbb9c bx lr
dbb9e cmp r0, #0x3c
dbba0 mov r3, r0
dbba2 mov.w r0, #0
dbba6 mov r2, r0
dbba8 bhs #0x100dbbb4
dbbaa ldr r2, [pc, #0x10] ; 0x1062eb4b
dbbac subs r2, #0x48
dbbae ldrb r2, [r2, r3]
dbbb0 cmp r2, #0x3a
dbbb2 bne #0x100dbbb6
dbbb4 movs r0, #2
dbbb6 strb r2, [r1]
dbbb8 bx lr
dbbba movs r0, r0
dbbbc adc.w r0, fp, r2, asr #5
dbbc0 push {r4, lr}
dbbc2 adr r1, #0x1a0
dbbc4 mov r4, r0
dbbc6 ldr r0, [pc, #0x1a8] ; 0xc1d496a8
dbbc8 bl #0x101730f4
dbbcc ldr r0, [pc, #0x1a0] ; 0xc1d496a8
dbbce mov r2, r4
dbbd0 ldr r1, [pc, #0x1a0] ; 0x100dd2dd
dbbd2 adds r0, #0xc
dbbd4 bl #0x101ee9a0
dbbd8 pop.w {r4, lr}
dbbdc b.w #0x100dc390
dbbe0 b.w #0x100dc394
dbbe4 ldr r0, [pc, #0x188] ; 0xc1d496a8
dbbe6 adds r0, #0xc
dbbe8 b.w #0x101ee9c2
dbbec push {r4, lr}
dbbee bl #0x100dc3ba
dbbf2 bl #0x100dbac4
dbbf6 bl #0x100db306
dbbfa pop.w {r4, lr}
dbbfe b.w #0x1008fe52
dbc02 mov r1, r0
dbc04 ldr r0, [pc, #0x168] ; 0xc1d496a8
dbc06 push {r4, lr}
dbc08 adds r0, #0xc
dbc0a bl #0x101ee9c8
dbc0e movs r0, #1
dbc10 pop {r4, pc}
dbc12 push {r4, lr}
dbc14 movs r4, #0
dbc16 bl #0x100dc3ac
dbc1a mov r0, r4
dbc1c pop {r4, pc}
dbc1e b.w #0x100dd804
dbc22 b.w #0x10090110
dbc26 ldr r0, [pc, #0x148] ; 0xc1d496a8
dbc28 movs r1, #1
dbc2a b.w #0x10173180
dbc2e push {r2, r3, r4, lr}
dbc30 cmp r0, #2
dbc32 beq #0x100dbc66
dbc34 bl #0x100dbabe
dbc38 cmp r0, #1
dbc3a bne #0x100dbc8c
dbc3c bl #0x1008ff1c
dbc40 cbz r0, #0x100dbc84
dbc42 bl #0x1008ff1c
dbc46 cmp r0, #3
dbc48 beq #0x100dbc84
dbc4a movs r0, #0
dbc4c str r0, [sp]
dbc4e ldr r0, [pc, #0x128] ; 0x100dbc27
dbc50 movs r1, #1
dbc52 str r0, [sp, #4]
dbc54 ldr r0, [pc, #0x118] ; 0xc1d496a8
dbc56 bl #0x10173186
dbc5a add r0, sp, #4
dbc5c bl #0x100dbc22
dbc60 cmp r0, #1
dbc62 beq #0x100dbc7a
dbc64 b #0x100dbc84
dbc66 bl #0x100dbabe
dbc6a cmp r0, #0
dbc6c bne #0x100dbc8c
dbc6e bl #0x100dba9e
dbc72 pop.w {r2, r3, r4, lr}
dbc76 b.w #0x100dd804
dbc7a ldr r0, [pc, #0xf4] ; 0xc1d496a8
dbc7c movs r1, #1
dbc7e mov r2, sp
dbc80 bl #0x1017320a
dbc84 pop.w {r2, r3, r4, lr}
dbc88 b.w #0x100dba8c
dbc8c pop {r2, r3, r4, pc}
dbc8e b.w #0x100dd7ba
dbc92 b.w #0x100dd7be
dbc96 push {r4, lr}
dbc98 movs r4, #0
dbc9a bl #0x100dd78a
dbc9e mov r0, r4
dbca0 pop {r4, pc}
dbca2 b.w #0x100dd7b4
dbca6 push {r4, lr}
dbca8 mov r4, r0
dbcaa bl #0x100dc650
dbcae strb r0, [r4]
dbcb0 movs r0, #0
dbcb2 pop {r4, pc}
dbcb4 b.w #0x100dc348
dbcb8 b.w #0x100dc3ae
dbcbc movs r0, r1
dbcbe beq #0x100dbcc4
dbcc0 b.w #0x1017235a
dbcc4 bx lr
dbcc6 movs r1, #0
dbcc8 movs r0, #0x1c
dbcca push {r4, lr}
dbccc bl #0x10172348
dbcd0 cmp r0, #0
dbcd2 beq #0x100dbce8
dbcd4 ldr r2, [pc, #0xa8] ; 0x100dbcbd
dbcd6 ldr r1, [pc, #0xa4] ; 0x42040124
dbcd8 str r2, [r0, #0xc]
dbcda movs r2, #0
dbcdc str r1, [r0, #0x10]
dbcde strd r2, r0, [r0, #0x14]
dbce2 pop.w {r4, lr}
dbce6 b #0x100dbc02
dbce8 pop {r4, pc}
dbcea movs r1, #0
dbcec movs r0, #0x1c
dbcee push {r4, lr}
dbcf0 bl #0x10172348
dbcf4 cmp r0, #0
dbcf6 beq #0x100dbd0e
dbcf8 ldr r1, [pc, #0x80] ; 0x42040124
dbcfa ldr r2, [pc, #0x84] ; 0x100dbcbd
dbcfc adds r1, r1, #1
dbcfe str r2, [r0, #0xc]
dbd00 movs r2, #0
dbd02 str r1, [r0, #0x10]
dbd04 strd r2, r0, [r0, #0x14]
dbd08 pop.w {r4, lr}
dbd0c b #0x100dbc02
dbd0e pop {r4, pc}
dbd10 ldr r1, [pc, #0x70] ; 0xc1808b14
dbd12 str r0, [r1]
dbd14 bx lr
dbd16 ldr r0, [pc, #0x6c] ; 0xc1808b14
dbd18 ldr r0, [r0]
dbd1a bx lr
dbd1c b.w #0x100900c0
dbd20 b.w #0x100900ea
dbd24 b.w #0x1008ff1c
dbd28 push.w {r4, r5, r6, r7, r8, lr}
dbd2c mov r7, r2
dbd2e mov r4, r1
dbd30 mov r5, r0
dbd32 bl #0x100dc70e
dbd36 mov r6, r0
dbd38 mov r0, r5
dbd3a bl #0x100dc6f6
dbd3e mov r5, r0
dbd40 mov r0, r4
dbd42 bl #0x100dc67c
dbd46 mov r4, r0
dbd48 mov r0, r7
dbd4a bl #0x100dc658
dbd4e mov r3, r0
dbd50 mov r2, r4
dbd52 mov r1, r5
dbd54 mov r0, r6
dbd56 pop.w {r4, r5, r6, r7, r8, lr}
dbd5a b.w #0x100dd7c2
dbd5e b.w #0x100dd7fe
dbd62 movs r0, r0
dbd64 strb r1, [r0, #0x15]
dbd66 strh r4, [r4, r5]
dbd68 cmp r6, lr
dbd6a adds r3, #0x76
dbd6c movs r0, r0
dbd6e movs r0, r0
dbd70 str r6, [sp, #0x2a0]
dbd72 stm r1!, {r2, r4, r6, r7}
dbd74 bhs #0x100dbd32
dbd76 asrs r5, r1, #0x20
dbd78 pop {r0, r1, r2, r5}
dbd7a asrs r5, r1, #0x20
dbd7c lsls r4, r4, #4
dbd7e tst r4, r0
dbd80 pop {r0, r2, r3, r4, r5, r7}
dbd82 asrs r5, r1, #0x20
dbd84 ldrh r4, [r2, #0x18]
dbd86 stm r1!, {r7}
dbd88 ldr r0, [pc, #0x3e0] ; 0xc1d496e4
dbd8a movs r1, #1
dbd8c b.w #0x10173180
dbd90 ldr r0, [pc, #0x3d8] ; 0xc1d496e4
dbd92 adr r1, #0x3dc
dbd94 b.w #0x101730f4
dbd98 ldr r2, [pc, #0x3e0] ; 0xc1808b18
dbd9a cmp r0, #8
dbd9c bhs #0x100dbdc8
dbd9e tbb [pc, r0]
dbda2 lsls r4, r0, #0x18
dbda4 lsrs r0, r1, #8
dbda6 lsrs r4, r1, #0x18
dbda8 asrs r0, r2, #8
dbdaa str r1, [r2, #0xc]
dbdac b #0x100dbdc8
dbdae str r1, [r2, #4]
dbdb0 b #0x100dbdc8
dbdb2 str r1, [r2, #8]
dbdb4 b #0x100dbdc8
dbdb6 str r1, [r2, #0x10]
dbdb8 b #0x100dbdc8
dbdba str r1, [r2, #0x14]
dbdbc b #0x100dbdc8
dbdbe str r1, [r2, #0x18]
dbdc0 b #0x100dbdc8
dbdc2 str r1, [r2, #0x1c]
dbdc4 b #0x100dbdc8
dbdc6 str r1, [r2, #0x20]
dbdc8 movs r0, #0
dbdca bx lr
dbdcc push {lr}
dbdce sub sp, #0x24
dbdd0 ldr r2, [pc, #0x3ac] ; 0x42040902
dbdd2 movs r1, #0
dbdd4 str r1, [sp]
dbdd6 strd r2, r0, [sp, #0x14]
dbdda subw r0, pc, #0x53
dbdde str r0, [sp, #0x10]
dbde0 movs r1, #1
dbde2 ldr r0, [pc, #0x388] ; 0xc1d496e4
dbde4 bl #0x10173186
dbde8 add r0, sp, #4
dbdea bl #0x100dba7c
dbdee ldr r0, [pc, #0x37c] ; 0xc1d496e4
dbdf0 movs r1, #1
dbdf2 mov r2, sp
dbdf4 bl #0x1017320a
dbdf8 movs r0, #0
dbdfa add sp, #0x24
dbdfc pop {pc}
dbdfe push {r4, r5, r6, r7, lr}
dbe00 sub sp, #0x24
dbe02 ldr r4, [pc, #0x368] ; 0xc1d496e4
dbe04 mov.w ip, #0
dbe08 ldr r5, [pc, #0x370] ; 0xc1808b18
dbe0a adds r4, #0xc
dbe0c ldrd r6, r7, [sp, #0x38]
dbe10 str.w ip, [sp, #0x1c]
dbe14 stm.w r4, {r0, r1, r2, r3, r6, r7}
dbe18 cbz r0, #0x100dbe4c
dbe1a ldr r0, [r5, #8]
dbe1c str r0, [r4, #0x18]
dbe1e ldr r0, [r5, #0x18]
dbe20 str r0, [r4, #0x1c]
dbe22 ldr r0, [pc, #0x360] ; 0x42040702
dbe24 strd r0, r4, [sp, #0x10]
dbe28 subw r0, pc, #0xa3
dbe2c str r0, [sp, #0xc]
dbe2e movs r1, #1
dbe30 ldr r0, [pc, #0x338] ; 0xc1d496e4
dbe32 bl #0x10173186
dbe36 mov r0, sp
dbe38 bl #0x100daeba
dbe3c ldr r0, [pc, #0x32c] ; 0xc1d496e4
dbe3e movs r1, #1
dbe40 add r2, sp, #0x1c
dbe42 bl #0x1017320a
dbe46 movs r0, #0
dbe48 add sp, #0x24
dbe4a pop {r4, r5, r6, r7, pc}
dbe4c ldr r0, [r5, #4]
dbe4e str r0, [r4, #0x18]
dbe50 ldr r0, [r5, #0x14]
dbe52 b #0x100dbe20
dbe54 push {r4, r5, r6, r7, lr}
dbe56 sub sp, #0x24
dbe58 mov.w lr, #0
dbe5c add r4, sp, #0x38
dbe5e ldr.w ip, [pc, #0x324] ; 0x42040702
dbe62 add.w ip, ip, #6
dbe66 ldm.w r4, {r5, r6, r7}
dbe6a ldr r4, [pc, #0x300] ; 0xc1d496e4
dbe6c str.w lr, [sp, #0x1c]
dbe70 adds r4, #0x2c
dbe72 stm.w r4, {r0, r1, r2, r3, r5, r6, r7}
dbe76 subw r0, pc, #0xef
dbe7a str r4, [sp, #0x14]
dbe7c movs r1, #1
dbe7e strd r0, ip, [sp, #0xc]
dbe82 ldr r0, [pc, #0x2e8] ; 0xc1d496e4
dbe84 bl #0x10173186
dbe88 mov r0, sp
dbe8a bl #0x100daeba
dbe8e ldr r0, [pc, #0x2dc] ; 0xc1d496e4
dbe90 movs r1, #1
dbe92 add r2, sp, #0x1c
dbe94 bl #0x1017320a
dbe98 movs r0, #0
dbe9a b #0x100dbe48
dbe9c push {lr}
dbe9e ldr r2, [pc, #0x2e0] ; 0x42040902
dbea0 sub sp, #0x24
dbea2 adds r2, r2, #1
dbea4 movs r1, #0
dbea6 str r1, [sp]
dbea8 strd r2, r0, [sp, #0x14]
dbeac subw r0, pc, #0x127
dbeb0 str r0, [sp, #0x10]
dbeb2 movs r1, #1
dbeb4 ldr r0, [pc, #0x2b4] ; 0xc1d496e4
dbeb6 bl #0x10173186
dbeba add r0, sp, #4
dbebc bl #0x100dba7c
dbec0 ldr r0, [pc, #0x2a8] ; 0xc1d496e4
dbec2 movs r1, #1
dbec4 mov r2, sp
dbec6 bl #0x1017320a
dbeca movs r0, #0
dbecc b #0x100dbdfa
dbece push {lr}
dbed0 ldr r2, [pc, #0x2b0] ; 0x42040702
dbed2 sub sp, #0x24
dbed4 adds r2, r2, #1
dbed6 movs r1, #0
dbed8 str r1, [sp]
dbeda strd r2, r0, [sp, #0x14]
dbede subw r0, pc, #0x157
dbee2 str r0, [sp, #0x10]
dbee4 movs r1, #1
dbee6 ldr r0, [pc, #0x284] ; 0xc1d496e4
dbee8 bl #0x10173186
dbeec add r0, sp, #4
dbeee bl #0x100daeba
dbef2 ldr r0, [pc, #0x278] ; 0xc1d496e4
dbef4 movs r1, #1
dbef6 mov r2, sp
dbef8 bl #0x1017320a
dbefc movs r0, #0
dbefe b #0x100dbdfa
dbf00 push {lr}
dbf02 sub sp, #0x24
dbf04 ldr r2, [pc, #0x278] ; 0x42040902
dbf06 movs r1, #0
dbf08 str r1, [sp]
dbf0a strd r2, r0, [sp, #0x14]
dbf0e subw r0, pc, #0x187
dbf12 str r0, [sp, #0x10]
dbf14 movs r1, #1
dbf16 ldr r0, [pc, #0x254] ; 0xc1d496e4
dbf18 bl #0x10173186
dbf1c add r0, sp, #4
dbf1e bl #0x100dba7c
dbf22 ldr r0, [pc, #0x248] ; 0xc1d496e4
dbf24 movs r1, #1
dbf26 mov r2, sp
dbf28 bl #0x1017320a
dbf2c movs r0, #0
dbf2e b #0x100dbdfa
dbf30 push {lr}
dbf32 ldr r2, [pc, #0x24c] ; 0x42040902
dbf34 sub sp, #0x24
dbf36 adds r2, r2, #1
dbf38 movs r1, #0
dbf3a str r1, [sp]
dbf3c strd r2, r0, [sp, #0x14]
dbf40 subw r0, pc, #0x1bb
dbf44 str r0, [sp, #0x10]
dbf46 movs r1, #1
dbf48 ldr r0, [pc, #0x220] ; 0xc1d496e4
dbf4a bl #0x10173186
dbf4e add r0, sp, #4
dbf50 bl #0x100dba7c
dbf54 ldr r0, [pc, #0x214] ; 0xc1d496e4
dbf56 movs r1, #1
dbf58 mov r2, sp
dbf5a bl #0x1017320a
dbf5e movs r0, #0
dbf60 b #0x100dbdfa
dbf62 push {lr}
dbf64 ldr r2, [pc, #0x21c] ; 0x42040702
dbf66 sub sp, #0x24
dbf68 adds r2, r2, #4
dbf6a movs r1, #0
dbf6c str r1, [sp]
dbf6e strd r2, r0, [sp, #0x14]
dbf72 subw r0, pc, #0x1eb
dbf76 str r0, [sp, #0x10]
dbf78 movs r1, #1
dbf7a ldr r0, [pc, #0x1f0] ; 0xc1d496e4
dbf7c bl #0x10173186
dbf80 add r0, sp, #4
dbf82 bl #0x100daeba
dbf86 ldr r0, [pc, #0x1e4] ; 0xc1d496e4
dbf88 movs r1, #1
dbf8a mov r2, sp
dbf8c bl #0x1017320a
dbf90 movs r0, #0
dbf92 b #0x100dbdfa
dbf94 push {lr}
dbf96 ldr r2, [pc, #0x1ec] ; 0x42040702
dbf98 sub sp, #0x24
dbf9a adds r2, r2, #5
dbf9c movs r1, #0
dbf9e str r1, [sp]
dbfa0 strd r2, r0, [sp, #0x14]
dbfa4 subw r0, pc, #0x21f
dbfa8 str r0, [sp, #0x10]
dbfaa movs r1, #1
dbfac ldr r0, [pc, #0x1bc] ; 0xc1d496e4
dbfae bl #0x10173186
dbfb2 add r0, sp, #4
dbfb4 bl #0x100daeba
dbfb8 ldr r0, [pc, #0x1b0] ; 0xc1d496e4
dbfba movs r1, #1
dbfbc mov r2, sp
dbfbe bl #0x1017320a
dbfc2 movs r0, #0
dbfc4 b #0x100dbdfa
dbfc6 ldr r2, [pc, #0x1a4] ; 0xc1d496e4
dbfc8 push {r4, lr}
dbfca ldr r3, [pc, #0x1b4] ; 0x42040902
dbfcc sub sp, #0x20
dbfce adds r2, #0x48
dbfd0 adds r3, r3, #2
dbfd2 movs r4, #0
dbfd4 str r4, [sp, #0x1c]
dbfd6 strb r0, [r2]
dbfd8 str r1, [r2, #4]
dbfda subw r0, pc, #0x253
dbfde str r2, [sp, #0x14]
dbfe0 movs r1, #1
dbfe2 strd r0, r3, [sp, #0xc]
dbfe6 ldr r0, [pc, #0x184] ; 0xc1d496e4
dbfe8 bl #0x10173186
dbfec mov r0, sp
dbfee bl #0x100dba7c
dbff2 ldr r0, [pc, #0x178] ; 0xc1d496e4
dbff4 movs r1, #1
dbff6 add r2, sp, #0x1c
dbff8 bl #0x1017320a
dbffc add sp, #0x20
dbffe movs r0, #0
dc000 pop {r4, pc}
dc002 push {r4, r5, r6, r7, lr}
dc004 ldr r4, [pc, #0x164] ; 0xc1d496e4
dc006 sub sp, #0x24
dc008 ldr r6, [pc, #0x178] ; 0x42040702
dc00a adds r4, #0x58
dc00c ldr r5, [pc, #0x16c] ; 0xc1808b18
dc00e adds r6, r6, #2
dc010 movs r7, #0
dc012 str r7, [sp, #0x1c]
dc014 str r1, [r4, #0xc]
dc016 stm.w r4, {r0, r2, r3}
dc01a ldr r0, [r5, #0xc]
dc01c str r0, [r4, #0x10]
dc01e ldr r0, [r5, #0x10]
dc020 str r0, [r4, #0x14]
dc022 ldr r0, [r5, #0x1c]
dc024 str r0, [r4, #0x18]
dc026 ldr r0, [r5, #0x20]
dc028 str r0, [r4, #0x1c]
dc02a subw r0, pc, #0x2a3
dc02e str r4, [sp, #0x14]
dc030 movs r1, #1
dc032 strd r0, r6, [sp, #0xc]
dc036 ldr r0, [pc, #0x134] ; 0xc1d496e4
dc038 bl #0x10173186
dc03c mov r0, sp
dc03e bl #0x100daeba
dc042 ldr r0, [pc, #0x128] ; 0xc1d496e4
dc044 movs r1, #1
dc046 add r2, sp, #0x1c
dc048 bl #0x1017320a
dc04c movs r0, #0
dc04e b #0x100dbe48
dc050 push {r4, r5, lr}
dc052 ldr r4, [pc, #0x130] ; 0x42040702
dc054 sub sp, #0x34
dc056 add.w ip, sp, #0x1c
dc05a adds r4, r4, #7
dc05c movs r5, #0
dc05e stm.w ip, {r0, r1, r2, r3, r5}
dc062 add r0, sp, #0x1c
dc064 strd r4, r0, [sp, #0x10]
dc068 subw r0, pc, #0x2e3
dc06c str r0, [sp, #0xc]
dc06e movs r1, #1
dc070 ldr r0, [pc, #0xf8] ; 0xc1d496e4
dc072 bl #0x10173186
dc076 mov r0, sp
dc078 bl #0x100daeba
dc07c ldr r0, [pc, #0xec] ; 0xc1d496e4
dc07e movs r1, #1
dc080 add r2, sp, #0x2c
dc082 bl #0x1017320a
dc086 add sp, #0x34
dc088 movs r0, #0
dc08a pop {r4, r5, pc}
dc08c push {lr}
dc08e ldr r2, [pc, #0xf0] ; 0x42040902
dc090 sub sp, #0x24
dc092 adds r2, r2, #3
dc094 movs r1, #0
dc096 str r1, [sp]
dc098 strd r2, r0, [sp, #0x14]
dc09c subw r0, pc, #0x317
dc0a0 str r0, [sp, #0x10]
dc0a2 movs r1, #1
dc0a4 ldr r0, [pc, #0xc4] ; 0xc1d496e4
dc0a6 bl #0x10173186
dc0aa add r0, sp, #4
dc0ac bl #0x100dba7c
dc0b0 ldr r0, [pc, #0xb8] ; 0xc1d496e4
dc0b2 movs r1, #1
dc0b4 mov r2, sp
dc0b6 bl #0x1017320a
dc0ba movs r0, #0
dc0bc b #0x100dbdfa
dc0be push {lr}
dc0c0 sub sp, #0x24
dc0c2 ldr r0, [pc, #0xc0] ; 0x42040702
dc0c4 movs r1, #0
dc0c6 adds r0, r0, #3
dc0c8 str r1, [sp]
dc0ca strd r0, r1, [sp, #0x14]
dc0ce subw r0, pc, #0x347
dc0d2 str r0, [sp, #0x10]
dc0d4 movs r1, #1
dc0d6 ldr r0, [pc, #0x94] ; 0xc1d496e4
dc0d8 bl #0x10173186
dc0dc add r0, sp, #4
dc0de bl #0x100daeba
dc0e2 ldr r0, [pc, #0x88] ; 0xc1d496e4
dc0e4 movs r1, #1
dc0e6 mov r2, sp
dc0e8 bl #0x1017320a
dc0ec movs r0, #0
dc0ee b #0x100dbdfa
dc0f0 push {r4, r5, lr}
dc0f2 ldr r3, [pc, #0x88] ; 0xc1808b18
dc0f4 sub sp, #0x24
dc0f6 ldr r4, [pc, #0x88] ; 0x42040902
dc0f8 adds r3, #0x24
dc0fa adds r4, r4, #4
dc0fc movs r5, #0
dc0fe str r5, [sp, #0x1c]
dc100 strb r0, [r3]
dc102 strb r1, [r3, #1]
dc104 strb r2, [r3, #2]
dc106 subw r0, pc, #0x37f
dc10a str r3, [sp, #0x14]
dc10c movs r1, #1
dc10e strd r0, r4, [sp, #0xc]
dc112 ldr r0, [pc, #0x58] ; 0xc1d496e4
dc114 bl #0x10173186
dc118 mov r0, sp
dc11a bl #0x100dba7c
dc11e ldr r0, [pc, #0x4c] ; 0xc1d496e4
dc120 movs r1, #1
dc122 add r2, sp, #0x1c
dc124 bl #0x1017320a
dc128 add sp, #0x24
dc12a movs r0, #0
dc12c pop {r4, r5, pc}
dc12e push {r4, r5, r6, lr}
dc130 ldr r4, [pc, #0x48] ; 0xc1808b18
dc132 sub sp, #0x20
dc134 ldr r5, [pc, #0x48] ; 0x42040902
dc136 adds r5, r5, #5
dc138 movs r6, #0
dc13a str r6, [sp, #0x1c]
dc13c strb r0, [r4]
dc13e strb r1, [r4, #1]
dc140 strb r2, [r4, #2]
dc142 strb r3, [r4, #3]
dc144 subw r0, pc, #0x3bf
dc148 str r4, [sp, #0x14]
dc14a movs r1, #1
dc14c strd r0, r5, [sp, #0xc]
dc150 ldr r0, [pc, #0x18] ; 0xc1d496e4
dc152 bl #0x10173186
dc156 mov r0, sp
dc158 bl #0x100dba7c
dc15c ldr r0, [pc, #0xc] ; 0xc1d496e4
dc15e movs r1, #1
dc160 add r2, sp, #0x1c
dc162 bl #0x1017320a
dc166 add sp, #0x20
dc168 movs r0, #0
dc16a pop {r4, r5, r6, pc}
dc16c str r6, [sp, #0x390]
dc16e stm r1!, {r2, r4, r6, r7}
dc170 strb r1, [r0, #0x15]
dc172 strh r4, [r4, r5]
dc174 cmp r6, lr
dc176 adds r0, #0x76
dc178 movs r0, r0
dc17a movs r0, r0
dc17c ldrh r0, [r3, #0x18]
dc17e stm r1!, {r7}
dc180 lsrs r2, r0, #4
dc182 tst r4, r0
dc184 lsls r2, r0, #0x1c
dc186 tst r4, r0
dc188 push {lr}
dc18a sub sp, #0x2c
dc18c ldr r2, [pc, #0x1ac] ; 0x42040908
dc18e movs r3, #0
dc190 str r3, [sp, #0x28]
dc192 strb.w r0, [sp]
dc196 mov r0, sp
dc198 strb.w r1, [sp, #1]
dc19c strd r2, r0, [sp, #0x1c]
dc1a0 subw r0, pc, #0x41b
dc1a4 str r0, [sp, #0x18]
dc1a6 movs r1, #1
dc1a8 ldr r0, [pc, #0x194] ; 0xc1d496e4
dc1aa bl #0x10173186
dc1ae add r0, sp, #0xc
dc1b0 bl #0x100dba7c
dc1b4 ldr r0, [pc, #0x188] ; 0xc1d496e4
dc1b6 movs r1, #1
dc1b8 add r2, sp, #0x28
dc1ba bl #0x1017320a
dc1be add sp, #0x2c
dc1c0 movs r0, #0
dc1c2 pop {pc}
dc1c4 push {r4, lr}
dc1c6 sub sp, #0x28
dc1c8 ldr r3, [pc, #0x170] ; 0x42040908
dc1ca adds r3, r3, #1
dc1cc strb.w r0, [sp, #0x1c]
dc1d0 movs r4, #0
dc1d2 ldr r0, [pc, #0x170] ; 0xc1808b18
dc1d4 strb.w r1, [sp, #0x1d]
dc1d8 str r4, [sp, #0x24]
dc1da strb.w r2, [sp, #0x1e]
dc1de ldr r0, [r0, #0x20]
dc1e0 str r0, [sp, #0x20]
dc1e2 add r0, sp, #0x1c
dc1e4 strd r3, r0, [sp, #0x10]
dc1e8 subw r0, pc, #0x463
dc1ec str r0, [sp, #0xc]
dc1ee movs r1, #1
dc1f0 ldr r0, [pc, #0x14c] ; 0xc1d496e4
dc1f2 bl #0x10173186
dc1f6 mov r0, sp
dc1f8 bl #0x100dba7c
dc1fc ldr r0, [pc, #0x140] ; 0xc1d496e4
dc1fe movs r1, #1
dc200 add r2, sp, #0x24
dc202 bl #0x1017320a
dc206 add sp, #0x28
dc208 movs r0, #0
dc20a pop {r4, pc}
dc20c push {r4, r5, r6, r7, lr}
dc20e sub sp, #0x2c
dc210 add r4, sp, #0x40
dc212 ldm.w r4, {r5, r6, r7}
dc216 movs r4, #0
dc218 str r4, [sp, #0x28]
dc21a strb.w r0, [sp]
dc21e cmp r7, #1
dc220 strb.w r1, [sp, #1]
dc224 strb.w r2, [sp, #2]
dc228 strb.w r3, [sp, #4]
dc22c strb.w r6, [sp, #3]
dc230 strb.w r5, [sp, #5]
dc234 beq #0x100dc266
dc236 str r4, [sp, #8]
dc238 ldr r0, [pc, #0x100] ; 0x42040908
dc23a str.w sp, [sp, #0x20]
dc23e adds r0, r0, #2
dc240 str r0, [sp, #0x1c]
dc242 subw r0, pc, #0x4bb
dc246 str r0, [sp, #0x18]
dc248 movs r1, #1
dc24a ldr r0, [pc, #0xf4] ; 0xc1d496e4
dc24c bl #0x10173186
dc250 add r0, sp, #0xc
dc252 bl #0x100dba7c
dc256 ldr r0, [pc, #0xe8] ; 0xc1d496e4
dc258 movs r1, #1
dc25a add r2, sp, #0x28
dc25c bl #0x1017320a
dc260 add sp, #0x2c
dc262 movs r0, #0
dc264 pop {r4, r5, r6, r7, pc}
dc266 ldr r0, [pc, #0xdc] ; 0xc1808b18
dc268 ldr r0, [r0, #0x20]
dc26a str r0, [sp, #8]
dc26c b #0x100dc238
dc26e push {lr}
dc270 sub sp, #0x24
dc272 ldr r0, [pc, #0xc8] ; 0x42040908
dc274 movs r1, #0
dc276 adds r0, r0, #3
dc278 str r1, [sp]
dc27a strd r0, r1, [sp, #0x14]
dc27e subw r0, pc, #0x4f7
dc282 str r0, [sp, #0x10]
dc284 movs r1, #1
dc286 ldr r0, [pc, #0xb8] ; 0xc1d496e4
dc288 bl #0x10173186
dc28c add r0, sp, #4
dc28e bl #0x100dba7c
dc292 ldr r0, [pc, #0xac] ; 0xc1d496e4
dc294 movs r1, #1
dc296 mov r2, sp
dc298 bl #0x1017320a
dc29c movs r0, #0
dc29e b #0x100dbdfa
dc2a0 push {lr}
dc2a2 sub sp, #0x24
dc2a4 ldr r0, [pc, #0x94] ; 0x42040908
dc2a6 movs r1, #0
dc2a8 adds r0, r0, #4
dc2aa str r1, [sp]
dc2ac strd r0, r1, [sp, #0x14]
dc2b0 subw r0, pc, #0x52b
dc2b4 str r0, [sp, #0x10]
dc2b6 movs r1, #1
dc2b8 ldr r0, [pc, #0x84] ; 0xc1d496e4
dc2ba bl #0x10173186
dc2be add r0, sp, #4
dc2c0 bl #0x100dba7c
dc2c4 ldr r0, [pc, #0x78] ; 0xc1d496e4
dc2c6 movs r1, #1
dc2c8 mov r2, sp
dc2ca bl #0x1017320a
dc2ce movs r0, #0
dc2d0 b #0x100dbdfa
dc2d2 push {lr}
dc2d4 sub sp, #0x24
dc2d6 ldr r0, [pc, #0x64] ; 0x42040908
dc2d8 movs r1, #0
dc2da adds r0, r0, #5
dc2dc str r1, [sp]
dc2de strd r0, r1, [sp, #0x14]
dc2e2 subw r0, pc, #0x55b
dc2e6 str r0, [sp, #0x10]
dc2e8 movs r1, #1
dc2ea ldr r0, [pc, #0x54] ; 0xc1d496e4
dc2ec bl #0x10173186
dc2f0 add r0, sp, #4
dc2f2 bl #0x100dba7c
dc2f6 ldr r0, [pc, #0x48] ; 0xc1d496e4
dc2f8 movs r1, #1
dc2fa mov r2, sp
dc2fc bl #0x1017320a
dc300 movs r0, #0
dc302 b #0x100dbdfa
dc304 push {lr}
dc306 sub sp, #0x24
dc308 ldr r1, [pc, #0x30] ; 0x42040908
dc30a adds r1, r1, #7
dc30c str r0, [sp]
dc30e mov r0, sp
dc310 movs r2, #0
dc312 str r2, [sp, #0x20]
dc314 strd r1, r0, [sp, #0x14]
dc318 subw r0, pc, #0x593
dc31c str r0, [sp, #0x10]
dc31e movs r1, #1
dc320 ldr r0, [pc, #0x1c] ; 0xc1d496e4
dc322 bl #0x10173186
dc326 add r0, sp, #4
dc328 bl #0x100dba7c
dc32c ldr r0, [pc, #0x10] ; 0xc1d496e4
dc32e movs r1, #1
dc330 add r2, sp, #0x20
dc332 bl #0x1017320a
dc336 movs r0, #0
dc338 b #0x100dbdfa
dc33a movs r0, r0
dc33c lsrs r0, r1, #4
dc33e tst r4, r0
dc340 str r6, [sp, #0x390]
dc342 stm r1!, {r2, r4, r6, r7}
dc344 ldrh r0, [r3, #0x18]
dc346 stm r1!, {r7}
dc348 push {r4, lr}
dc34a ldr r4, [r0, #8]
dc34c movs r0, #0
dc34e b #0x100dc352
dc350 adds r0, r0, #1
dc352 cmp r0, r1
dc354 blo #0x100dc350
dc356 cmp r4, #0
dc358 beq #0x100dc38e
dc35a ldr r1, [pc, #0x3fc] ; 0xc1808ba0
dc35c movs r2, #0x10
dc35e mov r0, r4
dc360 bl #0x101ee928
dc364 movw r0, #0x992a
dc368 ldr r1, [pc, #0x3f0] ; 0x1063300e
dc36a movs r2, #0xdc
dc36c add r0, r4
dc36e blx #0x1017306c
dc372 add.w r0, r4, #0x40
dc376 bl #0x100dbae8
dc37a ldrb.w r0, [r4, #0x40]
dc37e bl #0x100dbd10
dc382 ldr r1, [pc, #0x3d4] ; 0xc1808ba0
dc384 movw r0, #0x5acb
dc388 add r0, r4
dc38a subs r1, #0x5c
dc38c str r0, [r1, #0x50]
dc38e pop {r4, pc}
dc390 b.w #0x100dbd90
dc394 ldr r0, [pc, #0x3c0] ; 0xc1808ba0
dc396 movs r1, #5
dc398 movs r2, #0
dc39a subs r0, #0x5c
dc39c strb r1, [r0, #9]
dc39e strb r1, [r0, #0xb]
dc3a0 movs r1, #1
dc3a2 str r2, [r0, #0x20]
dc3a4 str r2, [r0, #0x24]
dc3a6 strb r1, [r0, #0xd]
dc3a8 strb r1, [r0, #0xe]
dc3aa bx lr
dc3ac bx lr
dc3ae mov r1, r0
dc3b0 ldr r0, [pc, #0x3a4] ; 0xc1808ba0
dc3b2 movs r2, #3
dc3b4 subs r0, #0x4b
dc3b6 b.w #0x10173068
dc3ba push {r3, r4, r5, lr}
dc3bc movs r0, #0x4e
dc3be bl #0x1018bf62
dc3c2 bl #0x101bbfb4
dc3c6 movs r1, #1
dc3c8 mov r4, r0
dc3ca bl #0x101af110
dc3ce movs r1, #1
dc3d0 mov r0, r4
dc3d2 bl #0x101af144
dc3d6 movs r1, #0
dc3d8 mov r0, r4
dc3da bl #0x101af0d4
dc3de movs r0, #0xe8
dc3e0 bl #0x101bbfb4
dc3e4 movs r1, #0x14
dc3e6 mov r4, r0
dc3e8 bl #0x101d9288
dc3ec movs r1, #0x15
dc3ee mov r0, r4
dc3f0 bl #0x101d9288
dc3f4 movs r1, #3
dc3f6 mov r0, r4
dc3f8 bl #0x101d94f8
dc3fc movs r1, #0
dc3fe mov r0, r4
dc400 bl #0x101d9304
dc404 movs r1, #3
dc406 mov r0, r4
dc408 bl #0x101d9444
dc40c movs r1, #4
dc40e mov r0, r4
dc410 bl #0x101d91e4
dc414 bic r0, r0, #0xf000000
dc418 orr r2, r0, #0xa000000
dc41c mov r0, r4
dc41e movs r1, #4
dc420 bl #0x101d91da
dc424 movs r1, #0x14
dc426 mov r0, r4
dc428 bl #0x101d9250
dc42c movs r1, #0x15
dc42e mov r0, r4
dc430 bl #0x101d9250
dc434 movs r0, #3
dc436 strb.w r0, [sp]
dc43a movs r1, #0
dc43c strb.w r1, [sp, #1]
dc440 strb.w r0, [sp, #2]
dc444 movw r0, #0x108
dc448 bl #0x101bbfb4
dc44c mov r1, sp
dc44e bl #0x100d7d44
dc452 ldr r0, [pc, #0x304] ; 0xc1808ba0
dc454 ldr r2, [pc, #0x308] ; 0x10633200
dc456 subs r0, #0x4b
dc458 ldrb r1, [r0]
dc45a ldrb r1, [r2, r1]
dc45c sub.w r2, r2, #0x1fa
dc460 strb.w r1, [sp]
dc464 ldrb r1, [r0, #1]
dc466 ldrb r1, [r2, r1]
dc468 strb.w r1, [sp, #1]
dc46c subs r1, r2, #4
dc46e ldrb r0, [r0, #2]
dc470 ldrb r0, [r1, r0]
dc472 strb.w r0, [sp, #2]
dc476 movw r0, #0x109
dc47a bl #0x101bbfb4
dc47e mov r1, sp
dc480 bl #0x100d7d44
dc484 pop {r3, r4, r5, pc}
dc486 bx lr
dc488 movs r1, #0
dc48a movs r0, #0x1c
dc48c push {r4, lr}
dc48e bl #0x10172348
dc492 cmp r0, #0
dc494 beq #0x100dc4aa
dc496 ldr r2, [pc, #0x2cc] ; 0x42040114
dc498 movs r1, #0
dc49a str r2, [r0, #0x10]
dc49c ldr r2, [pc, #0x2c8] ; 0x100dc487
dc49e str r2, [r0, #0xc]
dc4a0 str r1, [r0, #0x14]
dc4a2 pop.w {r4, lr}
dc4a6 b.w #0x100dbc02
dc4aa pop {r4, pc}
dc4ac push.w {r4, r5, r6, r7, r8, lr}
dc4b0 mov r5, r2
dc4b2 mov r6, r1
dc4b4 movs r1, #0
dc4b6 mov r7, r0
dc4b8 movs r0, #0x1c
dc4ba bl #0x10172348
dc4be ldr r4, [pc, #0x298] ; 0xc1808ba0
dc4c0 subs r4, #0x5c
dc4c2 cmp r0, #0
dc4c4 str r0, [r4, #0x18]
dc4c6 beq #0x100dc4fc
dc4c8 movs r1, #0
dc4ca movs r0, #0xc
dc4cc bl #0x10172348
dc4d0 str r0, [r4, #0x1c]
dc4d2 cbz r0, #0x100dc4f2
dc4d4 str r7, [r0]
dc4d6 strd r6, r5, [r0, #4]
dc4da ldr r1, [r4, #0x18]
dc4dc ldr r2, [pc, #0x284] ; 0x42040114
dc4de subs r2, r2, #4
dc4e0 strd r2, r0, [r1, #0x10]
dc4e4 ldr r0, [pc, #0x280] ; 0x100dc487
dc4e6 str r0, [r1, #0xc]
dc4e8 mov r0, r1
dc4ea pop.w {r4, r5, r6, r7, r8, lr}
dc4ee b.w #0x100dbc02
dc4f2 ldr r0, [r4, #0x18]
dc4f4 pop.w {r4, r5, r6, r7, r8, lr}
dc4f8 b.w #0x1017235a
dc4fc pop.w {r4, r5, r6, r7, r8, pc}
dc500 movs r1, #0
dc502 movs r0, #0x1c
dc504 push {r4, lr}
dc506 bl #0x10172348
dc50a cmp r0, #0
dc50c beq #0x100dc524
dc50e ldr r2, [pc, #0x254] ; 0x42040114
dc510 adds r2, r2, #2
dc512 str r2, [r0, #0x10]
dc514 ldr r2, [pc, #0x250] ; 0x100dc487
dc516 movs r1, #0
dc518 str r2, [r0, #0xc]
dc51a str r1, [r0, #0x14]
dc51c pop.w {r4, lr}
dc520 b.w #0x100dbc02
dc524 pop {r4, pc}
dc526 push.w {r4, r5, r6, r7, r8, lr}
dc52a mov r5, r2
dc52c mov r6, r1
dc52e movs r1, #0
dc530 mov r7, r0
dc532 movs r0, #0x1c
dc534 bl #0x10172348
dc538 movs r4, r0
dc53a beq #0x100dc4fc
dc53c movs r1, #0
dc53e movs r0, #0xc
dc540 bl #0x10172348
dc544 cbz r0, #0x100dc562
dc546 ldr r1, [pc, #0x21c] ; 0x42040114
dc548 str r7, [r0]
dc54a ldr r2, [pc, #0x21c] ; 0x100dc487
dc54c subs r1, r1, #1
dc54e strd r6, r5, [r0, #4]
dc552 str r2, [r4, #0xc]
dc554 strd r1, r0, [r4, #0x10]
dc558 mov r0, r4
dc55a pop.w {r4, r5, r6, r7, r8, lr}
dc55e b.w #0x100dbc02
dc562 mov r0, r4
dc564 pop.w {r4, r5, r6, r7, r8, lr}
dc568 b.w #0x1017235a
dc56c b #0x100dc4fc
dc56e push.w {r4, r5, r6, r7, r8, lr}
dc572 mov r5, r2
dc574 mov r6, r1
dc576 movs r1, #0
dc578 mov r7, r0
dc57a movs r0, #0x1c
dc57c bl #0x10172348
dc580 movs r4, r0
dc582 beq #0x100dc4fc
dc584 movs r1, #0
dc586 movs r0, #0xc
dc588 bl #0x10172348
dc58c cbz r0, #0x100dc5aa
dc58e ldr r1, [pc, #0x1d4] ; 0x42040114
dc590 str r7, [r0]
dc592 ldr r2, [pc, #0x1d4] ; 0x100dc487
dc594 subs r1, r1, #3
dc596 strd r6, r5, [r0, #4]
dc59a str r2, [r4, #0xc]
dc59c strd r1, r0, [r4, #0x10]
dc5a0 mov r0, r4
dc5a2 pop.w {r4, r5, r6, r7, r8, lr}
dc5a6 b.w #0x100dbc02
dc5aa mov r0, r4
dc5ac pop.w {r4, r5, r6, r7, r8, lr}
dc5b0 b.w #0x1017235a
dc5b4 b #0x100dc4fc
dc5b6 push {r1, r2, r3, r4, r5, r6, r7, lr}
dc5b8 ldr r4, [r0, #0x14]
dc5ba ldr r3, [r4, #0xc]
dc5bc ldr r0, [r4, #0x14]
dc5be ldrd r2, r1, [r4]
dc5c2 bl #0x100dc050
dc5c6 cbnz r0, #0x100dc63a
dc5c8 ldr r1, [pc, #0x1a0] ; 0x100dc56f
dc5ca movs r0, #0
dc5cc bl #0x100dbd98
dc5d0 ldr r1, [pc, #0x19c] ; 0x100dc527
dc5d2 movs r0, #3
dc5d4 bl #0x100dbd98
dc5d8 ldr r1, [pc, #0x198] ; 0x100dc501
dc5da movs r0, #6
dc5dc bl #0x100dbd98
dc5e0 ldr r6, [pc, #0x178] ; 0x1063300e
dc5e2 movs r3, #1
dc5e4 ldrb.w r0, [r4, #0x40]
dc5e8 movs r2, #4
dc5ea adds r6, #0xdc
dc5ec movs r1, #0
dc5ee ldrb r0, [r6, r0]
dc5f0 bl #0x100dc002
dc5f4 cbnz r0, #0x100dc63a
dc5f6 add.w r0, r4, #0x28
dc5fa ldm r0, {r0, r1, r2}
dc5fc str r1, [sp, #8]
dc5fe strd r0, r2, [sp]
dc602 ldr r1, [r4, #0x34]
dc604 movs r0, #0
dc606 ldrd r3, r2, [r4, #0x20]
dc60a bl #0x100dbe54
dc60e cbnz r0, #0x100dc63a
dc610 ldr r1, [pc, #0x164] ; 0x100dc4ad
dc612 movs r0, #1
dc614 bl #0x100dbd98
dc618 ldr r1, [pc, #0x160] ; 0x100dc489
dc61a movs r0, #4
dc61c bl #0x100dbd98
dc620 movs r5, #0
dc622 movs r0, #1
dc624 movs r3, #1
dc626 strd r0, r5, [sp]
dc62a ldrb.w r0, [r4, #0x41]
dc62e movs r2, #4
dc630 ldrb r1, [r6, r0]
dc632 mov r0, r5
dc634 bl #0x100dbdfe
dc638 cbz r0, #0x100dc63e
dc63a movs r0, #9
dc63c pop {r1, r2, r3, r4, r5, r6, r7, pc}
dc63e ldr r2, [pc, #0x118] ; 0xc1808ba0
dc640 ldr r0, [pc, #0x13c] ; 0xc1d497dc
dc642 subs r2, #0x5c
dc644 ldr r1, [r4, #0x18]
dc646 str r1, [r2, #0x14]
dc648 str r5, [r0, #0x18]
dc64a str r5, [r0, #0x1c]
dc64c movs r0, #0
dc64e pop {r1, r2, r3, r4, r5, r6, r7, pc}
dc650 ldr r0, [pc, #0x104] ; 0xc1808ba0
dc652 subs r0, #0x5c
dc654 ldrb r0, [r0, #0xd]
dc656 bx lr
dc658 movs r1, r0
dc65a mov.w r0, #5
dc65e beq #0x100dc670
dc660 cmp r1, #1
dc662 beq #0x100dc674
dc664 cmp r1, #2
dc666 beq #0x100dc678
dc668 cmp r1, #3
dc66a bne #0x100dc66e
dc66c movs r0, #4
dc66e bx lr
dc670 movs r0, #1
dc672 bx lr
dc674 movs r0, #0
dc676 bx lr
dc678 movs r0, #2
dc67a bx lr
dc67c mov r1, r0
dc67e movs r0, #0x3c
dc680 cmp r1, #0x16
dc682 bhs #0x100dc6a0
dc684 tbb [pc, r1]
dc688 lsrs r3, r1, #0x14
dc68a asrs r7, r1, #4
dc68c asrs r3, r2, #0x14
dc68e adds r7, r2, r4
dc690 adds r3, r3, #4
dc692 movs r1, #0x1f
dc694 movs r5, #0x23
dc696 cmp r1, #0x27
dc698 cmp r5, #0x2b
dc69a adds r1, #0x2f
dc69c adds r5, #0x33
dc69e movs r0, #0x25
dc6a0 bx lr
dc6a2 movs r0, #0x26
dc6a4 bx lr
dc6a6 movs r0, #0x27
dc6a8 bx lr
dc6aa movs r0, #0x28
dc6ac bx lr
dc6ae movs r0, #0x29
dc6b0 bx lr
dc6b2 movs r0, #0x2a
dc6b4 bx lr
dc6b6 movs r0, #0
dc6b8 bx lr
dc6ba movs r0, #0x2b
dc6bc bx lr
dc6be movs r0, #0x2c
dc6c0 bx lr
dc6c2 movs r0, #0x2d
dc6c4 bx lr
dc6c6 movs r0, #0x2e
dc6c8 bx lr
dc6ca movs r0, #0x2f
dc6cc bx lr
dc6ce movs r0, #0x30
dc6d0 bx lr
dc6d2 movs r0, #0x31
dc6d4 bx lr
dc6d6 movs r0, #0x32
dc6d8 bx lr
dc6da movs r0, #0x33
dc6dc bx lr
dc6de movs r0, #0x34
dc6e0 bx lr
dc6e2 movs r0, #0x35
dc6e4 bx lr
dc6e6 movs r0, #0x36
dc6e8 bx lr
dc6ea movs r0, #0x37
dc6ec bx lr
dc6ee movs r0, #0x38
dc6f0 bx lr
dc6f2 movs r0, #0x39
dc6f4 bx lr
dc6f6 movs r1, r0
dc6f8 mov.w r0, #0
dc6fc beq #0x100dc708
dc6fe cmp r1, #2
dc700 beq #0x100dc70a
dc702 cmp r1, #3
dc704 bne #0x100dc708
dc706 movs r0, #2
dc708 bx lr
dc70a movs r0, #1
dc70c bx lr
dc70e movs r1, r0
dc710 mov.w r0, #0xe
dc714 beq #0x100dc722
dc716 cmp r1, #1
dc718 beq #0x100dc720
dc71a cmp r1, #2
dc71c bne #0x100dc720
dc71e movs r0, #1
dc720 bx lr
dc722 movs r0, #0
dc724 bx lr
dc726 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
dc72a ldr r3, [r0, #0x14]
dc72c ldrb r0, [r3]
dc72e bl #0x100dc70e
dc732 mov sb, r0
dc734 ldrb r0, [r3]
dc736 bl #0x100dc6f6
dc73a mov r7, r0
dc73c ldrb r0, [r3, #1]
dc73e bl #0x100dc67c
dc742 mov r5, r0
dc744 ldrb r0, [r3, #2]
dc746 bl #0x100dc658
dc74a ldr r4, [pc, #0xc] ; 0xc1808ba0
dc74c movs r1, #1
dc74e ldr.w r8, [r3, #4]
dc752 mov r6, r0
dc754 subs r4, #8
dc756 b #0x100dc784
dc758 ldrh r0, [r4, #0x1c]
dc75a stm r1!, {r7}
dc75c adds r0, #0xe
dc75e asrs r3, r4, #1
dc760 adds r2, #0
dc762 asrs r3, r4, #1
dc764 lsls r4, r2, #4
dc766 tst r4, r0
dc768 stm r4!, {r0, r1, r2, r7}
dc76a asrs r5, r1, #0x20
dc76c stm r5!, {r0, r1, r2, r3, r5, r6}
dc76e asrs r5, r1, #0x20
dc770 stm r5!, {r0, r1, r2, r5}
dc772 asrs r5, r1, #0x20
dc774 stm r5!, {r0}
dc776 asrs r5, r1, #0x20
dc778 stm r4!, {r0, r2, r3, r5, r7}
dc77a asrs r5, r1, #0x20
dc77c stm r4!, {r0, r3, r7}
dc77e asrs r5, r1, #0x20
dc780 str r7, [sp, #0x370]
dc782 stm r1!, {r2, r4, r6, r7}
dc784 str r1, [r3, #8]
dc786 ldrb r0, [r4, #1]
dc788 cmp r0, r7
dc78a bne #0x100dc79e
dc78c ldrb r0, [r4, #2]
dc78e cmp r0, r5
dc790 bne #0x100dc79e
dc792 ldrb r0, [r4, #3]
dc794 cmp r0, r6
dc796 bne #0x100dc79e
dc798 movs r0, #0
dc79a pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
dc79e ldr r0, [pc, #0x3dc] ; 0xc1808b44
dc7a0 ldrb r0, [r0, #0xd]
dc7a2 cbz r0, #0x100dc7a8
dc7a4 cmp r0, #1
dc7a6 bne #0x100dc7e8
dc7a8 movs r0, #0x20
dc7aa bl #0x101d9b9a
dc7ae cmp.w r8, #1
dc7b2 beq #0x100dc7b8
dc7b4 cbz r5, #0x100dc7d6
dc7b6 b #0x100dc7ce
dc7b8 movs r2, #0
dc7ba mov r0, sb
dc7bc movs r3, #4
dc7be mov r1, r2
dc7c0 bl #0x100dc12e
dc7c4 mov r1, r7
dc7c6 mov r0, sb
dc7c8 bl #0x100dc188
dc7cc cbz r5, #0x100dc7e2
dc7ce mov r2, r5
dc7d0 mov r3, r6
dc7d2 mov r1, r2
dc7d4 b #0x100dc7dc
dc7d6 movs r3, #4
dc7d8 movs r2, #0
dc7da mov r1, r2
dc7dc mov r0, sb
dc7de bl #0x100dc12e
dc7e2 movs r0, #0x20
dc7e4 bl #0x101d9b7e
dc7e8 strb.w sb, [r4]
dc7ec strb r7, [r4, #1]
dc7ee strb r5, [r4, #2]
dc7f0 strb r6, [r4, #3]
dc7f2 b #0x100dc798
dc7f4 mov r1, r0
dc7f6 movs r0, #0
dc7f8 cmp r1, #0x19
dc7fa bhs #0x100dc81c
dc7fc tbb [pc, r1]