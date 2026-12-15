101c2700 ldr r0, [r4, #4]
101c2702 str r0, [r1, #4]
101c2704 str r5, [r4, #4]
101c2706 str r5, [r4, #8]
101c2708 str r5, [r4]
101c270a ldr r0, [r6, #0x18]
101c270c subs r0, r0, #1
101c270e str r0, [r6, #0x18]
101c2710 mov r1, sp
101c2712 mov r0, r6
101c2714 bl #0x101c2772
101c2718 pop {r3, r4, r5, r6, r7, pc}
101c271a str r1, [r6, #0x10]
101c271c ldr r2, [r4, #8]
101c271e cbz r2, #0x101c2724
101c2720 str r5, [r1, #4]
101c2722 b #0x101c26fc
101c2724 ldr r1, [r4, #4]
101c2726 str r1, [r6, #0x14]
101c2728 ldr r1, [r4, #4]
101c272a cmp r1, #0
101c272c beq #0x101c2704
101c272e str r5, [r0, #8]
101c2730 b #0x101c2704
101c2732 mov.w r1, #0
101c2736 cbz r0, #0x101c273e
101c2738 ldr r2, [r0, #0x18]
101c273a cbz r2, #0x101c273e
101c273c ldr r1, [r0, #0x10]
101c273e mov r0, r1
101c2740 bx lr
101c2742 mov.w r1, #0
101c2746 cbz r0, #0x101c274e
101c2748 ldr r2, [r0, #0x18]
101c274a cbz r2, #0x101c274e
101c274c ldr r1, [r0, #0x14]
101c274e mov r0, r1
101c2750 bx lr
101c2752 cmp r0, #0
101c2754 mov.w r0, #0
101c2758 beq #0x101c2760
101c275a cmp r1, #0
101c275c beq #0x101c2760
101c275e ldr r0, [r1, #8]
101c2760 bx lr
101c2762 cmp r0, #0
101c2764 mov.w r0, #0
101c2768 beq #0x101c2770
101c276a cmp r1, #0
101c276c beq #0x101c2770
101c276e ldr r0, [r1, #4]
101c2770 bx lr
101c2772 ldr r2, [r0, #0x1c]
101c2774 cmp r2, #0
101c2776 beq #0x101c277e
101c2778 adds r0, #0x20
101c277a b.w #0x101ab9ac
101c277e bx lr
101c2780 ldr r2, [r0, #8]
101c2782 adds r0, r1, #1
101c2784 cmp r2, r0
101c2786 bne #0x101c278a
101c2788 movs r0, #0
101c278a bx lr
101c278c ldr r2, [r0, #0x1c]
101c278e cmp r2, #0
101c2790 beq #0x101c2798
101c2792 adds r0, #0x20
101c2794 b.w #0x101ab99c
101c2798 bx lr
101c279a push {r4, r5, r6, lr}
101c279c ldrb r5, [r0]
101c279e movs r1, #1
101c27a0 ldrh r4, [r0, #6]
101c27a2 movs r2, #0
101c27a4 cmp r5, #6
101c27a6 mov r3, r1
101c27a8 bhs #0x101c27c4
101c27aa tbb [pc, r5]
101c27ae lsls r3, r1, #0xc
101c27b0 lsls r5, r0, #0x1c
101c27b2 lsrs r3, r0, #8
101c27b4 movs r1, #3
101c27b6 b #0x101c27c4
101c27b8 movs r1, #2
101c27ba b #0x101c27c4
101c27bc movs r1, #3
101c27be movs r3, #2
101c27c0 b #0x101c27c4
101c27c2 movs r1, #4
101c27c4 ldrb r5, [r0, #1]
101c27c6 cmp r5, #6
101c27c8 bhs #0x101c2800
101c27ca tbb [pc, r5]
101c27ce asrs r3, r0, #0x18
101c27d0 asrs r6, r0, #0x18
101c27d2 asrs r6, r1, #0x18
101c27d4 ldrh r2, [r0, #0xc]
101c27d6 muls r2, r1, r2
101c27d8 b #0x101c2800
101c27da ldrh r2, [r0, #0xc]
101c27dc bic r2, r2, #1
101c27e0 muls r2, r1, r2
101c27e2 add.w r1, r2, r2, lsl #1
101c27e6 lsrs r2, r1, #1
101c27e8 b #0x101c2800
101c27ea ldrh r2, [r0, #0xc]
101c27ec bic r2, r2, #3
101c27f0 muls r2, r1, r2
101c27f2 rsb r1, r2, r2, lsl #3
101c27f6 lsrs r2, r1, #2
101c27f8 b #0x101c2800
101c27fa ldrh r2, [r0, #0xc]
101c27fc muls r2, r1, r2
101c27fe lsls r2, r2, #1
101c2800 ldrh r5, [r0, #0xe]
101c2802 ldr r1, [r0, #0x10]
101c2804 udiv r0, r5, r3
101c2808 mla r0, r4, r0, r1
101c280c add r0, r2
101c280e pop {r4, r5, r6, pc}
101c2810 ldrh r1, [r0, #6]
101c2812 ldrh r0, [r0, #4]
101c2814 muls r0, r1, r0
101c2816 bx lr
101c2818 push {r4, lr}
101c281a ldrb r3, [r0]
101c281c movs r2, #0
101c281e movs r1, #1
101c2820 cmp r3, #6
101c2822 bhs #0x101c2838
101c2824 tbb [pc, r3]
101c2828 lsls r0, r1, #0xc
101c282a lsls r5, r0, #0xc
101c282c lsls r3, r0, #0x1c
101c282e movs r1, #3
101c2830 b #0x101c2838
101c2832 movs r1, #2
101c2834 b #0x101c2838
101c2836 movs r1, #4
101c2838 ldrb r3, [r0, #1]
101c283a cmp r3, #6
101c283c bhs #0x101c286e
101c283e tbb [pc, r3]
101c2842 asrs r3, r0, #8
101c2844 asrs r5, r0, #8
101c2846 asrs r2, r1, #8
101c2848 ldrh r0, [r0, #6]
101c284a b #0x101c286a
101c284c ldrh r0, [r0, #6]
101c284e add.w r1, r1, r1, lsl #1
101c2852 lsls r0, r0, #1
101c2854 b #0x101c285e
101c2856 ldrh r0, [r0, #6]
101c2858 rsb r1, r1, r1, lsl #3
101c285c lsls r0, r0, #2
101c285e udiv r0, r0, r1
101c2862 uxth r2, r0
101c2864 b #0x101c286e
101c2866 ldrh r0, [r0, #6]
101c2868 lsls r1, r1, #1
101c286a udiv r2, r0, r1
101c286e mov r0, r2
101c2870 pop {r4, pc}
101c2872 push {r4, lr}
101c2874 ldrb r4, [r0]
101c2876 movs r3, #0
101c2878 mov r2, r3
101c287a mov r1, r3
101c287c cbz r4, #0x101c2888
101c287e cmp r4, #1
101c2880 beq #0x101c2890
101c2882 cmp r4, #2
101c2884 bne #0x101c28a6
101c2886 b #0x101c289a
101c2888 ldrh r2, [r0, #0xc]
101c288a ldrh r3, [r0, #2]
101c288c ldrh r1, [r0, #0xe]
101c288e b #0x101c28a2
101c2890 ldrh r2, [r0, #0xc]
101c2892 ldrh r3, [r0, #2]
101c2894 ldrh r1, [r0, #0xe]
101c2896 lsls r2, r2, #1
101c2898 b #0x101c28a6
101c289a ldrh r1, [r0, #0xe]
101c289c ldrh r2, [r0, #0xc]
101c289e ldrh r3, [r0, #2]
101c28a0 lsrs r1, r1, #1
101c28a2 add.w r2, r2, r2, lsl #1
101c28a6 ldr r0, [r0, #0x10]
101c28a8 mla r0, r3, r1, r0
101c28ac add r0, r2
101c28ae pop {r4, pc}
101c28b0 ldrb r3, [r0]
101c28b2 movs r2, #3
101c28b4 mov r1, r0
101c28b6 mov.w r0, #0
101c28ba cbz r3, #0x101c28c4
101c28bc cmp r3, #1
101c28be beq #0x101c28cc
101c28c0 cmp r3, #2
101c28c2 bne #0x101c28ca
101c28c4 ldrh r0, [r1, #2]
101c28c6 udiv r0, r0, r2
101c28ca bx lr
101c28cc ldrh r0, [r1, #2]
101c28ce lsrs r0, r0, #1
101c28d0 bx lr
101c28d2 push {r4, lr}
101c28d4 ldrb r4, [r0]
101c28d6 movs r3, #0
101c28d8 mov r2, r3
101c28da mov r1, r3
101c28dc cbz r4, #0x101c28e6
101c28de cmp r4, #1
101c28e0 beq #0x101c28e6
101c28e2 cmp r4, #2
101c28e4 bne #0x101c28ec
101c28e6 ldrh r3, [r0, #2]
101c28e8 ldrh r1, [r0, #0x10]
101c28ea ldrh r2, [r0, #0xe]
101c28ec ldr r0, [r0, #0x14]
101c28ee mla r0, r3, r1, r0
101c28f2 add r0, r2
101c28f4 pop {r4, pc}
101c28f6 push {r4, lr}
101c28f8 ldrb r4, [r0]
101c28fa movs r3, #0
101c28fc mov r2, r3
101c28fe mov r1, r3
101c2900 cbz r4, #0x101c290c
101c2902 cmp r4, #1
101c2904 beq #0x101c2916
101c2906 cmp r4, #2
101c2908 bne #0x101c2926
101c290a b #0x101c291e
101c290c ldrh r2, [r0, #0xe]
101c290e ldrh r3, [r0, #4]
101c2910 ldrh r1, [r0, #0x10]
101c2912 lsls r2, r2, #1
101c2914 b #0x101c2926
101c2916 ldrh r3, [r0, #4]
101c2918 ldrh r1, [r0, #0x10]
101c291a ldrh r2, [r0, #0xe]
101c291c b #0x101c2926
101c291e ldrh r1, [r0, #0x10]
101c2920 ldrh r3, [r0, #4]
101c2922 ldrh r2, [r0, #0xe]
101c2924 lsrs r1, r1, #1
101c2926 ldr r0, [r0, #0x18]
101c2928 mla r0, r3, r1, r0
101c292c add r0, r2
101c292e pop {r4, pc}
101c2930 ldrb r2, [r0]
101c2932 movs r1, #0
101c2934 cbz r2, #0x101c293e
101c2936 cmp r2, #1
101c2938 beq #0x101c293e
101c293a cmp r2, #2
101c293c bne #0x101c2940
101c293e ldrh r1, [r0, #2]
101c2940 mov r0, r1
101c2942 bx lr
101c2944 push {r4, lr}
101c2946 ldrb r4, [r0]
101c2948 movs r3, #0
101c294a mov r2, r3
101c294c mov r1, r3
101c294e cbz r4, #0x101c2958
101c2950 cmp r4, #1
101c2952 beq #0x101c2958
101c2954 cmp r4, #2
101c2956 bne #0x101c295e
101c2958 ldrh r3, [r0, #2]
101c295a ldrh r1, [r0, #0x10]
101c295c ldrh r2, [r0, #0xe]
101c295e ldr r0, [r0, #0x14]
101c2960 mla r0, r3, r1, r0
101c2964 add r0, r2
101c2966 pop {r4, pc}
101c2968 push {r4, lr}
101c296a ldrb r4, [r0]
101c296c movs r3, #0
101c296e mov r2, r3
101c2970 mov r1, r3
101c2972 cbz r4, #0x101c297e
101c2974 cmp r4, #1
101c2976 beq #0x101c2986
101c2978 cmp r4, #2
101c297a bne #0x101c2998
101c297c b #0x101c298e
101c297e ldrh r3, [r0, #4]
101c2980 ldrh r1, [r0, #0x10]
101c2982 ldrh r2, [r0, #0xe]
101c2984 b #0x101c2998
101c2986 ldrh r2, [r0, #0xe]
101c2988 ldrh r3, [r0, #4]
101c298a ldrh r1, [r0, #0x10]
101c298c b #0x101c2996
101c298e ldrh r1, [r0, #0x10]
101c2990 ldrh r2, [r0, #0xe]
101c2992 ldrh r3, [r0, #4]
101c2994 lsrs r1, r1, #1
101c2996 lsrs r2, r2, #1
101c2998 ldr r0, [r0, #0x18]
101c299a mla r0, r3, r1, r0
101c299e add r0, r2
101c29a0 pop {r4, pc}
101c29a2 push {r4, lr}
101c29a4 ldrb r4, [r0]
101c29a6 movs r3, #0
101c29a8 mov r2, r3
101c29aa mov r1, r3
101c29ac cbz r4, #0x101c29b8
101c29ae cmp r4, #1
101c29b0 beq #0x101c29c0
101c29b2 cmp r4, #2
101c29b4 bne #0x101c29d2
101c29b6 b #0x101c29c8
101c29b8 ldrh r3, [r0, #4]
101c29ba ldrh r1, [r0, #0x10]
101c29bc ldrh r2, [r0, #0xe]
101c29be b #0x101c29d2
101c29c0 ldrh r2, [r0, #0xe]
101c29c2 ldrh r3, [r0, #4]
101c29c4 ldrh r1, [r0, #0x10]
101c29c6 b #0x101c29d0
101c29c8 ldrh r1, [r0, #0x10]
101c29ca ldrh r2, [r0, #0xe]
101c29cc ldrh r3, [r0, #4]
101c29ce lsrs r1, r1, #1
101c29d0 lsrs r2, r2, #1
101c29d2 ldr r0, [r0, #0x1c]
101c29d4 mla r0, r3, r1, r0
101c29d8 add r0, r2
101c29da pop {r4, pc}
101c29dc ldrb r2, [r0]
101c29de movs r1, #0
101c29e0 cbz r2, #0x101c29ea
101c29e2 cmp r2, #1
101c29e4 beq #0x101c29ea
101c29e6 cmp r2, #2
101c29e8 bne #0x101c29ec
101c29ea ldrh r1, [r0, #2]
101c29ec mov r0, r1
101c29ee bx lr
101c29f0 push {r4, lr}
101c29f2 ldrh r1, [r0]
101c29f4 ldrh r2, [r0, #0xc]
101c29f6 ldrh r4, [r0, #0xa]
101c29f8 ldr r3, [r0, #0x10]
101c29fa mla r1, r1, r2, r3
101c29fe add.w r0, r4, r4, lsl #1
101c2a02 add r0, r1
101c2a04 pop {r4, pc}
101c2a06 ldrh r0, [r0]
101c2a08 movs r1, #3
101c2a0a udiv r0, r0, r1
101c2a0e bx lr
101c2a10 ldrh r1, [r0]
101c2a12 ldrh r0, [r0, #4]
101c2a14 muls r0, r1, r0
101c2a16 bx lr
101c2a18 ldrh r1, [r0, #0xa]
101c2a1a ldrh r2, [r0]
101c2a1c ldrh r0, [r0, #0xc]
101c2a1e add.w r1, r1, r1, lsl #1
101c2a22 mla r0, r2, r0, r1
101c2a26 bx lr
101c2a28 ldrh r2, [r0, #2]
101c2a2a ldrh r1, [r0, #0xe]
101c2a2c ldr r3, [r0, #0x10]
101c2a2e ldrh r0, [r0, #0xc]
101c2a30 mla r1, r2, r1, r3
101c2a34 add r0, r1
101c2a36 bx lr
101c2a38 ldrh r2, [r0, #2]
101c2a3a ldrh r1, [r0, #0xe]
101c2a3c ldr r3, [r0, #0x14]
101c2a3e ldrh r0, [r0, #0xc]
101c2a40 mla r1, r2, r1, r3
101c2a44 add r0, r1
101c2a46 bx lr
101c2a48 ldrh r2, [r0, #2]
101c2a4a ldrh r1, [r0, #0xe]
101c2a4c ldr r3, [r0, #0x18]
101c2a4e ldrh r0, [r0, #0xc]
101c2a50 mla r1, r2, r1, r3
101c2a54 add r0, r1
101c2a56 bx lr
101c2a58 ldrb r2, [r0]
101c2a5a mov r1, r0
101c2a5c movs r0, #0
101c2a5e cmp r2, #6
101c2a60 bhs #0x101c2a6e
101c2a62 tbb [pc, r2]
101c2a66 asrs r3, r0, #0x20
101c2a68 asrs r5, r0, #0x20
101c2a6a asrs r1, r1, #0x20
101c2a6c ldrh r0, [r1, #2]
101c2a6e bx lr
101c2a70 ldrh r1, [r1, #2]
101c2a72 movs r0, #3
101c2a74 lsls r1, r1, #1
101c2a76 b #0x101c2a7e
101c2a78 ldrh r1, [r1, #2]
101c2a7a movs r0, #7
101c2a7c lsls r1, r1, #2
101c2a7e udiv r0, r1, r0
101c2a82 uxth r0, r0
101c2a84 bx lr
101c2a86 ldrh r0, [r1, #2]
101c2a88 lsrs r0, r0, #1
101c2a8a bx lr
101c2a8c ldrh r1, [r0, #2]
101c2a8e ldrh r0, [r0, #6]
101c2a90 muls r0, r1, r0
101c2a92 bx lr
101c2a94 ldrh r1, [r0, #2]
101c2a96 ldrh r0, [r0, #6]
101c2a98 muls r1, r0, r1
101c2a9a add.w r0, r1, r1, lsl #1
101c2a9e bx lr
101c2aa0 push {r4, lr}
101c2aa2 ldrb r3, [r0]
101c2aa4 movs r2, #0
101c2aa6 mov r1, r2
101c2aa8 cmp r3, #6
101c2aaa bhs #0x101c2ae2
101c2aac tbb [pc, r3]
101c2ab0 asrs r3, r0, #0x18
101c2ab2 asrs r6, r0, #0x18
101c2ab4 asrs r6, r1, #0x18
101c2ab6 ldrh r2, [r0, #2]
101c2ab8 ldrh r1, [r0, #0xc]
101c2aba b #0x101c2ae2
101c2abc ldrh r1, [r0, #0xc]
101c2abe ldrh r2, [r0, #2]
101c2ac0 bic r1, r1, #1
101c2ac4 add.w r1, r1, r1, lsl #1
101c2ac8 lsrs r1, r1, #1
101c2aca b #0x101c2ae2
101c2acc ldrh r1, [r0, #0xc]
101c2ace ldrh r2, [r0, #2]
101c2ad0 bic r1, r1, #3
101c2ad4 rsb r1, r1, r1, lsl #3
101c2ad8 lsrs r1, r1, #2
101c2ada b #0x101c2ae2
101c2adc ldrh r1, [r0, #0xc]
101c2ade ldrh r2, [r0, #2]
101c2ae0 lsls r1, r1, #1
101c2ae2 ldr r3, [r0, #0x10]
101c2ae4 ldrh r0, [r0, #0xe]
101c2ae6 mla r0, r2, r0, r3
101c2aea add r0, r1
101c2aec pop {r4, pc}
101c2aee ldrb r2, [r0]
101c2af0 mov r1, r0
101c2af2 movs r0, #0
101c2af4 cmp r2, #6
101c2af6 bhs #0x101c2b04
101c2af8 tbb [pc, r2]
101c2afc asrs r3, r0, #0x20
101c2afe asrs r5, r0, #0x20
101c2b00 asrs r1, r1, #0x20
101c2b02 ldrh r0, [r1, #2]
101c2b04 bx lr
101c2b06 ldrh r1, [r1, #2]
101c2b08 movs r0, #3
101c2b0a lsls r1, r1, #1
101c2b0c b #0x101c2b14
101c2b0e ldrh r1, [r1, #2]
101c2b10 movs r0, #7
101c2b12 lsls r1, r1, #2
101c2b14 udiv r0, r1, r0
101c2b18 uxth r0, r0
101c2b1a bx lr
101c2b1c ldrh r0, [r1, #2]
101c2b1e lsrs r0, r0, #1
101c2b20 bx lr
101c2b22 ldrh r1, [r0, #2]
101c2b24 ldrh r0, [r0, #6]
101c2b26 muls r0, r1, r0
101c2b28 bx lr
101c2b2a movs r0, r0
101c2b2c push {r4, lr}
101c2b2e movs r1, #0
101c2b30 mov r4, r0
101c2b32 ldr r0, [pc, #0x3f8] ; 0xc1d855cc
101c2b34 bl #0x101730f4
101c2b38 ldr r0, [pc, #0x3f0] ; 0xc1d855cc
101c2b3a movs r1, #0
101c2b3c subs r0, #0xc
101c2b3e bl #0x10172e9c
101c2b42 ldr r0, [pc, #0x3e8] ; 0xc1d855cc
101c2b44 movs r2, #0x58
101c2b46 mov r1, r4
101c2b48 pop.w {r4, lr}
101c2b4c subs r0, #0x64
101c2b4e b.w #0x10172fb0
101c2b52 push.w {r4, r5, r6, r7, r8, sb, sl, lr}
101c2b56 ldr r6, [pc, #0x3d4] ; 0xc1d855cc
101c2b58 subs r6, #0x64
101c2b5a movs r5, #0
101c2b5c ldr.w r0, [r6, r5, lsl #2]
101c2b60 cbz r0, #0x101c2bb6
101c2b62 add.w r0, r5, r5, lsl #2
101c2b66 ldr r1, [pc, #0x3c8] ; 0xc180a864
101c2b68 add.w r0, r0, r5, lsl #3
101c2b6c add.w r4, r1, r0, lsl #3
101c2b70 ldrh r0, [r4]
101c2b72 bl #0x101bbfb4
101c2b76 str r0, [r4, #0xc]
101c2b78 bl #0x1006923c
101c2b7c add.w r7, r6, r5, lsl #1
101c2b80 str r0, [r4, #0x50]
101c2b82 ldrh r0, [r7, #0x2c]
101c2b84 sub.w r1, r0, #0x12a
101c2b88 cmp r1, #7
101c2b8a bhi #0x101c2bb2
101c2b8c mov r8, r0
101c2b8e bl #0x101bbfb4
101c2b92 ldr.w sb, [pc, #0x3a0] ; 0x410b26df
101c2b96 str r0, [r4, #0x10]
101c2b98 add.w r0, r8, sb
101c2b9c str r0, [r4, #0x14]
101c2b9e ldrh.w r7, [r7, #0x42]
101c2ba2 mov r0, r7
101c2ba4 bl #0x101bbfb4
101c2ba8 mov r1, r0
101c2baa add.w r0, r7, sb
101c2bae strd r1, r0, [r4, #0x18]
101c2bb2 movs r0, #1
101c2bb4 str r0, [r4, #4]
101c2bb6 adds r5, r5, #1
101c2bb8 uxtb r5, r5
101c2bba cmp r5, #0xb
101c2bbc blo #0x101c2b5c
101c2bbe movs r0, #0xe8
101c2bc0 bl #0x101bbfb4
101c2bc4 ldr r1, [pc, #0x368] ; 0xc180a864
101c2bc6 subs r1, #0xc
101c2bc8 str r0, [r1]
101c2bca pop.w {r4, r5, r6, r7, r8, sb, sl, pc}
101c2bce bx lr
101c2bd0 bx lr
101c2bd2 push {r4, r5, r6, lr}
101c2bd4 mov r5, r0
101c2bd6 ldr r0, [pc, #0x354] ; 0xc1d855cc
101c2bd8 movs r4, #2
101c2bda subs r0, #0xc
101c2bdc bl #0x10172f44
101c2be0 add.w r1, r5, r5, lsl #2
101c2be4 ldr r0, [pc, #0x348] ; 0xc180a864
101c2be6 add.w r1, r1, r5, lsl #3
101c2bea add.w r5, r0, r1, lsl #3
101c2bee ldr r0, [r5, #8]
101c2bf0 cbnz r0, #0x101c2c00
101c2bf2 ldr r0, [r5, #0xc]
101c2bf4 bl #0x1006907e
101c2bf8 cbnz r0, #0x101c2c00
101c2bfa movs r0, #1
101c2bfc str r0, [r5, #8]
101c2bfe movs r4, #0
101c2c00 ldr r0, [pc, #0x328] ; 0xc1d855cc
101c2c02 subs r0, #0xc
101c2c04 bl #0x10172f3e
101c2c08 mov r0, r4
101c2c0a pop {r4, r5, r6, pc}
101c2c0c push {r4, r5, r6, lr}
101c2c0e mov r5, r0
101c2c10 ldr r0, [pc, #0x318] ; 0xc1d855cc
101c2c12 movs r4, #0
101c2c14 subs r0, #0xc
101c2c16 bl #0x10172f44
101c2c1a add.w r1, r5, r5, lsl #2
101c2c1e ldr r0, [pc, #0x310] ; 0xc180a864
101c2c20 add.w r1, r1, r5, lsl #3
101c2c24 add.w r5, r0, r1, lsl #3
101c2c28 ldr r0, [r5, #8]
101c2c2a cbz r0, #0x101c2c38
101c2c2c ldr r0, [r5, #0xc]
101c2c2e bl #0x100690de
101c2c32 movs r0, #0
101c2c34 str r0, [r5, #8]
101c2c36 b #0x101c2c3a
101c2c38 movs r4, #0xa
101c2c3a ldr r0, [pc, #0x2f0] ; 0xc1d855cc
101c2c3c subs r0, #0xc
101c2c3e bl #0x10172f3e
101c2c42 mov r0, r4
101c2c44 pop {r4, r5, r6, pc}
101c2c46 push {r4, r5, r6, r7, lr}
101c2c48 sub sp, #0x1c
101c2c4a mov r5, r1
101c2c4c ldr r1, [pc, #0x2e8] ; 0x1063f468
101c2c4e movs r2, #0x1c
101c2c50 mov r6, r0
101c2c52 mov r0, sp
101c2c54 blx #0x10172fb4
101c2c58 ldrb r0, [r5]
101c2c5a add.w r1, r6, r6, lsl #2
101c2c5e strb.w r0, [sp]
101c2c62 add.w r1, r1, r6, lsl #3
101c2c66 ldr r0, [pc, #0x2c8] ; 0xc180a864
101c2c68 add.w r4, r0, r1, lsl #3
101c2c6c mov r1, sp
101c2c6e ldrb.w r0, [r4, #0x58]
101c2c72 strb.w r0, [sp, #9]
101c2c76 ldrb.w r0, [r4, #0x59]
101c2c7a strb.w r0, [sp, #0xa]
101c2c7e ldrb.w r0, [r4, #0x5a]
101c2c82 strb.w r0, [sp, #0xb]
101c2c86 ldrb.w r0, [r4, #0x5b]
101c2c8a strb.w r0, [sp, #0xc]
101c2c8e ldrb r0, [r5, #1]
101c2c90 strb.w r0, [sp, #0xd]
101c2c94 ldrb r0, [r5, #2]
101c2c96 strb.w r0, [sp, #0x16]
101c2c9a mov r0, r5
101c2c9c bl #0x101c323a
101c2ca0 ldrb r0, [r5, #3]
101c2ca2 mov r2, sp
101c2ca4 strb.w r0, [sp, #0x17]
101c2ca8 mov r1, r5
101c2caa ldrb r0, [r5, #4]
101c2cac strb.w r0, [sp, #0x18]
101c2cb0 mov r0, r6
101c2cb2 bl #0x101c31a4
101c2cb6 ldrb.w r1, [sp, #0xb]
101c2cba movs r0, #3
101c2cbc cmp r1, #1
101c2cbe bne #0x101c2cc6
101c2cc0 ldrb.w r0, [sp, #0xc]
101c2cc4 adds r0, r0, #4
101c2cc6 ldrb r7, [r5, #0xc]
101c2cc8 adds r0, r0, #1
101c2cca ldr r2, [pc, #0x270] ; 0x186a0
101c2ccc ldrd r1, r3, [r4, #0x50]
101c2cd0 add.w ip, r0, r7
101c2cd4 movw r7, #0x3e8
101c2cd8 adds r1, r1, #1
101c2cda udiv r3, r3, r7
101c2cde mul r1, r1, ip
101c2ce2 movs r0, #5
101c2ce4 muls r1, r2, r1
101c2ce6 udiv r1, r1, r3
101c2cea add.w r1, r1, r1, lsl #1
101c2cee lsls r1, r1, #1
101c2cf0 udiv r0, r1, r0
101c2cf4 lsrs r1, r0, #0x18
101c2cf6 beq #0x101c2cfc
101c2cf8 mvn r0, #0xff000000
101c2cfc str r0, [sp, #4]
101c2cfe ldrb r0, [r5, #0xc]
101c2d00 cmp r6, #0xa
101c2d02 strb.w r0, [sp, #0x10]
101c2d06 bne #0x101c2d0e
101c2d08 movs r0, #1
101c2d0a strb.w r0, [sp, #0x14]
101c2d0e ldr r0, [r4, #0xc]
101c2d10 mov r1, sp
101c2d12 bl #0x1006916a
101c2d16 movs r2, #0x1c
101c2d18 mov r1, sp
101c2d1a add.w r0, r4, #0x34
101c2d1e blx #0x10172fb4
101c2d22 add sp, #0x1c
101c2d24 pop {r4, r5, r6, r7, pc}
101c2d26 push {r4, r5, lr}
101c2d28 sub sp, #0x1c
101c2d2a mov r5, r2
101c2d2c mov r4, r1
101c2d2e mov r0, sp
101c2d30 movs r1, #0x18
101c2d32 bl #0x10173018
101c2d36 ldrb.w r2, [r4, #0x21]
101c2d3a movs r1, #0
101c2d3c strb.w r2, [sp]
101c2d40 movs r0, #1
101c2d42 strb.w r1, [sp, #1]
101c2d46 strb.w r1, [sp, #2]
101c2d4a ldr r2, [r5, #0xc]
101c2d4c cbz r2, #0x101c2d5c
101c2d4e subs r2, r2, #1
101c2d50 strh.w r2, [sp, #4]
101c2d54 strb.w r1, [sp, #9]
101c2d58 ldr r2, [r5, #4]
101c2d5a b #0x101c2d6c
101c2d5c ldrh r2, [r5, #8]
101c2d5e strb.w r0, [sp, #9]
101c2d62 subs r2, r2, #1
101c2d64 strh.w r2, [sp, #4]
101c2d68 ldr r2, [pc, #0x1c4] ; 0xc180a864
101c2d6a subs r2, r2, #4
101c2d6c str r2, [sp, #0x14]
101c2d6e strb.w r0, [sp, #8]
101c2d72 movs r2, #2
101c2d74 strb.w r2, [sp, #6]
101c2d78 strb.w r1, [sp, #0xa]
101c2d7c strb.w r0, [sp, #7]
101c2d80 strb.w r1, [sp, #0xb]
101c2d84 strb.w r1, [sp, #0xc]
101c2d88 ldr r0, [r4, #0xc]
101c2d8a bl #0x100695b6
101c2d8e str r0, [sp, #0x10]
101c2d90 mov r1, sp
101c2d92 ldr r2, [r4, #0x2c]
101c2d94 ldr r0, [r4, #0x18]
101c2d96 bl #0x10069ab2
101c2d9a add sp, #0x1c
101c2d9c pop {r4, r5, pc}
101c2d9e push {r4, r5, lr}
101c2da0 sub sp, #0x1c
101c2da2 mov r5, r2
101c2da4 mov r4, r1
101c2da6 mov r0, sp
101c2da8 movs r1, #0x18
101c2daa bl #0x10173018
101c2dae ldrb.w r2, [r4, #0x20]
101c2db2 movs r1, #0
101c2db4 strb.w r2, [sp]
101c2db8 movs r0, #1
101c2dba strb.w r1, [sp, #1]
101c2dbe strb.w r1, [sp, #2]
101c2dc2 ldr r2, [r5, #8]
101c2dc4 cbz r2, #0x101c2dd4
101c2dc6 subs r2, r2, #1
101c2dc8 strh.w r2, [sp, #4]
101c2dcc strb.w r1, [sp, #8]
101c2dd0 ldr r2, [r5]
101c2dd2 b #0x101c2de4
101c2dd4 ldrh r2, [r5, #0xc]
101c2dd6 strb.w r0, [sp, #8]
101c2dda subs r2, r2, #1
101c2ddc strh.w r2, [sp, #4]
101c2de0 ldr r2, [pc, #0x14c] ; 0xc180a864
101c2de2 subs r2, #8
101c2de4 str r2, [sp, #0x10]
101c2de6 strb.w r0, [sp, #9]
101c2dea movs r2, #2
101c2dec strb.w r2, [sp, #6]
101c2df0 strb.w r1, [sp, #0xa]
101c2df4 strb.w r0, [sp, #7]
101c2df8 strb.w r1, [sp, #0xb]
101c2dfc strb.w r1, [sp, #0xc]
101c2e00 ldr r0, [r4, #0xc]
101c2e02 bl #0x100695bc
101c2e06 str r0, [sp, #0x14]
101c2e08 mov r1, sp
101c2e0a ldr r2, [r4, #0x2c]
101c2e0c ldr r0, [r4, #0x10]
101c2e0e bl #0x10069ab2
101c2e12 b #0x101c2d9a
101c2e14 mov r1, r0
101c2e16 movs r0, #0xa
101c2e18 cmp r1, #8
101c2e1a bhs #0x101c2e2a
101c2e1c tbb [pc, r1]
101c2e20 lsls r4, r0, #0x18
101c2e22 lsrs r0, r1, #8
101c2e24 asrs r4, r1, #0x20
101c2e26 lsrs r5, r0, #0x18
101c2e28 movs r0, #3
101c2e2a bx lr
101c2e2c movs r0, #4
101c2e2e bx lr
101c2e30 movs r0, #5
101c2e32 bx lr
101c2e34 movs r0, #6
101c2e36 bx lr
101c2e38 movs r0, #7
101c2e3a bx lr
101c2e3c movs r0, #8
101c2e3e bx lr
101c2e40 movs r0, #0
101c2e42 bx lr
101c2e44 push.w {r3, r4, r5, r6, r7, r8, sb, lr}
101c2e48 movs r5, r2
101c2e4a mov r8, r0
101c2e4c add.w r2, r0, r0, lsl #2
101c2e50 mov r7, r1
101c2e52 add.w r1, r2, r8, lsl #3
101c2e56 ldr r2, [pc, #0xd8] ; 0xc180a864
101c2e58 mov.w r0, #0
101c2e5c str r0, [sp]
101c2e5e add.w r4, r2, r1, lsl #3
101c2e62 mov r6, r0
101c2e64 strb.w r0, [r4, #0x22]
101c2e68 strb.w r0, [r4, #0x26]
101c2e6c bne #0x101c2e72
101c2e6e movw r5, #0x3e8
101c2e72 ldr r0, [r7, #0xc]
101c2e74 cbnz r0, #0x101c2e7e
101c2e76 ldrb.w r0, [r4, #0x48]
101c2e7a cmp r0, #1
101c2e7c beq #0x101c2f0a
101c2e7e ldr r0, [r4, #0x10]
101c2e80 bl #0x10069a16
101c2e84 ldr r0, [r4, #0x18]
101c2e86 bl #0x10069a16
101c2e8a mov r2, r7
101c2e8c mov r1, r4
101c2e8e mov r0, r8
101c2e90 bl #0x101c2d9e
101c2e94 mov r2, r7
101c2e96 mov r1, r4
101c2e98 mov r0, r8
101c2e9a bl #0x101c2d26
101c2e9e ldr r0, [pc, #0x8c] ; 0xc1d855cc
101c2ea0 ldr r1, [r4, #0x30]
101c2ea2 bl #0x10173186
101c2ea6 ldr r0, [r4, #0x10]
101c2ea8 movs r1, #0
101c2eaa bl #0x10069b80
101c2eae ldr r0, [r4, #0x18]
101c2eb0 movs r1, #0
101c2eb2 bl #0x10069b80
101c2eb6 ldr r0, [r4, #0xc]
101c2eb8 mov r1, r7
101c2eba bl #0x100694a4
101c2ebe ldr r0, [pc, #0x6c] ; 0xc1d855cc
101c2ec0 mov r3, r5
101c2ec2 ldr r1, [r4, #0x30]
101c2ec4 mov r2, sp
101c2ec6 bl #0x10173246
101c2eca cbnz r0, #0x101c2ece
101c2ecc movs r6, #1
101c2ece ldr r0, [pc, #0x5c] ; 0xc1d855cc
101c2ed0 ldr r1, [r4, #0x30]
101c2ed2 bl #0x10173186
101c2ed6 ldrb.w r0, [r4, #0x22]
101c2eda bl #0x101c2e14
101c2ede movs r5, r0
101c2ee0 bne #0x101c2eec
101c2ee2 ldrb.w r0, [r4, #0x26]
101c2ee6 bl #0x101c2e14
101c2eea mov r5, r0
101c2eec ldr r0, [r4, #0x60]
101c2eee orrs r0, r6
101c2ef0 beq #0x101c2f00
101c2ef2 ldr r0, [r4, #0x10]
101c2ef4 bl #0x10069bc8
101c2ef8 ldr r0, [r4, #0x18]
101c2efa bl #0x10069bc8
101c2efe movs r5, #9
101c2f00 ldr r0, [r4, #0x10]
101c2f02 bl #0x10069a18
101c2f06 ldr r0, [r4, #0x18]
101c2f08 b #0x101c2f82
101c2f0a ldr r0, [r4, #0x10]
101c2f0c bl #0x10069a16
101c2f10 mov r2, r7
101c2f12 mov r1, r4
101c2f14 mov r0, r8
101c2f16 bl #0x101c2d9e
101c2f1a ldrh r0, [r4, #0x30]
101c2f1c uxth r1, r0
101c2f1e ldr r0, [pc, #0xc] ; 0xc1d855cc
101c2f20 bl #0x10173186
101c2f24 ldr r0, [r4, #0x10]
101c2f26 movs r1, #0
101c2f28 b #0x101c2f40
101c2f2a movs r0, r0
101c2f2c strb r4, [r1, r7]
101c2f2e stm r1!, {r3, r4, r6, r7}
101c2f30 add r0, sp, #0x190
101c2f32 stm r1!, {r7}
101c2f34 movs r6, #0xdf
101c2f36 asrs r3, r1
101c2f38 orn r0, r8, #0x38c000
101c2f3c strh r0, [r4, #0x34]
101c2f3e movs r1, r0
101c2f40 bl #0x10069b80
101c2f44 ldr r0, [r4, #0xc]
101c2f46 mov r1, r7
101c2f48 bl #0x100694a4
101c2f4c ldrh r0, [r4, #0x30]
101c2f4e mov r3, r5
101c2f50 mov r2, sp
101c2f52 uxth r1, r0
101c2f54 ldr r0, [pc, #0x3f8] ; 0xc1d855cc
101c2f56 bl #0x10173246
101c2f5a cbnz r0, #0x101c2f5e
101c2f5c movs r6, #1
101c2f5e ldrh r0, [r4, #0x30]
101c2f60 uxth r1, r0
101c2f62 ldr r0, [pc, #0x3ec] ; 0xc1d855cc
101c2f64 bl #0x10173186
101c2f68 ldrb.w r0, [r4, #0x22]
101c2f6c bl #0x101c2e14
101c2f70 mov r5, r0
101c2f72 ldr r0, [r4, #0x60]
101c2f74 orrs r0, r6
101c2f76 beq #0x101c2f80
101c2f78 ldr r0, [r4, #0x10]
101c2f7a bl #0x10069bc8
101c2f7e movs r5, #9
101c2f80 ldr r0, [r4, #0x10]
101c2f82 bl #0x10069a18
101c2f86 ldr r0, [r4, #0xc]
101c2f88 bl #0x100695c0
101c2f8c mov r0, r5
101c2f8e pop.w {r3, r4, r5, r6, r7, r8, sb, pc}
101c2f92 push {r4, r5, r6, lr}
101c2f94 sub sp, #0x18
101c2f96 mov r4, r1
101c2f98 movs r1, #0x14
101c2f9a mov r5, r0
101c2f9c mov r0, sp
101c2f9e bl #0x10173018
101c2fa2 ldr r2, [r4]
101c2fa4 add.w r6, r5, r5, lsl #2
101c2fa8 str r2, [sp]
101c2faa add.w r2, r6, r5, lsl #3
101c2fae ldr r1, [pc, #0x3a4] ; 0xc180a864
101c2fb0 movs r3, #0
101c2fb2 ldr r6, [r4, #4]
101c2fb4 movs r0, #0xa
101c2fb6 str r6, [sp, #4]
101c2fb8 add.w r2, r1, r2, lsl #3
101c2fbc ldr r1, [r4, #8]
101c2fbe str r1, [sp, #8]
101c2fc0 ldr r1, [r4, #0xc]
101c2fc2 str r1, [sp, #0xc]
101c2fc4 ldrb r1, [r4, #0x10]
101c2fc6 strb.w r1, [sp, #0x10]
101c2fca strb.w r1, [r2, #0x5c]
101c2fce cmp r1, #5
101c2fd0 str r3, [r2, #0x60]
101c2fd2 bhs #0x101c2fea
101c2fd4 tbb [pc, r1]
101c2fd8 lsrs r3, r0, #0xc
101c2fda lsrs r0, r2, #0xc
101c2fdc movs r6, r2
101c2fde ldr r0, [r2, #0xc]
101c2fe0 mov r1, sp
101c2fe2 bl #0x100694a4
101c2fe6 bl #0x101c32e4
101c2fea add sp, #0x18
101c2fec pop {r4, r5, r6, pc}
101c2fee mov r1, sp
101c2ff0 mov r0, r5
101c2ff2 bl #0x101c3300
101c2ff6 b #0x101c2fea
101c2ff8 ldr r2, [r4, #0x14]
101c2ffa mov r1, sp
101c2ffc mov r0, r5
101c2ffe bl #0x101c2e44
101c3002 b #0x101c2fea
101c3004 ldr r0, [r4, #0x14]
101c3006 str r0, [r2, #0x64]
101c3008 cbnz r0, #0x101c3010
101c300a movw r0, #0x3e8
101c300e str r0, [r2, #0x64]
101c3010 mov r1, sp
101c3012 mov r0, r5
101c3014 bl #0x101c3282
101c3018 b #0x101c2fea
101c301a add.w r2, r0, r0, lsl #2
101c301e ldr r1, [pc, #0x334] ; 0xc180a864
101c3020 add.w r0, r2, r0, lsl #3
101c3024 push {r3, r4, r5, lr}
101c3026 add.w r4, r1, r0, lsl #3
101c302a movs r2, #0
101c302c str r2, [sp]
101c302e movs r5, #1
101c3030 ldrb.w r0, [r4, #0x5c]
101c3034 cmp r0, #3
101c3036 beq #0x101c303e
101c3038 cmp r0, #4
101c303a bne #0x101c305e
101c303c b #0x101c3046
101c303e ldr r0, [r4, #0xc]
101c3040 bl #0x10069574
101c3044 b #0x101c305e
101c3046 ldr r0, [pc, #0x308] ; 0xc1d855cc
101c3048 mov r2, sp
101c304a ldr r3, [r4, #0x64]
101c304c ldr r1, [r4, #0x30]
101c304e bl #0x10173246
101c3052 cbnz r0, #0x101c3056
101c3054 movs r5, #0
101c3056 ldr r0, [pc, #0x2f8] ; 0xc1d855cc
101c3058 ldr r1, [r4, #0x30]
101c305a bl #0x10173186
101c305e mov r0, r5
101c3060 pop {r3, r4, r5, pc}
101c3062 mov r2, r0
101c3064 ldr r1, [pc, #0x2ec] ; 0xc180a864
101c3066 push {r4, lr}
101c3068 add.w r0, r0, r2, lsl #2
101c306c add.w r3, r0, r2, lsl #3
101c3070 movs r0, #0xa
101c3072 add.w r1, r1, r3, lsl #3
101c3076 ldrb.w r3, [r1, #0x5c]
101c307a cmp r3, #3
101c307c beq #0x101c308c
101c307e cmp r3, #4
101c3080 bne #0x101c309a
101c3082 pop.w {r4, lr}
101c3086 mov r0, r2
101c3088 b.w #0x101c331c
101c308c ldr r0, [r1, #0xc]
101c308e bl #0x1006957e
101c3092 pop.w {r4, lr}
101c3096 b.w #0x101c32e4
101c309a pop {r4, pc}
101c309c add.w r3, r0, r0, lsl #2
101c30a0 ldr r1, [pc, #0x2b0] ; 0xc180a864
101c30a2 add.w r0, r3, r0, lsl #3
101c30a6 push {r4, lr}
101c30a8 add.w r4, r1, r0, lsl #3
101c30ac movs r2, #1
101c30ae ldrb.w r0, [r4, #0x5c]
101c30b2 str r2, [r4, #0x60]
101c30b4 cmp r0, #5
101c30b6 bhs #0x101c30de
101c30b8 tbb [pc, r0]
101c30bc lsls r3, r0, #0xc
101c30be lsls r0, r1, #0xc
101c30c0 movs r0, r1
101c30c2 ldr r0, [r4, #0xc]
101c30c4 pop.w {r4, lr}
101c30c8 b.w #0x100695e6
101c30cc ldr r0, [r4, #0xc]
101c30ce bl #0x100695e6
101c30d2 ldr r1, [r4, #0x30]
101c30d4 pop.w {r4, lr}
101c30d8 ldr r0, [pc, #0x274] ; 0xc1d855cc
101c30da b.w #0x10173180
101c30de pop {r4, pc}
101c30e0 add.w r2, r0, r0, lsl #2
101c30e4 add.w r0, r2, r0, lsl #3
101c30e8 ldr r2, [pc, #0x268] ; 0xc180a864
101c30ea push {r3, lr}
101c30ec add.w r0, r2, r0, lsl #3
101c30f0 movs r1, #0
101c30f2 str r1, [sp]
101c30f4 ldrb.w r2, [r0, #0x26]
101c30f8 cmp r2, #5
101c30fa beq #0x101c3114
101c30fc ldr r0, [r0, #0x18]
101c30fe mov r1, sp
101c3100 bl #0x10069974
101c3104 ldrh.w r0, [sp, #2]
101c3108 adds r0, r0, #1
101c310a strh.w r0, [sp, #2]
101c310e ldrh.w r0, [sp, #2]
101c3112 pop {r3, pc}
101c3114 strh.w r1, [sp, #2]
101c3118 b #0x101c310e
101c311a ldr r3, [r0, #0x14]
101c311c cmp r3, r1
101c311e ldrh r1, [r2]
101c3120 ldr r3, [r0, #0x30]
101c3122 bne #0x101c312e
101c3124 strh r1, [r0, #0x22]
101c3126 uxth r1, r3
101c3128 ldrh r2, [r2, #2]
101c312a strh r2, [r0, #0x24]
101c312c b #0x101c3138
101c312e strh r1, [r0, #0x26]
101c3130 lsrs r1, r3, #0x10
101c3132 ldrh r2, [r2, #2]
101c3134 lsls r1, r1, #0x10
101c3136 strh r2, [r0, #0x28]
101c3138 ldr r0, [pc, #0x214] ; 0xc1d855cc
101c313a b.w #0x10173180
101c313e mov r2, r1
101c3140 mov r1, r0
101c3142 ldr r0, [pc, #0x210] ; 0xc180a864
101c3144 b #0x101c311a
101c3146 mov r2, r1
101c3148 mov r1, r0
101c314a ldr r0, [pc, #0x208] ; 0xc180a864
101c314c adds r0, #0x68
101c314e b #0x101c311a
101c3150 mov r2, r1
101c3152 mov r1, r0
101c3154 ldr r0, [pc, #0x1fc] ; 0xc180a864
101c3156 adds r0, #0xd0
101c3158 b #0x101c311a
101c315a mov r2, r1
101c315c mov r1, r0
101c315e ldr r0, [pc, #0x1f8] ; 0xc180a99c
101c3160 b #0x101c311a
101c3162 mov r2, r1
101c3164 mov r1, r0
101c3166 ldr r0, [pc, #0x1f0] ; 0xc180a99c
101c3168 adds r0, #0x68
101c316a b #0x101c311a
101c316c mov r2, r1
101c316e mov r1, r0
101c3170 ldr r0, [pc, #0x1e4] ; 0xc180a99c
101c3172 adds r0, #0xd0
101c3174 b #0x101c311a
101c3176 mov r2, r1
101c3178 mov r1, r0
101c317a ldr r0, [pc, #0x1e0] ; 0xc180aad4
101c317c b #0x101c311a
101c317e mov r2, r1
101c3180 mov r1, r0
101c3182 ldr r0, [pc, #0x1d8] ; 0xc180aad4
101c3184 adds r0, #0x68
101c3186 b #0x101c311a
101c3188 mov r2, r1
101c318a mov r1, r0
101c318c ldr r0, [pc, #0x1cc] ; 0xc180aad4
101c318e adds r0, #0xd0
101c3190 b #0x101c311a
101c3192 mov r2, r1
101c3194 mov r1, r0
101c3196 ldr r0, [pc, #0x1c8] ; 0xc180ac0c
101c3198 b #0x101c311a
101c319a mov r2, r1
101c319c mov r1, r0
101c319e ldr r0, [pc, #0x1c0] ; 0xc180ac0c
101c31a0 adds r0, #0x68
101c31a2 b #0x101c311a
101c31a4 push.w {r4, r5, r6, r7, r8, lr}
101c31a8 mov r5, r2
101c31aa mov r8, r1
101c31ac add.w r1, r0, r0, lsl #2
101c31b0 mov r7, r0
101c31b2 add.w r2, r1, r0, lsl #3
101c31b6 ldr r0, [pc, #0x19c] ; 0xc180a864
101c31b8 ldr r1, [pc, #0x198] ; 0xc180a864
101c31ba movs r4, #0
101c31bc subs r0, #0xc
101c31be add.w r6, r1, r2, lsl #3
101c31c2 movs r1, #5
101c31c4 ldr r0, [r0]
101c31c6 bl #0x101d91e4
101c31ca ldr r2, [pc, #0x19c] ; 0x5f5e100
101c31cc mov r1, r0
101c31ce ldr r0, [pc, #0x194] ; 0x4c4b400
101c31d0 cmp r7, #8
101c31d2 beq #0x101c31e6
101c31d4 and r1, r1, #0xf00000
101c31d8 cmp.w r1, #0x800000
101c31dc beq #0x101c3200
101c31de cmp.w r1, #0x900000
101c31e2 bne #0x101c3206
101c31e4 b #0x101c3204
101c31e6 and r1, r1, #0xf0000
101c31ea cmp.w r1, #0x80000
101c31ee beq #0x101c3200
101c31f0 cmp.w r1, #0x90000
101c31f4 beq #0x101c3204
101c31f6 cmp.w r1, #0xa0000
101c31fa bne #0x101c3206
101c31fc ldr r4, [pc, #0x16c] ; 0x3aadf90
101c31fe b #0x101c3206
101c3200 mov r4, r0
101c3202 b #0x101c3206
101c3204 mov r4, r2
101c3206 ldr.w r0, [r8, #8]
101c320a cmp r0, r4
101c320c blo #0x101c3218
101c320e movs r0, #0
101c3210 strb r0, [r5, #0xe]
101c3212 str r4, [r6, #0x54]
101c3214 pop.w {r4, r5, r6, r7, r8, pc}
101c3218 movs r0, #1
101c321a strb r0, [r5, #0xe]
101c321c ldr.w r0, [r8, #8]
101c3220 add.w r1, r4, r0, lsl #1
101c3224 lsls r0, r0, #1
101c3226 subs r1, r1, #1
101c3228 udiv r0, r1, r0
101c322c lsls r1, r0, #1
101c322e subs r0, r0, #1
101c3230 strb r0, [r5, #8]
101c3232 udiv r0, r4, r1
101c3236 str r0, [r6, #0x54]
101c3238 b #0x101c3214
101c323a push {r4, r5, r6, r7, lr}
101c323c ldrb r6, [r0, #5]
101c323e movs r0, #0
101c3240 movs r5, #8
101c3242 movs r4, #4
101c3244 movs r3, #2
101c3246 movs r2, #1
101c3248 cmp r6, #9
101c324a bhs #0x101c326e
101c324c tbb [pc, r6]
101c3250 lsls r7, r1, #0x14
101c3252 lsrs r7, r0, #4
101c3254 lsrs r3, r1, #0x14
101c3256 asrs r0, r2, #0xc
101c3258 movs r6, r2
101c325a strb r0, [r1, #1]
101c325c b #0x101c326c
101c325e strb r0, [r1, #1]
101c3260 b #0x101c3272
101c3262 strb r0, [r1, #1]
101c3264 b #0x101c3278
101c3266 strb r0, [r1, #1]
101c3268 b #0x101c327e
101c326a strb r2, [r1, #1]
101c326c strb r2, [r1, #2]
101c326e pop {r4, r5, r6, r7, pc}
101c3270 strb r3, [r1, #1]
101c3272 strb r3, [r1, #2]
101c3274 pop {r4, r5, r6, r7, pc}
101c3276 strb r4, [r1, #1]
101c3278 strb r4, [r1, #2]
101c327a pop {r4, r5, r6, r7, pc}
101c327c strb r5, [r1, #1]
101c327e strb r5, [r1, #2]
101c3280 pop {r4, r5, r6, r7, pc}
101c3282 push {r4, r5, r6, lr}
101c3284 mov r5, r0
101c3286 mov r6, r1
101c3288 ldr r2, [pc, #0xc8] ; 0xc180a864
101c328a add.w r1, r0, r5, lsl #2
101c328e add.w r1, r1, r5, lsl #3
101c3292 movs r0, #0
101c3294 add.w r4, r2, r1, lsl #3
101c3298 strb.w r0, [r4, #0x22]
101c329c strb.w r0, [r4, #0x26]
101c32a0 ldr r0, [r4, #0x10]
101c32a2 bl #0x10069a16
101c32a6 ldr r0, [r4, #0x18]
101c32a8 bl #0x10069a16
101c32ac mov r2, r6
101c32ae mov r1, r4
101c32b0 mov r0, r5
101c32b2 bl #0x101c2d9e
101c32b6 mov r2, r6
101c32b8 mov r1, r4
101c32ba mov r0, r5
101c32bc bl #0x101c2d26
101c32c0 ldr r0, [pc, #0x8c] ; 0xc1d855cc
101c32c2 ldr r1, [r4, #0x30]
101c32c4 bl #0x10173186
101c32c8 ldr r0, [r4, #0x10]
101c32ca movs r1, #0
101c32cc bl #0x10069b80
101c32d0 ldr r0, [r4, #0x18]
101c32d2 movs r1, #0
101c32d4 bl #0x10069b80
101c32d8 ldr r0, [r4, #0xc]
101c32da mov r1, r6
101c32dc bl #0x100694a4
101c32e0 movs r0, #0
101c32e2 pop {r4, r5, r6, pc}
101c32e4 movs r1, r0
101c32e6 mov.w r0, #0xa
101c32ea beq #0x101c32fc
101c32ec cmp r1, #2
101c32ee beq #0x101c32f8
101c32f0 cmp r1, #4
101c32f2 bne #0x101c32f6
101c32f4 movs r0, #9
101c32f6 bx lr
101c32f8 movs r0, #1
101c32fa bx lr
101c32fc movs r0, #0
101c32fe bx lr
101c3300 add.w r2, r0, r0, lsl #2
101c3304 add.w r0, r2, r0, lsl #3
101c3308 ldr r2, [pc, #0x48] ; 0xc180a864
101c330a push {r4, lr}
101c330c add.w r0, r2, r0, lsl #3
101c3310 ldr r0, [r0, #0xc]
101c3312 bl #0x100694a4
101c3316 pop.w {r4, lr}
101c331a b #0x101c32e4
101c331c add.w r1, r0, r0, lsl #2
101c3320 add.w r0, r1, r0, lsl #3
101c3324 ldr r1, [pc, #0x2c] ; 0xc180a864
101c3326 push {r4, r5, r6, lr}
101c3328 add.w r4, r1, r0, lsl #3
101c332c ldrb.w r0, [r4, #0x22]
101c3330 bl #0x101c2e14
101c3334 movs r5, r0
101c3336 bne #0x101c3342
101c3338 ldrb.w r0, [r4, #0x26]
101c333c bl #0x101c2e14
101c3340 mov r5, r0
101c3342 ldr r0, [r4, #0xc]
101c3344 bl #0x100695c0
101c3348 ldr r0, [r4, #0x60]
101c334a cbz r0, #0x101c3382
101c334c ldr r0, [r4, #0x10]
101c334e b #0x101c3370
101c3350 strb r4, [r1, r7]
101c3352 stm r1!, {r3, r4, r6, r7}
101c3354 add r0, sp, #0x190
101c3356 stm r1!, {r7}
101c3358 add r1, sp, #0x270
101c335a stm r1!, {r7}
101c335c add r2, sp, #0x350
101c335e stm r1!, {r7}
101c3360 add r4, sp, #0x30
101c3362 stm r1!, {r7}
101c3364 .byte 0x00, 0xb4
101c3366 lsls r4, r0, #0x13
101c3368 b #0x101c356c
101c336a lsls r5, r6, #0x17
101c336c svc #0x90
101c336e lsls r2, r5, #0xe
101c3370 bl #0x10069bc8
101c3374 ldr r0, [r4, #0x18]
101c3376 bl #0x10069bc8
101c337a ldr r0, [r4, #0xc]
101c337c bl #0x1006960e
101c3380 movs r5, #9
101c3382 ldr r0, [r4, #0x10]
101c3384 bl #0x10069a18
101c3388 ldr r0, [r4, #0x18]
101c338a bl #0x10069a18
101c338e mov r0, r5
101c3390 pop {r4, r5, r6, pc}
101c3392 movs r0, r0
101c3394 push {r4, r5, r6, lr}
101c3396 movs r4, #0
101c3398 mov r5, r0
101c339a ldr r0, [pc, #0x3f8] ; 0xc1d858c8
101c339c mov r1, r4
101c339e bl #0x101730f4
101c33a2 ldr r1, [pc, #0x3f4] ; 0xc180ae88
101c33a4 movs r0, #2
101c33a6 ldr.w r2, [r5, r4, lsl #2]
101c33aa cbz r2, #0x101c33b6
101c33ac add.w r2, r4, r4, lsl #2
101c33b0 add.w r2, r1, r2, lsl #2
101c33b4 strb r0, [r2, #5]
101c33b6 adds r4, r4, #1
101c33b8 uxtb r4, r4
101c33ba cmp r4, #4
101c33bc blo #0x101c33a6
101c33be ldr r0, [pc, #0x3d4] ; 0xc1d858c8
101c33c0 movs r1, #0
101c33c2 pop.w {r4, r5, r6, lr}
101c33c6 adds r0, #0xc
101c33c8 b.w #0x10172e9c
101c33cc movw r0, #0x13a
101c33d0 push {r4, lr}
101c33d2 bl #0x101bbfb4
101c33d6 ldr r4, [pc, #0x3c0] ; 0xc180ae88
101c33d8 str r0, [r4]
101c33da movw r0, #0x13b
101c33de bl #0x101bbfb4
101c33e2 str r0, [r4, #0x14]
101c33e4 movw r0, #0x13c
101c33e8 bl #0x101bbfb4
101c33ec str r0, [r4, #0x28]
101c33ee movw r0, #0x13d
101c33f2 bl #0x101bbfb4
101c33f6 str r0, [r4, #0x3c]
101c33f8 movs r0, #1
101c33fa pop.w {r4, lr}
101c33fe b.w #0x10069d80
101c3402 bx lr
101c3404 push {r4, r5, r6, lr}
101c3406 movs r4, #0
101c3408 mov r5, r0
101c340a bl #0x101c3814
101c340e cbz r0, #0x101c3420
101c3410 ldr r1, [pc, #0x384] ; 0xc180ae88
101c3412 add.w r0, r5, r5, lsl #2
101c3416 ldr.w r0, [r1, r0, lsl #2]
101c341a bl #0x10069cb6
101c341e b #0x101c3422
101c3420 movs r4, #2
101c3422 mov r0, r4
101c3424 pop {r4, r5, r6, pc}
101c3426 push {r4, r5, r6, lr}
101c3428 movs r4, #0
101c342a mov r5, r0
101c342c bl #0x101c3814
101c3430 cbz r0, #0x101c3442
101c3432 ldr r1, [pc, #0x364] ; 0xc180ae88
101c3434 add.w r0, r5, r5, lsl #2
101c3438 ldr.w r0, [r1, r0, lsl #2]
101c343c bl #0x10069cb8
101c3440 b #0x101c3444
101c3442 movs r4, #2
101c3444 mov r0, r4
101c3446 pop {r4, r5, r6, pc}
101c3448 ldr r2, [pc, #0x350] ; 0xbef4d3ff
101c344a adds r3, r0, r2
101c344c ldrb r2, [r1]
101c344e ldr r1, [r1, #4]
101c3450 mov.w r0, #0
101c3454 beq #0x101c346e
101c3456 cmp r3, #1
101c3458 beq #0x101c3464
101c345a cmp r3, #2
101c345c beq #0x101c3468
101c345e cmp r3, #3
101c3460 bne #0x101c346e
101c3462 b #0x101c346c
101c3464 movs r0, #1
101c3466 b #0x101c346e
101c3468 movs r0, #2
101c346a b #0x101c346e
101c346c movs r0, #3
101c346e add.w r3, r0, r0, lsl #2
101c3472 ldr r0, [pc, #0x324] ; 0xc180ae88
101c3474 add.w r0, r0, r3, lsl #2
101c3478 strb r2, [r0, #8]
101c347a str r1, [r0, #0xc]
101c347c ldr r1, [r0, #0x10]
101c347e ldr r0, [pc, #0x314] ; 0xc1d858c8
101c3480 b.w #0x10173180
101c3484 push {r4, r5, lr}
101c3486 ldr r5, [pc, #0x310] ; 0xc180ae88
101c3488 add.w r4, r0, r0, lsl #2
101c348c ldrb r3, [r1]
101c348e movs r0, #1
101c3490 add.w r4, r5, r4, lsl #2
101c3494 strb r3, [r4, #4]
101c3496 ldr r3, [r1, #4]
101c3498 str r3, [r2]
101c349a ldr r3, [r1, #8]
101c349c str r3, [r2, #4]
101c349e ldr r3, [r1, #0xc]
101c34a0 str r3, [r2, #8]
101c34a2 ldrb r3, [r1, #0x10]
101c34a4 strb r3, [r2, #0xc]
101c34a6 ldrb r3, [r1, #0x11]
101c34a8 strb r3, [r2, #0xd]
101c34aa ldrb r3, [r1, #0x12]
101c34ac strb r3, [r2, #0xe]
101c34ae ldrb r3, [r1, #0x13]
101c34b0 strb r3, [r2, #0xf]
101c34b2 ldrb r3, [r1, #0x14]
101c34b4 strb r3, [r2, #0x10]
101c34b6 ldrb r3, [r1, #0x15]
101c34b8 strb r3, [r2, #0x11]
101c34ba ldrb r3, [r1, #0x16]
101c34bc strb r3, [r2, #0x12]
101c34be ldrb r3, [r1, #0x17]
101c34c0 strb r3, [r2, #0x13]
101c34c2 ldr r3, [r1, #0x18]
101c34c4 str r3, [r2, #0x14]
101c34c6 ldrb r3, [r1, #0x1c]
101c34c8 strb r3, [r2, #0x18]
101c34ca ldrb r3, [r1, #0x1d]
101c34cc strb r3, [r2, #0x19]
101c34ce strb r0, [r2, #0x1a]
101c34d0 ldrb r0, [r1, #0x1f]
101c34d2 strb r0, [r2, #0x1b]
101c34d4 ldrb.w r0, [r1, #0x20]
101c34d8 strb r0, [r2, #0x1c]
101c34da ldrb.w r0, [r1, #0x21]
101c34de strb r0, [r2, #0x1d]
101c34e0 pop {r4, r5, pc}
101c34e2 push {r4, r5, r6, lr}
101c34e4 sub sp, #0x20
101c34e6 mov r6, r1
101c34e8 movs r4, #0
101c34ea mov r5, r0
101c34ec movs r1, #0x20
101c34ee mov r0, sp
101c34f0 bl #0x10173018
101c34f4 mov r0, r5
101c34f6 bl #0x101c3814
101c34fa cbz r0, #0x101c351a
101c34fc mov r2, sp
101c34fe mov r1, r6
101c3500 mov r0, r5
101c3502 bl #0x101c3484
101c3506 ldr r1, [pc, #0x290] ; 0xc180ae88
101c3508 add.w r0, r5, r5, lsl #2
101c350c ldr r2, [pc, #0x290] ; 0x101c3449
101c350e ldr.w r0, [r1, r0, lsl #2]
101c3512 mov r1, sp
101c3514 bl #0x10069ce8
101c3518 b #0x101c351c
101c351a movs r4, #2
101c351c add sp, #0x20
101c351e mov r0, r4
101c3520 pop {r4, r5, r6, pc}
101c3522 push.w {r3, r4, r5, r6, r7, r8, sb, lr}
101c3526 ldr.w r8, [pc, #0x270] ; 0xc180ae88
101c352a add.w r7, r0, r0, lsl #2
101c352e mov r6, r1
101c3530 ldr r0, [pc, #0x260] ; 0xc1d858c8
101c3532 add.w r4, r8, r7, lsl #2
101c3536 movs r1, #0
101c3538 str r1, [sp]
101c353a mov r5, r1
101c353c ldr r1, [r4, #0x10]
101c353e bl #0x10173186
101c3542 ldr.w r0, [r8, r7, lsl #2]
101c3546 ldrb r1, [r4, #4]
101c3548 bl #0x10069d98
101c354c ldr r0, [pc, #0x244] ; 0xc1d858c8
101c354e mov r2, sp
101c3550 ldr r1, [r4, #0x10]
101c3552 bl #0x1017318e
101c3556 ldrb r0, [r4, #8]
101c3558 strb r0, [r6]
101c355a cmp r0, #8
101c355c ldr r0, [r4, #0xc]
101c355e str r0, [r6, #4]
101c3560 beq #0x101c3564
101c3562 movs r5, #1
101c3564 mov r0, r5
101c3566 pop.w {r3, r4, r5, r6, r7, r8, sb, pc}
101c356a push {r4, r5, r6, lr}
101c356c mov r4, r1
101c356e mov r5, r0
101c3570 bl #0x101c3814
101c3574 cbz r0, #0x101c3580
101c3576 mov r1, r4
101c3578 mov r0, r5
101c357a pop.w {r4, r5, r6, lr}
101c357e b #0x101c3522
101c3580 movs r0, #2
101c3582 pop {r4, r5, r6, pc}
101c3584 push.w {r2, r3, r4, r5, r6, r7, r8, lr}
101c3588 mov r7, r0
101c358a ldr r6, [pc, #0x20c] ; 0xc180ae88
101c358c movs r0, #0
101c358e ldr r4, [sp, #0x20]
101c3590 add.w r5, r7, r7, lsl #2
101c3594 str r0, [sp]
101c3596 subs r3, r3, #1
101c3598 str r0, [sp, #4]
101c359a str r3, [r4]
101c359c strd r2, r1, [r4, #4]
101c35a0 ldr.w r0, [r6, r5, lsl #2]
101c35a4 bl #0x10069cb6
101c35a8 ldr.w r0, [r6, r5, lsl #2]
101c35ac mov r1, r4
101c35ae ldr r2, [pc, #0x1f0] ; 0x101c3449
101c35b0 bl #0x10069ce8
101c35b4 mov r1, sp
101c35b6 mov r0, r7
101c35b8 bl #0x101c3522
101c35bc mov r4, r0
101c35be ldr.w r0, [r6, r5, lsl #2]
101c35c2 bl #0x10069cb8
101c35c6 mov r0, r4
101c35c8 pop.w {r2, r3, r4, r5, r6, r7, r8, pc}
101c35cc push {r4, lr}
101c35ce movs r1, #0
101c35d0 str r1, [r0]
101c35d2 str r1, [r0, #4]
101c35d4 movs r3, #3
101c35d6 str r1, [r0, #8]
101c35d8 movs r4, #0xf
101c35da strb r3, [r0, #0xc]
101c35dc movs r2, #1
101c35de strb r4, [r0, #0xd]
101c35e0 strb r1, [r0, #0xe]
101c35e2 strb r1, [r0, #0xf]
101c35e4 strb r3, [r0, #0x10]
101c35e6 strb r4, [r0, #0x11]
101c35e8 strb r1, [r0, #0x12]
101c35ea strb r1, [r0, #0x13]
101c35ec str r1, [r0, #0x14]
101c35ee strb r1, [r0, #0x18]
101c35f0 strb r1, [r0, #0x19]
101c35f2 strb r2, [r0, #0x1a]
101c35f4 strb r2, [r0, #0x1b]
101c35f6 strb r1, [r0, #0x1c]
101c35f8 strb r1, [r0, #0x1d]
101c35fa pop {r4, pc}
101c35fc push {r4, r5, r6, lr}
101c35fe ldr r5, [pc, #0x198] ; 0xc180ae88
101c3600 ldr r0, [pc, #0x190] ; 0xc1d858c8
101c3602 adds r0, #0xc
101c3604 bl #0x10172f44
101c3608 movs r4, #0
101c360a add.w r0, r4, r4, lsl #2
101c360e add.w r0, r5, r0, lsl #2
101c3612 ldrb r0, [r0, #5]
101c3614 cbz r0, #0x101c361e
101c3616 adds r4, r4, #1
101c3618 uxtb r4, r4
101c361a cmp r4, #4
101c361c blo #0x101c360a
101c361e cmp r4, #4
101c3620 bhs #0x101c3638
101c3622 add.w r1, r4, r4, lsl #2
101c3626 movs r0, #1
101c3628 add.w r1, r5, r1, lsl #2
101c362c strb r0, [r1, #5]
101c362e ldr r0, [pc, #0x164] ; 0xc1d858c8
101c3630 adds r0, #0xc
101c3632 bl #0x10172f3e
101c3636 b #0x101c364a
101c3638 ldr r0, [pc, #0x158] ; 0xc1d858c8
101c363a adds r0, #0xc
101c363c bl #0x10172f3e
101c3640 movs r0, #1
101c3642 bl #0x10172d3e
101c3646 cmp r4, #4
101c3648 beq #0x101c3600
101c364a mov r0, r4
101c364c pop {r4, r5, r6, pc}
101c364e push {r4, r5, r6, r7, lr}
101c3650 sub sp, #0x24
101c3652 mov r5, r2
101c3654 mov r6, r1
101c3656 mov r7, r0
101c3658 movs r1, #0x20
101c365a add r0, sp, #4
101c365c bl #0x10173018
101c3660 bl #0x101c35fc
101c3664 mov r4, r0
101c3666 add r0, sp, #4
101c3668 bl #0x101c35cc
101c366c ldr r3, [pc, #0x128] ; 0xc180ae88
101c366e add.w r2, r4, r4, lsl #2
101c3672 movs r0, #0
101c3674 strb.w r0, [sp, #0x12]
101c3678 add.w r2, r3, r2, lsl #2
101c367c mov r0, r4
101c367e movs r1, #1
101c3680 add r3, sp, #4
101c3682 strb r1, [r2, #4]
101c3684 mov r2, r6
101c3686 mov r1, r7
101c3688 str r3, [sp]
101c368a mov r3, r5
101c368c bl #0x101c3584
101c3690 mov r5, r0
101c3692 mov r0, r4
101c3694 bl #0x101c382a
101c3698 mov r0, r5
101c369a add sp, #0x24
101c369c pop {r4, r5, r6, r7, pc}
101c369e push {r4, r5, r6, r7, lr}
101c36a0 sub sp, #0x24
101c36a2 mov r5, r3
101c36a4 mov r6, r2
101c36a6 mov r7, r1
101c36a8 movs r1, #0x20
101c36aa mov r4, r0
101c36ac add r0, sp, #4
101c36ae bl #0x10173018
101c36b2 mov r0, r4
101c36b4 bl #0x101c3814
101c36b8 cbz r0, #0x101c36e6
101c36ba add r0, sp, #4
101c36bc bl #0x101c35cc
101c36c0 ldr r2, [pc, #0xd4] ; 0xc180ae88
101c36c2 add.w r1, r4, r4, lsl #2
101c36c6 movs r0, #0
101c36c8 strb.w r0, [sp, #0x12]
101c36cc add.w r2, r2, r1, lsl #2
101c36d0 mov r0, r4
101c36d2 movs r1, #1
101c36d4 add r3, sp, #4
101c36d6 strb r1, [r2, #4]
101c36d8 mov r2, r6
101c36da mov r1, r7
101c36dc str r3, [sp]
101c36de mov r3, r5
101c36e0 bl #0x101c3584
101c36e4 b #0x101c369a
101c36e6 movs r0, #2
101c36e8 b #0x101c369a
101c36ea push.w {r4, r5, r6, r7, r8, lr}
101c36ee sub sp, #0x28
101c36f0 mov r8, r3
101c36f2 mov r5, r2
101c36f4 mov r6, r1
101c36f6 movs r1, #0x20
101c36f8 mov r7, r0
101c36fa add r0, sp, #4
101c36fc bl #0x10173018
101c3700 bl #0x101c35fc
101c3704 add r2, sp, #4
101c3706 mov r4, r0
101c3708 mov r1, r8
101c370a bl #0x101c3484
101c370e add r0, sp, #4
101c3710 mov r3, r5
101c3712 mov r2, r6
101c3714 mov r1, r7
101c3716 str r0, [sp]
101c3718 mov r0, r4
101c371a bl #0x101c3584
101c371e mov r5, r0
101c3720 mov r0, r4
101c3722 bl #0x101c382a
101c3726 mov r0, r5
101c3728 add sp, #0x28
101c372a pop.w {r4, r5, r6, r7, r8, pc}
101c372e push.w {r4, r5, r6, r7, r8, lr}
101c3732 sub sp, #0x28
101c3734 mov r6, r2
101c3736 mov r7, r1
101c3738 mov r8, r0
101c373a movs r1, #0x20
101c373c add r0, sp, #4
101c373e bl #0x10173018
101c3742 bl #0x101c35fc
101c3746 mov r5, r0
101c3748 ldr r0, [pc, #0x58] ; 0x4008fe0
101c374a movs r1, #8
101c374c mov r2, r7
101c374e add.w r4, r0, r5, lsl #3
101c3752 mov r0, r4
101c3754 bl #0x1020672c
101c3758 movs r1, #8
101c375a mov r0, r4
101c375c bl #0x101db010
101c3760 add r0, sp, #4
101c3762 bl #0x101c35cc
101c3766 ldr r2, [pc, #0x30] ; 0xc180ae88
101c3768 add.w r0, r5, r5, lsl #2
101c376c movs r1, #1
101c376e strb.w r1, [sp, #0x12]
101c3772 add.w r0, r2, r0, lsl #2
101c3776 mov r3, r6
101c3778 add r2, sp, #4
101c377a strb r1, [r0, #4]
101c377c mov r1, r8
101c377e mov r0, r5
101c3780 str r2, [sp]
101c3782 mov r2, r4
101c3784 bl #0x101c3584
101c3788 mov r4, r0
101c378a mov r0, r5
101c378c bl #0x101c382a
101c3790 mov r0, r4
101c3792 b #0x101c3728
101c3794 ldr r0, [r1, r3]
101c3796 stm r1!, {r3, r4, r6, r7}
101c3798 add r6, sp, #0x220
101c379a stm r1!, {r7}
101c379c blo #0x101c379e
101c379e bkpt #0xf4
101c37a0 adds r4, #0x49
101c37a2 asrs r4, r3, #0x20
101c37a4 ldrh r0, [r4, #0x3e]
101c37a6 lsls r0, r0, #0x10
101c37a8 push.w {r4, r5, r6, r7, r8, lr}
101c37ac sub sp, #0x28
101c37ae mov r6, r3
101c37b0 mov r7, r2
101c37b2 mov r8, r1
101c37b4 movs r1, #0x20
101c37b6 mov r5, r0
101c37b8 add r0, sp, #4
101c37ba bl #0x10173018
101c37be mov r0, r5
101c37c0 bl #0x101c3814
101c37c4 cbz r0, #0x101c3808
101c37c6 ldr r0, [pc, #0x84] ; 0x4008fe0
101c37c8 movs r1, #8
101c37ca mov r2, r7
101c37cc add.w r4, r0, r5, lsl #3
101c37d0 mov r0, r4
101c37d2 bl #0x1020672c
101c37d6 movs r1, #8
101c37d8 mov r0, r4
101c37da bl #0x101db010
101c37de add r0, sp, #4
101c37e0 bl #0x101c35cc
101c37e4 ldr r3, [pc, #0x68] ; 0xc180ae88
101c37e6 add.w r2, r5, r5, lsl #2
101c37ea movs r0, #1
101c37ec strb.w r0, [sp, #0x12]
101c37f0 add.w r2, r3, r2, lsl #2
101c37f4 mov r3, r6
101c37f6 add r1, sp, #4
101c37f8 strb r0, [r2, #4]
101c37fa mov r2, r4
101c37fc mov r0, r5
101c37fe str r1, [sp]
101c3800 mov r1, r8
101c3802 bl #0x101c3584
101c3806 b #0x101c3728
101c3808 movs r0, #2
101c380a b #0x101c3728
101c380c b.w #0x10069d80
101c3810 b.w #0x10069d8c
101c3814 ldr r1, [pc, #0x38] ; 0xc180ae88
101c3816 add.w r0, r0, r0, lsl #2
101c381a add.w r1, r1, r0, lsl #2
101c381e movs r0, #1
101c3820 ldrb r1, [r1, #5]
101c3822 cmp r1, #2
101c3824 beq #0x101c3828
101c3826 movs r0, #0
101c3828 bx lr
101c382a push {r4, lr}
101c382c mov r4, r0
101c382e ldr r0, [pc, #0x24] ; 0xc1d858d4
101c3830 bl #0x10172f44
101c3834 ldr r2, [pc, #0x18] ; 0xc180ae88
101c3836 add.w r1, r4, r4, lsl #2
101c383a movs r0, #0
101c383c add.w r1, r2, r1, lsl #2
101c3840 strb r0, [r1, #5]
101c3842 pop.w {r4, lr}
101c3846 ldr r0, [pc, #0xc] ; 0xc1d858d4
101c3848 b.w #0x10172f3e
101c384c ldrh r0, [r4, #0x3e]
101c384e lsls r0, r0, #0x10
101c3850 add r6, sp, #0x220
101c3852 stm r1!, {r7}
101c3854 ldr r4, [r2, r3]
101c3856 stm r1!, {r3, r4, r6, r7}
101c3858 ldr r3, [pc, #0x350] ; 0xbcf6ffdf
101c385a ldr r2, [pc, #0x354] ; 0xc180e854
101c385c adds r0, r0, r3
101c385e beq #0x101c3872
101c3860 cmp r0, #1
101c3862 bne #0x101c3880
101c3864 ldrb r0, [r1]
101c3866 mov.w r1, #0x40000
101c386a strb r0, [r2, #3]
101c386c ldr r0, [pc, #0x344] ; 0xc1d89694
101c386e b.w #0x10172e60
101c3872 ldrd r0, r1, [r1]
101c3876 strd r0, r1, [r2, #0x28]
101c387a mov.w r1, #0x10000
101c387e b #0x101c386c
101c3880 bx lr
101c3882 push {r4, r5, r6, lr}
101c3884 ldr r4, [pc, #0x328] ; 0xc180e854
101c3886 mov r5, r0
101c3888 lsls r0, r0, #0x1f
101c388a beq #0x101c3896
101c388c ldr r2, [r4, #4]
101c388e cbz r2, #0x101c3896
101c3890 ldr r0, [pc, #0x324] ; 0x43090001
101c3892 mov r1, r4
101c3894 blx r2
101c3896 lsls r0, r5, #0x1e
101c3898 bpl #0x101c38a8
101c389a ldr r2, [r4, #4]
101c389c cbz r2, #0x101c38a8
101c389e ldr r1, [pc, #0x314] ; 0xc1d89694
101c38a0 ldr r0, [pc, #0x314] ; 0x43090001
101c38a2 adds r1, #0x88
101c38a4 adds r0, r0, #1
101c38a6 blx r2
101c38a8 lsls r0, r5, #0x1d
101c38aa bpl #0x101c38b8
101c38ac ldr r2, [r4, #4]
101c38ae cbz r2, #0x101c38b8
101c38b0 ldr r0, [pc, #0x304] ; 0x43090001
101c38b2 movs r1, #0
101c38b4 adds r0, r0, #2
101c38b6 blx r2
101c38b8 lsls r0, r5, #0x1b
101c38ba bpl #0x101c38cc
101c38bc ldr r0, [r4, #4]
101c38be cbz r0, #0x101c38cc
101c38c0 ldr r1, [pc, #0x2f0] ; 0xc1d89694
101c38c2 ldr r0, [pc, #0x2f4] ; 0x43090001
101c38c4 ldr r2, [r4, #8]
101c38c6 adds r1, #0x40
101c38c8 adds r0, #0xf
101c38ca blx r2
101c38cc lsls r0, r5, #0x19
101c38ce bpl #0x101c38e0
101c38d0 ldr r0, [r4, #4]
101c38d2 cbz r0, #0x101c38e0
101c38d4 ldr r1, [pc, #0x2d8] ; 0xc180e854
101c38d6 ldr r0, [pc, #0x2e0] ; 0x43090001
101c38d8 ldr r2, [r4, #8]
101c38da adds r1, #0x20
101c38dc adds r0, #0x10
101c38de blx r2
101c38e0 lsls r0, r5, #0x1a
101c38e2 bpl #0x101c38ee
101c38e4 ldr r0, [r4, #0x18]
101c38e6 ldr r1, [r0, #0x10]
101c38e8 ldr r0, [pc, #0x2c8] ; 0xc1d89694
101c38ea adds r0, #0xa8
101c38ec blx r1
101c38ee lsls r0, r5, #0x17
101c38f0 bpl #0x101c38fe
101c38f2 ldr r0, [r4, #0x14]
101c38f4 movs r1, #0
101c38f6 str r1, [r4, #0x14]
101c38f8 ldr r1, [r4, #0x18]
101c38fa ldr r1, [r1, #0x14]
101c38fc blx r1
101c38fe lsls r0, r5, #0x16
101c3900 bpl #0x101c390c
101c3902 ldr r0, [r4, #0x18]
101c3904 ldr r1, [pc, #0x2b4] ; 0x101c3859
101c3906 ldr r2, [r0, #0x18]
101c3908 ldrb r0, [r4, #1]
101c390a blx r2
101c390c lsls r0, r5, #0x15
101c390e bpl #0x101c391c
101c3910 ldr r0, [r4, #0x18]
101c3912 ldr r1, [pc, #0x2a8] ; 0x101c3859
101c3914 ldr r2, [r0, #0x1c]
101c3916 ldr r0, [pc, #0x298] ; 0xc180e854
101c3918 adds r0, r0, #2
101c391a blx r2
101c391c lsls r0, r5, #0x14
101c391e bpl #0x101c392a
101c3920 ldr r0, [r4, #0x18]
101c3922 ldr r1, [r0, #0x20]
101c3924 ldr r0, [pc, #0x28c] ; 0xc1d89694
101c3926 adds r0, #0x98
101c3928 blx r1
101c392a lsls r0, r5, #0x13
101c392c bpl #0x101c3938
101c392e ldr r0, [r4, #0x18]
101c3930 ldr r1, [r0, #0x30]
101c3932 ldr r0, [pc, #0x27c] ; 0xc180e854
101c3934 adds r0, #0x1c
101c3936 blx r1
101c3938 lsls r0, r5, #0x12
101c393a bpl #0x101c3942
101c393c ldr r0, [r4, #0x18]
101c393e ldr r0, [r0, #0x34]
101c3940 blx r0
101c3942 lsls r0, r5, #0x11
101c3944 bpl #0x101c394c
101c3946 ldr r0, [r4, #0x18]
101c3948 ldr r0, [r0, #0x38]
101c394a blx r0
101c394c lsls r0, r5, #0xf
101c394e bpl #0x101c395e
101c3950 ldr r2, [r4, #0xc]
101c3952 cbz r2, #0x101c395e
101c3954 ldr r1, [pc, #0x258] ; 0xc180e854
101c3956 ldr r0, [pc, #0x260] ; 0x43090001
101c3958 adds r1, #0x28
101c395a adds r0, #0x1f
101c395c blx r2
101c395e lsls r0, r5, #0xd
101c3960 bpl #0x101c3976
101c3962 ldr r2, [r4, #0x10]
101c3964 cmp r2, #0
101c3966 beq #0x101c3976
101c3968 ldr r1, [pc, #0x244] ; 0xc180e854
101c396a ldr r0, [pc, #0x24c] ; 0x43090001
101c396c pop.w {r4, r5, r6, lr}
101c3970 adds r1, r1, #3
101c3972 adds r0, #0x20
101c3974 bx r2
101c3976 pop {r4, r5, r6, pc}
101c3978 ldr r2, [pc, #0x244] ; 0x57f77
101c397a mov r3, r0
101c397c ldr r1, [pc, #0x244] ; 0x101c3883
101c397e ldr r0, [pc, #0x234] ; 0xc1d89694
101c3980 push {r4, lr}
101c3982 bl #0x10172e32
101c3986 ldr r0, [pc, #0x22c] ; 0xc1d89694
101c3988 movs r2, #2
101c398a adr r3, #0x23c
101c398c mov r1, r2
101c398e adds r0, #0x34
101c3990 bl #0x10172ede
101c3994 ldr r0, [pc, #0x218] ; 0xc180e854
101c3996 ldr r0, [r0, #0x18]
101c3998 ldr r1, [r0]
101c399a movs r0, #0
101c399c blx r1
101c399e movs r0, #1
101c39a0 pop {r4, pc}
101c39a2 ldr r2, [pc, #0x208] ; 0xbcf6ffdf
101c39a4 push {r4, lr}
101c39a6 adds r2, #0x20
101c39a8 adds r0, r0, r2
101c39aa beq #0x101c39d2
101c39ac cmp r0, #1
101c39ae bne #0x101c39e8
101c39b0 ldr r0, [pc, #0x1fc] ; 0xc180e854
101c39b2 movs r2, #8
101c39b4 adds r0, #0x20
101c39b6 blx #0x1017306c
101c39ba ldr r2, [pc, #0x1f4] ; 0xc180e854
101c39bc ldr r0, [r2, #4]
101c39be cmp r0, #0
101c39c0 beq #0x101c39e8
101c39c2 ldr r0, [pc, #0x1f4] ; 0x43090001
101c39c4 add.w r1, r2, #0x20
101c39c8 ldr r2, [r2, #8]
101c39ca pop.w {r4, lr}
101c39ce adds r0, #0x10
101c39d0 bx r2
101c39d2 ldr r0, [pc, #0x1e0] ; 0xc1d89694
101c39d4 movs r2, #0x48
101c39d6 adds r0, #0x40
101c39d8 blx #0x1017306c
101c39dc pop.w {r4, lr}
101c39e0 ldr r0, [pc, #0x1d0] ; 0xc1d89694
101c39e2 movs r1, #0x10
101c39e4 b.w #0x10172e60
101c39e8 pop {r4, pc}
101c39ea ldr r3, [pc, #0x1c0] ; 0xbcf6ffdf
101c39ec ldr r2, [pc, #0x1c0] ; 0xc180e854
101c39ee adds r3, #0x10
101c39f0 adds r0, r0, r3
101c39f2 push {r4, r5}
101c39f4 beq #0x101c3a10
101c39f6 cmp r0, #1
101c39f8 beq #0x101c3a18
101c39fa cmp r0, #2
101c39fc beq #0x101c3a28
101c39fe cmp r0, #3
101c3a00 bne #0x101c3a32
101c3a02 ldr r2, [r2, #4]
101c3a04 cmp r2, #0
101c3a06 beq #0x101c3a32
101c3a08 ldr r0, [pc, #0x1ac] ; 0x43090001
101c3a0a pop {r4, r5}
101c3a0c adds r0, r0, #3
101c3a0e bx r2
101c3a10 ldrb r0, [r1]
101c3a12 movs r1, #1
101c3a14 strb r0, [r2]
101c3a16 b #0x101c3a2a
101c3a18 ldm.w r1, {r0, r2, r3, r4}
101c3a1c ldr r1, [pc, #0x194] ; 0xc1d89694
101c3a1e adds r1, #0x88
101c3a20 stm.w r1, {r0, r2, r3, r4}
101c3a24 movs r1, #2
101c3a26 b #0x101c3a2a
101c3a28 movs r1, #4
101c3a2a ldr r0, [pc, #0x188] ; 0xc1d89694
101c3a2c pop {r4, r5}
101c3a2e b.w #0x10172e60
101c3a32 pop {r4, r5}
101c3a34 bx lr
101c3a36 ldr r0, [pc, #0x17c] ; 0xc1d89694
101c3a38 movs r1, #0x48
101c3a3a push {r4, lr}
101c3a3c adds r0, #0x40
101c3a3e bl #0x10173018
101c3a42 ldr r0, [pc, #0x16c] ; 0xc180e854
101c3a44 ldr r2, [pc, #0x18c] ; 0x101c39a3
101c3a46 ldr r1, [pc, #0x190] ; 0x101c39eb
101c3a48 ldr r0, [r0, #0x18]
101c3a4a ldr r3, [r0, #4]
101c3a4c movs r0, #0
101c3a4e blx r3
101c3a50 movs r0, #1
101c3a52 pop {r4, pc}
101c3a54 ldr r0, [pc, #0x15c] ; 0xc1d89694
101c3a56 push {r4, lr}
101c3a58 ldr r0, [r0, #0x2c]
101c3a5a cbz r0, #0x101c3a62
101c3a5c ldr r0, [pc, #0x154] ; 0xc1d89694
101c3a5e bl #0x10172e5a
101c3a62 ldr r0, [pc, #0x14c] ; 0xc180e854
101c3a64 ldr r0, [r0, #0x18]
101c3a66 ldr r1, [r0, #8]
101c3a68 movs r0, #0
101c3a6a pop.w {r4, lr}
101c3a6e bx r1
101c3a70 ldr r0, [pc, #0x13c] ; 0xc180e854
101c3a72 ldr r0, [r0, #0x18]
101c3a74 ldr r1, [r0, #0xc]
101c3a76 movs r0, #0
101c3a78 bx r1
101c3a7a ldr r1, [pc, #0x134] ; 0xc180e854
101c3a7c str r0, [r1, #0x18]
101c3a7e bx lr
101c3a80 ldr r2, [pc, #0x12c] ; 0xc180e854
101c3a82 mov r1, r0
101c3a84 movs r0, #1
101c3a86 ldr r3, [r2, #4]
101c3a88 cbnz r3, #0x101c3a90
101c3a8a cbz r1, #0x101c3a90
101c3a8c str r1, [r2, #4]
101c3a8e bx lr
101c3a90 movs r0, #0
101c3a92 bx lr
101c3a94 ldr r1, [pc, #0x118] ; 0xc180e854
101c3a96 mov r2, r0
101c3a98 movs r0, #1
101c3a9a ldr r3, [r1, #4]
101c3a9c cmp r2, r3
101c3a9e bne #0x101c3aa6
101c3aa0 movs r2, #0
101c3aa2 str r2, [r1, #4]
101c3aa4 bx lr
101c3aa6 movs r0, #0
101c3aa8 bx lr
101c3aaa ldr r2, [pc, #0x104] ; 0xc180e854
101c3aac mov r1, r0
101c3aae movs r0, #1
101c3ab0 ldr r3, [r2, #8]
101c3ab2 cbnz r3, #0x101c3aba
101c3ab4 cbz r1, #0x101c3aba
101c3ab6 str r1, [r2, #8]
101c3ab8 bx lr
101c3aba movs r0, #0
101c3abc bx lr
101c3abe ldr r1, [pc, #0xf0] ; 0xc180e854
101c3ac0 mov r2, r0
101c3ac2 movs r0, #1
101c3ac4 ldr r3, [r1, #8]
101c3ac6 cmp r2, r3
101c3ac8 bne #0x101c3ad0
101c3aca movs r2, #0
101c3acc str r2, [r1, #8]
101c3ace bx lr
101c3ad0 movs r0, #0
101c3ad2 bx lr
101c3ad4 ldr r1, [pc, #0xd8] ; 0xc180e854
101c3ad6 ldrb r1, [r1]
101c3ad8 strb r1, [r0]
101c3ada bx lr
101c3adc push {r4, lr}
101c3ade mov r4, r0
101c3ae0 ldr r0, [pc, #0xd0] ; 0xc1d89694
101c3ae2 adds r0, #0x34
101c3ae4 bl #0x10172f44
101c3ae8 ldr r1, [pc, #0xc8] ; 0xc1d89694
101c3aea movs r2, #0x48
101c3aec mov r0, r4
101c3aee adds r1, #0x40
101c3af0 blx #0x10172fb4
101c3af4 ldr r0, [pc, #0xbc] ; 0xc1d89694
101c3af6 pop.w {r4, lr}
101c3afa adds r0, #0x34
101c3afc b.w #0x10172f3e
101c3b00 cmp r0, #0
101c3b02 beq #0x101c3b18
101c3b04 ldr r1, [pc, #0xa8] ; 0xc180e854
101c3b06 ldr r2, [r1, #0x14]
101c3b08 cbz r2, #0x101c3b0c
101c3b0a add r0, r2
101c3b0c str r0, [r1, #0x14]
101c3b0e ldr r0, [pc, #0xa4] ; 0xc1d89694
101c3b10 movw r1, #0x100
101c3b14 b.w #0x10172e60
101c3b18 bx lr
101c3b1a ldr r2, [pc, #0x94] ; 0xc180e854
101c3b1c strb r0, [r2, #1]
101c3b1e ldr r0, [pc, #0x94] ; 0xc1d89694
101c3b20 str r1, [r2, #0xc]
101c3b22 movw r1, #0x200
101c3b26 b.w #0x10172e60
101c3b2a mov r1, r0
101c3b2c ldr r0, [pc, #0x84] ; 0xc1d89694
101c3b2e movs r2, #9
101c3b30 adds r0, #0xa8
101c3b32 push {r4, lr}
101c3b34 blx #0x1017306c
101c3b38 pop.w {r4, lr}
101c3b3c ldr r0, [pc, #0x74] ; 0xc1d89694
101c3b3e movs r1, #0x20
101c3b40 b.w #0x10172e60
101c3b44 ldrb r2, [r0]
101c3b46 ldr r0, [pc, #0x68] ; 0xc180e854
101c3b48 strb r2, [r0, #2]
101c3b4a str r1, [r0, #0x10]
101c3b4c movw r1, #0x400
101c3b50 ldr r0, [pc, #0x60] ; 0xc1d89694
101c3b52 b.w #0x10172e60
101c3b56 push {r4, r5}
101c3b58 ldm.w r0, {r1, r2, r3, r4}
101c3b5c ldr r0, [pc, #0x54] ; 0xc1d89694
101c3b5e adds r0, #0x98
101c3b60 stm.w r0, {r1, r2, r3, r4}
101c3b64 pop {r4, r5}
101c3b66 subs r0, #0x98
101c3b68 movw r1, #0x800
101c3b6c b.w #0x10172e60
101c3b70 ldr r1, [r0]
101c3b72 ldr r0, [pc, #0x3c] ; 0xc180e854
101c3b74 str r1, [r0, #0x1c]
101c3b76 movw r1, #0x1000
101c3b7a ldr r0, [pc, #0x38] ; 0xc1d89694
101c3b7c b.w #0x10172e60
101c3b80 ldr r0, [pc, #0x30] ; 0xc1d89694
101c3b82 movw r1, #0x2000
101c3b86 b.w #0x10172e60
101c3b8a ldr r0, [pc, #0x28] ; 0xc1d89694
101c3b8c movw r1, #0x4000
101c3b90 b.w #0x10172e60
101c3b94 ldr r1, [pc, #0x18] ; 0xc180e854
101c3b96 ldr r1, [r1, #0x18]
101c3b98 ldr r1, [r1, #0x24]
101c3b9a bx r1
101c3b9c ldr r1, [pc, #0x10] ; 0xc180e854
101c3b9e ldr r1, [r1, #0x18]
101c3ba0 ldr r1, [r1, #0x28]
101c3ba2 bx r1
101c3ba4 ldr r1, [pc, #8] ; 0xc180e854
101c3ba6 ldr r1, [r1, #0x18]
101c3ba8 ldr r1, [r1, #0x2c]
101c3baa bx r1
101c3bac .byte 0xdf, 0xff
101c3bae pop {r1, r2, r4, r5, r6, r7}
101c3bb0 .byte 0x54, 0xe8
101c3bb2 stm r1!, {r7}
101c3bb4 str r6, [sp, #0x250]
101c3bb6 stm r1!, {r3, r4, r6, r7}
101c3bb8 movs r1, r0
101c3bba orrs r1, r1
101c3bbc subs r0, #0x59
101c3bbe asrs r4, r3, #0x20
101c3bc0 ldrb r7, [r6, #0x1d]
101c3bc2 movs r5, r0
101c3bc4 subs r0, #0x83
101c3bc6 asrs r4, r3, #0x20
101c3bc8 str r2, [r0, #0x14]
101c3bca strh r4, [r6, r5]
101c3bcc ldr r5, [pc, #0x1d8] ; 0x2100d304
101c3bce ldrb r4, [r6, #1]
101c3bd0 movs r0, r0
101c3bd2 movs r0, r0
101c3bd4 subs r1, #0xa3
101c3bd6 asrs r4, r3, #0x20
101c3bd8 subs r1, #0xeb
101c3bda asrs r4, r3, #0x20
101c3bdc push {r4, r5, r6, r7, lr}
101c3bde sub sp, #0x1c
101c3be0 mov r4, r0
101c3be2 movs r5, r2
101c3be4 mov r7, r1
101c3be6 mov.w r6, #0
101c3bea mov.w r0, #1
101c3bee str r6, [sp, #0x10]
101c3bf0 str r0, [sp, #4]
101c3bf2 beq #0x101c3c02
101c3bf4 movs r0, #0x41
101c3bf6 mov r1, r2
101c3bf8 str r0, [sp, #4]
101c3bfa add r0, sp, #0x14
101c3bfc bl #0x101b11de
101c3c00 b #0x101c3c06
101c3c02 strb.w r6, [sp, #0x14]
101c3c06 mov r0, sp
101c3c08 str r7, [sp, #8]
101c3c0a str r4, [sp]
101c3c0c blx #0x10035ebc
101c3c10 str r6, [r4, #8]
101c3c12 cmp r5, #0
101c3c14 strd r0, r7, [r4]
101c3c18 beq #0x101c3c24
101c3c1a add.w r0, r4, #0xc
101c3c1e mov r1, r5
101c3c20 bl #0x101b11de
101c3c24 add sp, #0x1c
101c3c26 pop {r4, r5, r6, r7, pc}
101c3c28 push {r4, r5, r6, lr}
101c3c2a mov r4, r0
101c3c2c ldr r0, [r0]
101c3c2e mov r5, r1
101c3c30 blx #0x100363f4
101c3c34 str r5, [r4, #8]
101c3c36 pop {r4, r5, r6, pc}
101c3c38 ldr r0, [r0]
101c3c3a b.w #0x10036468
101c3c3e movs r0, r0
101c3c40 push.w {r4, r5, r6, r7, r8, lr}
101c3c44 sub sp, #0x28
101c3c46 mov r4, r0
101c3c48 mov.w r6, #0
101c3c4c mov r8, r2
101c3c4e movs r5, r3
101c3c50 mov r7, r1
101c3c52 str r6, [sp, #0x18]
101c3c54 mov.w r0, #1
101c3c58 str r0, [sp, #4]
101c3c5a beq #0x101c3c6a
101c3c5c movs r0, #0x41
101c3c5e mov r1, r3
101c3c60 str r0, [sp, #4]
101c3c62 add r0, sp, #0x1c
101c3c64 bl #0x101b11de
101c3c68 b #0x101c3c6e
101c3c6a strb.w r6, [sp, #0x1c]
101c3c6e mov r0, sp
101c3c70 str r7, [sp, #8]
101c3c72 str r4, [sp]
101c3c74 strd r8, r6, [sp, #0xc]
101c3c78 blx #0x10035ee0
101c3c7c stm.w r4, {r0, r7, r8}
101c3c80 cmp r5, #0
101c3c82 beq #0x101c3c8e
101c3c84 add.w r0, r4, #0xc
101c3c88 mov r1, r5
101c3c8a bl #0x101b11de
101c3c8e add sp, #0x28
101c3c90 pop.w {r4, r5, r6, r7, r8, pc}
101c3c94 push.w {r4, r5, r6, r7, r8, lr}
101c3c98 mov r5, r1
101c3c9a mov r4, r0
101c3c9c ldr r0, [r0]
101c3c9e blx #0x10036494
101c3ca2 cbz r5, #0x101c3cc6
101c3ca4 ldr r6, [pc, #0x30] ; 0xffd70000
101c3ca6 ldr r0, [r4]
101c3ca8 blx #0x10036024
101c3cac mov r7, r0
101c3cae movs r0, #1
101c3cb0 blx #0x10036094
101c3cb4 cmp r7, r6
101c3cb6 beq #0x101c3ca6
101c3cb8 ldr r1, [r4, #4]
101c3cba add.w r3, r4, #0xc
101c3cbe mov r2, r5
101c3cc0 mov r0, r4
101c3cc2 bl #0x101c3c40
101c3cc6 ldr r0, [r4]
101c3cc8 pop.w {r4, r5, r6, r7, r8, lr}
101c3ccc b.w #0x10036418
101c3cd0 ldr r0, [r0]
101c3cd2 b.w #0x10036490
101c3cd6 movs r0, r0
101c3cd8 movs r0, r0
101c3cda .byte 0xd7, 0xff
101c3cdc push {r4, r5, r6, lr}
101c3cde ldr r5, [pc, #0x90] ; 0xc18899c8
101c3ce0 mov r4, r0
101c3ce2 ldr r0, [r5]
101c3ce4 cbnz r0, #0x101c3cf0
101c3ce6 movs r0, #8
101c3ce8 bl #0x101db7b0
101c3cec movs r0, #1
101c3cee str r0, [r5]
101c3cf0 ldr r1, [pc, #0x80] ; 0xc20b0248
101c3cf2 cbz r4, #0x101c3cf8
101c3cf4 ldrb r0, [r1, r4]
101c3cf6 pop {r4, r5, r6, pc}
101c3cf8 ldr r0, [r1]
101c3cfa pop {r4, r5, r6, pc}
101c3cfc ldr r2, [pc, #0x74] ; 0xc20b0248
101c3cfe strb r1, [r2, r0]
101c3d00 ldr r0, [pc, #0x74] ; 0x43f0011
101c3d02 movs r1, #8
101c3d04 b.w #0x101db7f2
101c3d08 ldr r0, [pc, #0x68] ; 0xc20b0248
101c3d0a bx lr
101c3d0c push {r4, lr}
101c3d0e movs r4, #8
101c3d10 mov r0, r4
101c3d12 bl #0x1009b8f0
101c3d16 ldrd r1, r2, [r0, #8]
101c3d1a mov r0, r4
101c3d1c pop.w {r4, lr}
101c3d20 b.w #0x101db4e4
101c3d24 movs r0, #8
101c3d26 b.w #0x101db3d6
101c3d2a push {r4, lr}
101c3d2c ldr r2, [pc, #0x4c] ; 0x1fffc
101c3d2e movs r4, #1
101c3d30 ldr r1, [pc, #0x4c] ; 0x112b7280
101c3d32 ldr r0, [pc, #0x40] ; 0xc20b0248
101c3d34 blx #0x1017306c
101c3d38 bl #0x1009b7a2
101c3d3c mov r0, r4
101c3d3e pop {r4, pc}
101c3d40 ldr r0, [pc, #0x38] ; 0x1fffc
101c3d42 bx lr
101c3d44 push {r4, r5, r6, lr}
101c3d46 movs r0, #8
101c3d48 bl #0x101db3d6
101c3d4c movs r4, r0
101c3d4e bne #0x101c3d6a
101c3d50 ldr r1, [pc, #0x28] ; 0x1fffc
101c3d52 ldr r0, [pc, #0x20] ; 0xc20b0248
101c3d54 bl #0x10172f6c
101c3d58 ldr r1, [pc, #0x18] ; 0xc20b0248
101c3d5a movs r5, #0x15
101c3d5c movs r3, #0x96
101c3d5e movs r2, #0xf
101c3d60 movs r0, #0x10
101c3d62 strb r5, [r1]
101c3d64 strb r3, [r1, #1]
101c3d66 strb r2, [r1, #2]
101c3d68 strb r0, [r1, #3]
101c3d6a mov r0, r4
101c3d6c pop {r4, r5, r6, pc}
101c3d6e movs r0, r0
101c3d70 ldr r1, [sp, #0x320]
101c3d72 stm r1!, {r3, r7}
101c3d74 lsls r0, r1, #9
101c3d76 stm r2!, {r0, r1, r3}
101c3d78 movs r1, r2
101c3d7a lsls r7, r7, #0x10
101c3d7c .byte 0xfc, 0xff
101c3d7e movs r1, r0
101c3d80 strb r0, [r0, #0xa]
101c3d82 asrs r3, r5, #4
101c3d84 push {r2, r3, r4, r5, r6, lr}
101c3d86 mov r5, r1
101c3d88 mov r4, r0
101c3d8a mov r0, sp
101c3d8c bl #0x101f3e2c
101c3d90 movs r2, #0
101c3d92 mov r1, sp
101c3d94 add.w r0, r4, #0x18
101c3d98 bl #0x101f3e46
101c3d9c add.w r1, r5, r5, lsl #3
101c3da0 add.w r1, r1, r5, lsl #4
101c3da4 cmp.w r0, r1, lsl #2
101c3da8 blo #0x101c3db4
101c3daa movs r1, #0
101c3dac str r1, [r4, #0x18]
101c3dae movs r0, #1
101c3db0 str r1, [r4, #0x1c]
101c3db2 pop {r2, r3, r4, r5, r6, pc}
101c3db4 movs r0, #0
101c3db6 pop {r2, r3, r4, r5, r6, pc}
101c3db8 push.w {r4, r5, r6, r7, r8, sb, sl, fp, lr}
101c3dbc sub sp, #0x44
101c3dbe mov r5, r1
101c3dc0 ldrd r0, r1, [r0]
101c3dc4 mov r8, r3
101c3dc6 mov sl, r2
101c3dc8 movs r3, #8
101c3dca movw r6, #0x357
101c3dce movw ip, #0x2b3
101c3dd2 movw r2, #0x4b98
101c3dd6 ldr r7, [pc, #0x3f8] ; 0x13b08
101c3dd8 addw r1, r1, #0x50c
101c3ddc str r1, [sp, #0x34]
101c3dde movs r4, #0
101c3de0 add r7, r5
101c3de2 str r7, [sp, #0x2c]
101c3de4 ldrb r1, [r0]
101c3de6 mov r7, r4
101c3de8 str r4, [sp, #0x20]
101c3dea ldrb.w lr, [sl, #0x3a]
101c3dee smulbb r6, r1, r6
101c3df2 smulbb ip, r1, ip
101c3df6 add.w r1, r2, r6, lsl #3
101c3dfa add.w r2, r3, ip, lsl #2
101c3dfe mov r3, r4
101c3e00 add r1, r0
101c3e02 add r0, r2
101c3e04 str r0, [sp, #0x30]
101c3e06 movs r2, #0
101c3e08 strd r1, lr, [sp, #0x24]
101c3e0c movs r0, #7
101c3e0e mov r1, r2
101c3e10 bl #0x101b2324
101c3e14 ldr r0, [r5, #0x4c]
101c3e16 add.w r6, r8, #0x1000
101c3e1a adds r0, r0, #1
101c3e1c str r0, [r5, #0x4c]
101c3e1e ldr r2, [r5, #0x50]
101c3e20 ldrb.w r1, [sl, #0x36]
101c3e24 udiv r3, r0, r2
101c3e28 cmp r1, #1
101c3e2a mls sb, r2, r3, r0
101c3e2e beq #0x101c3e34
101c3e30 mov fp, r4
101c3e32 b #0x101c3f02
101c3e34 ldr r0, [sp, #0x24]
101c3e36 mov.w fp, #1
101c3e3a ldr.w r2, [r6, #0xcc8]
101c3e3e ldrsh.w r1, [r0, #0x6e]
101c3e42 cmp r1, r2
101c3e44 blt #0x101c3f02
101c3e46 ldr r1, [sp, #0x28]
101c3e48 movw lr, #0x2710
101c3e4c ldr.w ip, [r6, #0xcbc]
101c3e50 add.w r0, r8, r1, lsl #2
101c3e54 ldr r1, [sp, #0x30]
101c3e56 add.w r0, r0, #0x1000
101c3e5a ldr.w r3, [r0, #0xdb0]
101c3e5e ldr.w r2, [r0, #0xdcc]
101c3e62 ldr.w r0, [r6, #0xcb8]
101c3e66 ldrh r1, [r1, #0x18]
101c3e68 mul r2, r2, ip
101c3e6c muls r3, r0, r3
101c3e6e mul r1, r1, lr
101c3e72 str r1, [sp, #0x3c]
101c3e74 strd r2, r3, [sp, #4]
101c3e78 ldr r1, [sp, #0x24]
101c3e7a movw r2, #0x22f4
101c3e7e add r2, r8
101c3e80 ldrh.w r0, [r1, #0x68]
101c3e84 str r2, [sp]
101c3e86 bl #0x101dead6
101c3e8a ldr r2, [sp]
101c3e8c mov.w lr, #0
101c3e90 ldr r3, [sp, #8]
101c3e92 ldr r1, [sp, #0x3c]
101c3e94 ldr.w r0, [r2, r0, lsl #2]
101c3e98 ldr r2, [sp, #4]
101c3e9a umull r3, ip, r3, r0
101c3e9e umull r2, r0, r2, r0
101c3ea2 subs r1, r1, r3
101c3ea4 sbcs.w lr, lr, ip
101c3ea8 blo #0x101c3ecc
101c3eaa ldr r1, [sp, #0x3c]
101c3eac subs r1, r2, r1
101c3eae sbcs r0, r0, #0
101c3eb2 blo #0x101c3ecc
101c3eb4 lsr.w r1, sb, #5
101c3eb8 movs r0, #1
101c3eba add.w r1, r5, r1, lsl #2
101c3ebe and r3, sb, #0x1f
101c3ec2 ldr r2, [r1, #0x5c]
101c3ec4 lsls r0, r3
101c3ec6 orrs r2, r0
101c3ec8 str r2, [r1, #0x5c]
101c3eca b #0x101c3ee2
101c3ecc lsr.w r1, sb, #5
101c3ed0 and r3, sb, #0x1f
101c3ed4 add.w r0, r5, r1, lsl #2
101c3ed8 movs r1, #1
101c3eda ldr r2, [r0, #0x5c]
101c3edc lsls r1, r3
101c3ede bics r2, r1
101c3ee0 str r2, [r0, #0x5c]
101c3ee2 movs r1, #1
101c3ee4 add.w r0, r5, #0x5c
101c3ee8 bl #0x101c4654
101c3eec ldrd r1, r2, [r5, #0x4c]
101c3ef0 str r0, [r5, #0x58]
101c3ef2 cmp r1, r2
101c3ef4 blo #0x101c3f18
101c3ef6 ldr r1, [r5, #0x54]
101c3ef8 cmp r0, r1
101c3efa blo #0x101c3f18
101c3efc movs r4, #4
101c3efe movs r7, #3
101c3f00 b #0x101c3f18
101c3f02 lsr.w r1, sb, #5
101c3f06 movs r0, #1
101c3f08 add.w r1, r5, r1, lsl #2
101c3f0c and r3, sb, #0x1f
101c3f10 ldr r2, [r1, #0x5c]
101c3f12 lsls r0, r3
101c3f14 bics r2, r0
101c3f16 str r2, [r1, #0x5c]
101c3f18 ldr r0, [sp, #0x2c]
101c3f1a ldr r1, [sp, #0x34]
101c3f1c ldr r0, [r0, #0x18]
101c3f1e ldr r1, [r1, #0x10]
101c3f20 cmp r1, r0
101c3f22 bhs #0x101c3f28
101c3f24 subs r1, r0, r1
101c3f26 b #0x101c3f2a
101c3f28 subs r1, r1, r0
101c3f2a movs r2, #0x64
101c3f2c muls r1, r2, r1
101c3f2e cbz r0, #0x101c3f36
101c3f30 udiv r1, r1, r0
101c3f34 b #0x101c3f38
101c3f36 movs r1, #0x64
101c3f38 ldr.w r2, [r6, #0xccc]
101c3f3c cmp.w fp, #0
101c3f40 mov lr, r1
101c3f42 mov.w r0, #0x64
101c3f46 beq #0x101c3f5e
101c3f48 ldr.w ip, [sp, #0x28]
101c3f4c add.w r3, r8, ip, lsl #2
101c3f50 add.w r3, r3, #0x1000
101c3f54 ldr.w r3, [r3, #0xd5c]
101c3f58 muls r3, r2, r3
101c3f5a udiv r2, r3, r0
101c3f5e cmp lr, r2
101c3f60 blo #0x101c3f68
101c3f62 movs r7, #1
101c3f64 orr r4, r4, #1
101c3f68 ldr r1, [sp, #0x2c]
101c3f6a ldrsh.w r2, [r1, #6]
101c3f6e ldr r1, [sp, #0x34]
101c3f70 ldrsh.w r1, [r1, #0x24]
101c3f74 cmp r2, r1
101c3f76 ble #0x101c3f7c
101c3f78 subs r2, r2, r1
101c3f7a b #0x101c3f7e
101c3f7c subs r2, r1, r2
101c3f7e ldr.w r1, [r6, #0xcd0]
101c3f82 cmp.w fp, #0
101c3f86 beq #0x101c3f9e
101c3f88 ldr.w ip, [sp, #0x28]
101c3f8c add.w r3, r8, ip, lsl #2
101c3f90 add.w r3, r3, #0x1000
101c3f94 ldr.w r3, [r3, #0xd78]
101c3f98 muls r3, r1, r3
101c3f9a udiv r1, r3, r0
101c3f9e cmp r2, r1
101c3fa0 blo #0x101c3fa8
101c3fa2 movs r7, #2
101c3fa4 orr r4, r4, #2
101c3fa8 ldr r1, [sp, #0x2c]
101c3faa ldr r3, [sp, #0x30]
101c3fac ldr r1, [r1, #0x1c]
101c3fae ldr r3, [r3]
101c3fb0 cmp r3, r1
101c3fb2 bhs #0x101c3fb8
101c3fb4 subs r3, r1, r3
101c3fb6 b #0x101c3fba
101c3fb8 subs r3, r3, r1
101c3fba mov.w ip, #0x64
101c3fbe mul r3, r3, ip
101c3fc2 cbz r1, #0x101c3fca
101c3fc4 udiv r3, r3, r1
101c3fc8 b #0x101c3fcc
101c3fca movs r3, #0x64
101c3fcc cmp.w fp, #0
101c3fd0 beq #0x101c3ff0
101c3fd2 ldr.w ip, [sp, #0x28]
101c3fd6 ldr.w r1, [r6, #0xd20]
101c3fda add.w ip, r8, ip, lsl #2
101c3fde add.w ip, ip, #0x1000
101c3fe2 ldr.w ip, [ip, #0xd94]
101c3fe6 mul ip, ip, r1
101c3fea udiv r0, ip, r0
101c3fee b #0x101c3ff4
101c3ff0 ldr.w r0, [r6, #0xd1c]
101c3ff4 cmp r3, r0
101c3ff6 blo #0x101c3ffe
101c3ff8 movs r7, #4
101c3ffa orr r4, r4, #8
101c3ffe .byte 0x9a, 0xf8
