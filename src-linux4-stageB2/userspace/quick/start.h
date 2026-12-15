/* Linux ARM EABI, soft-float, shared glibc. No crt objects in the desktop.
 * Preserve rtld's finalizer. The argc, argv and stack_end slots match ARM crt1. */
__asm__(".arm\n.global _start\n.type _start,%function\n_start:\n"
        "mov fp,#0\nmov lr,#0\npop {r1}\nmov r2,sp\npush {r2}\npush {r0}\n"
        "mov r3,#0\npush {r3}\nldr r0,=main\nbl __libc_start_main\nbl abort\n.ltorg\n");

static void mark(const char *event){
    struct timespec t;
    clock_gettime(CLOCK_BOOTTIME,&t);
    fprintf(stderr,"stage=v4.%s uptime=%ld.%03ld\n",event,(long)t.tv_sec,t.tv_nsec/1000000);
}
