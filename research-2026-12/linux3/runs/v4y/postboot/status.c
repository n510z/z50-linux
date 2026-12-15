#define main media_main
#include "../../../userspace/quick/media.c"
#undef main
static int pairfd[2];
static void feed(const char *s){
    if(socketpair(AF_UNIX,SOCK_STREAM,0,pairfd))exit(10);
    fd=pairfd[0];timeout=0;playing=0;
    if(write(pairfd[1],s,strlen(s))!=(ssize_t)strlen(s))exit(11);
    close(pairfd[1]);update();
}
int main(void){
    feed("TOTAL 76676 0\nTIMEOUT\n");
    if(!timeout||fd!=-1||duration!=76676||!strstr(msg,"Декодер"))return 12;
    puts(msg);
    feed("TOTAL 76676 0\n");
    update();
    if(!timeout||fd!=-1||!strstr(msg,"Нет ответа"))return 13;
    puts(msg);
    feed("END\n");
    if(timeout||fd!=-1||!strstr(msg,"Конец"))return 14;
    puts(msg);
    puts("ARM-CLIENT-PASS");return 0;
}
