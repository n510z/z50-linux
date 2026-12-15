#include "start.h"
#include <strings.h>
#include <dlfcn.h>
#include "surface.h"
// Minimal read-only HTML view. libxml2 is loaded on the first document.
// Keep the full, sandboxed WebKit browser for interactive pages.
typedef struct Node {
    void *priv;int type;const char *name;struct Node *child,*last,*parent,*next,*prev;
    void *doc,*ns;const char *content;
} Node;
static void *(*htmlread)(const char*,int,const char*,const char*,int);
static Node *(*rootnode)(void*);
static char *(*prop)(Node*,const char*),*(*resolve)(const char*,const char*);
static void (*freedoc)(void*),(*release)(void*);
static int n,top,editing=1,done,fd=-1;
static pid_t proc;
static char addr[1024],url[1024],prev[1024],msg[256]="Адрес сайта · Enter";
static char rows[800][256],links[800][1024],html[524289];
static size_t used;
static int http(const char *s){return !strncasecmp(s,"https://",8)||!strncasecmp(s,"http://",7);}
static void parse(Node *node,int dep,const char *link){
    if(dep>48)return;
    for(;node&&n<800;node=node->next){
        if(node->type==3&&node->content){
            const char *s=node->content;
            while(*s&&n<800){
                while(*s&&(unsigned char)*s<=32)s++;
                if(!*s)break;
                int k=0;
                for(int i=0;*s&&i<53;i++){
                    if((unsigned char)*s<=32){rows[n][k++]=' ';while(*s&&(unsigned char)*s<=32)s++;}
                    else{rows[n][k++]=*s++;while(((unsigned char)*s&192)==128&&k<245)rows[n][k++]=*s++;}
                }
                rows[n][k]=0;
                snprintf(links[n],1024,"%s",link?link:"");n++;
            }
        }else if(node->type==1){
            const char *t=node->name;
            if(!strcasecmp(t,"script")||!strcasecmp(t,"style")||!strcasecmp(t,"head")||!strcasecmp(t,"svg"))continue;
            char *dest=NULL;
            if(!strcasecmp(t,"a")){
                char *href=prop(node,"href");
                if(href){dest=resolve(href,url);release(href);}
            }
            parse(node->child,dep+1,dest&&http(dest)&&strlen(dest)<1024?dest:link);
            if(dest)release(dest);
        }
    }
}
static void render_page(void){
    if(!htmlread){
        void *lib=dlopen("libxml2.so.2",RTLD_NOW);
        if(!lib)return;
        htmlread=dlsym(lib,"htmlReadMemory");rootnode=dlsym(lib,"xmlDocGetRootElement");
        prop=dlsym(lib,"xmlGetProp");resolve=dlsym(lib,"xmlBuildURI");freedoc=dlsym(lib,"xmlFreeDoc");
        void (**ptr)(void*)=dlsym(lib,"xmlFree");if(ptr)release=*ptr;
    }
    strcpy(msg,"Откройте в WebKit");
    if(!htmlread||!rootnode||!prop||!resolve||!freedoc||!release)return;
    void *doc=htmlread(html,(int)used,url,"UTF-8",1|32|64|2048);
    if(doc){parse(rootnode(doc),0,NULL);freedoc(doc);}
    if(n)snprintf(msg,sizeof(msg),"Строки  %d",n);
}
static void cancel(void){
    if(fd>=0){close(fd);fd=-1;if(proc>0){kill(proc,SIGTERM);waitpid(proc,NULL,0);}}
}
static int textmode;
static void paint(void);
static void launching(const char *title){
    snprintf(msg,sizeof(msg),"Запуск %s…",title);
    paint();XSync(d,False);
}
static int is_google(const char *s){
    if(!strncasecmp(s,"https://",8))s+=8;
    else if(!strncasecmp(s,"http://",7))s+=7;
    if(!strncasecmp(s,"www.",4))s+=4;
    return !strncasecmp(s,"google.com",10)&&(!s[10]||s[10]=='/'||s[10]=='?');
}
static void webkit(const char *s){
    char safe[sizeof(addr)];
    snprintf(safe,sizeof(safe),"%s",s);
    cancel();
    launching("WebKit");
    execl("/usr/bin/nice","nice","-n","5","python3","-B","/opt/z50/browser.py","--page",safe,(char*)0);
    _exit(2);
}
static void go(const char *dest){
    if(!*dest)return;
    char tmp[1024];int len;
    if(!strcasecmp(dest,"google"))dest="https://www.google.com/";
    if(!http(dest)&&(!strchr(dest,'.')||strchr(dest,' '))&&!strchr(dest,':')&&strcmp(dest,"localhost")){
        len=snprintf(tmp,sizeof(tmp),"https://www.google.com/search?q=");
        for(const unsigned char *s=(const unsigned char *)dest;*s;s++){
            if(len>1020){strcpy(msg,"Слишком длинный запрос");return;}
            if((*s>='a'&&*s<='z')||(*s>='A'&&*s<='Z')||(*s>='0'&&*s<='9'))tmp[len++]=*s;
            else len+=snprintf(tmp+len,4,"%%%02X",(unsigned int)*s);
        }
        tmp[len]=0;
    }else len=snprintf(tmp,sizeof(tmp),"%s%s",http(dest)?"":"https://",dest);
    if(len<=0||len>=1024||strpbrk(tmp," \r\n\t")){strcpy(msg,"Проверьте адрес");return;}
    if(!textmode){
        if(is_google(tmp))webkit(tmp);
        if(access("/usr/bin/netsurf-gtk",X_OK)==0 && access("/opt/z50/surf",X_OK)==0){
            cancel();
            launching("NetSurf");
            execl("/opt/z50/surf","surf",tmp,(char*)0);
        }
        webkit(tmp);
    }
    cancel();int pipefd[2];if(pipe2(pipefd,O_CLOEXEC))return;
    strcpy(prev,url);strcpy(url,tmp);strcpy(addr,tmp);n=top=editing=0;used=0;
    strcpy(msg,"Загрузка…");
    proc=fork();
    if(!proc){
        dup2(pipefd[1],1);close(pipefd[0]);close(pipefd[1]);
        execl("/usr/bin/curl","curl","-q","-fsSL","--proto","=http,https","--proto-redir","=http,https",
              "--max-redirs","4","--max-time","15","--max-filesize","524288","--",url,(char*)0);_exit(1);
    }
    close(pipefd[1]);fd=pipefd[0];if(proc<0)cancel();
}
static void paint(void){
    box(0,0,W,H,bg);button(8,6,66,"‹",0);box(80,6,394,40,white);
    size_t z=strlen(addr);char tmp[1028];snprintf(tmp,sizeof(tmp),"%s%s",z>36?addr+z-36:addr,editing?"|":"");
    label(90,34,375,ink,tmp,0);button(480,6,65,"ОК",1);button(551,6,92,"WebKit",0);
    if(!n){
        label(24,104,600,teal,"Z50 Web · адрес сайта или поиск Google",1);
        label(24,148,600,ink,"Сайты в NetSurf · Google и сложные страницы в WebKit",0);
        label(24,190,600,muted,"Для быстрого поиска введите запрос и нажмите ОК.",0);
        button(24,218,150,"Google",1);button(184,218,198,textmode?"✓ Только текст":"Только текст",textmode);
        button(392,218,144,"NetSurf",0);
    }
    for(int i=0;i<8&&i+top<n;i++){
        int j=top+i;label(16,77+i*30,618,*links[j]?teal:ink,rows[j],*links[j]!=0);
    }
    button(8,317,150,"Клавиатура",0);label(166,343,280,muted,msg,0);
    button(460,317,86,"  ↑",top>0);button(552,317,86,"  ↓",top+8<n);
    XSetWindowBackgroundPixmap(d,win,buf);XCopyArea(d,buf,win,gc,0,0,W,H,0,0);XFlush(d);
}
static void page(int dy){int last=n>8?n-8:0;top+=dy;if(top<0)top=0;if(top>last)top=last;}
int main(int argc,char **argv){
    init_window("Z50 Web");
    if(argc>1&&!strcmp(argv[1],"--text"))textmode=1;
    if(argc>1&&http(argv[1]))go(argv[1]);
    paint();XSync(d,False);mark("reader-ready");
    if(argc>1&&!strcmp(argv[1],"--probe")){
        strcpy(url,"https://example.org/");
        strcpy(html,"<html><body>Hi <a href='/demo'>test</a></body></html>");used=strlen(html);
        render_page();paint();if(n==2&&!strcmp(links[1],"https://example.org/demo")){puts("READER-PASS");return 0;}return 2;
    }
    while(!done){
        struct pollfd pf[2]={{ConnectionNumber(d),POLLIN,0},{fd,POLLIN,0}};
        if(!XPending(d)&&poll(pf,2,-1)<0)continue;
        if(pf[1].revents){
            ssize_t got=read(fd,html+used,sizeof(html)-used);
            if(got>0)used+=got;
            if(used==sizeof(html)){cancel();strcpy(msg,"Страница > 512 КБ");paint();}
            else if(got<=0){
                int st=1;close(fd);fd=-1;waitpid(proc,&st,0);
                if(st||!used){
                    int code=WIFEXITED(st)?WEXITSTATUS(st):-1;
                    strcpy(msg,code==6?"Нет DNS · Wi-Fi":code==60?"Проверьте часы и TLS":code==28?"Сайт не ответил":code==63?"Страница > 512 КБ":"Ошибка загрузки");
                }else render_page();
                paint();
            }
        }
        while(XPending(d)){
            XEvent e;XNextEvent(d,&e);
            if(e.type==ClientMessage&&(Atom)e.xclient.data.l[0]==closemsg)done=1;
            if(e.type==KeyPress){
                KeySym k;char b[10];int l=XLookupString(&e.xkey,b,sizeof(b),&k,NULL);
                if(k==XK_Escape)done=1;
                else if(k==XK_Return)go(addr);
                else if(k==XK_BackSpace){if(*addr)addr[strlen(addr)-1]=0;editing=1;}
                else if(k==XK_Down||k==XK_Page_Down)page(8);
                else if(k==XK_Up||k==XK_Page_Up)page(-8);
                else if(l==1&&*b>=32&&strlen(addr)<1023){if(!editing)*addr=0;editing=1;strncat(addr,b,1);}
            }else if(e.type==ButtonPress){
                int x=e.xbutton.x,y=e.xbutton.y;
                if(e.xbutton.button==4)page(-2);else if(e.xbutton.button==5)page(2);
                else if(e.xbutton.button!=1)continue;
                else if(y<50){
                    if(x<75)go(prev);
                    else if(x<475){*addr=0;editing=1;}
                    else if(x<550)go(addr);
                    else{
                        webkit(addr);
                    }
                }else if(!n&&y>=218&&y<258){
                    if(x>=24&&x<174)webkit("https://www.google.com/");
                    else if(x>=392&&x<536){if(access("/usr/bin/netsurf-gtk",X_OK)==0){cancel();launching("NetSurf");execl("/opt/z50/surf","surf","https://www.google.com/",(char*)0);}strcpy(msg,"NetSurf недоступен");}
                    else if(x>=184&&x<382){textmode=!textmode;strcpy(msg,textmode?"Текст и ссылки":"Страницы с CSS");}
                }else if(y>=313){
                    if(x<160){if(fork()==0){execl("/opt/z50/keys","keys",(char*)0);_exit(1);}}
                    else if(x>460)page(x<550?-8:8);
                }else if(y>=55&&y<295){
                    int j=top+(y-55)/30;if(j<n&&*links[j])go(links[j]);
                }
            }else continue;
            paint();
        }
    }
    cancel();XCloseDisplay(d);return 0;
}
