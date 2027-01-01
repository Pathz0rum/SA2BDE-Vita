#include <psp2/kernel/sysmem.h>
#include <psp2/display.h>
#include <psp2/ctrl.h>
#include <psp2/appmgr.h>
#include <psp2/apputil.h>
#include <psp2/io/fcntl.h>
#include <psp2/io/stat.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>
#include "localized_files.h"
#define ROOT "ux0:data/sa2v/"
static char data_buf[16384];
static int from_settings(void) {
    char live[2048]={0}, args[1024]={0};
    SceAppUtilInitParam init={0}; SceAppUtilBootParam boot={0}; SceAppUtilAppEventParam event={0};
    if (sceAppUtilInit(&init,&boot)>=0) {
        if (sceAppUtilReceiveAppEvent(&event)>=0) sceAppUtilAppEventParseLiveArea(&event,live);
        sceAppUtilShutdown();
    }
    sceAppMgrGetAppParam(args);
    args[sizeof(args)-1]=live[sizeof(live)-1]=0;
    return strstr(live,"options") || strstr(args,"options");
}
static int read_file(const char *name,void *dst,size_t length) {
    FILE *fp=fopen(name,"rb"); if(!fp)return 0;
    size_t n=fread(dst,1,length,fp);fclose(fp);return n==length;
}
static int replace_file(const char *temp,const char *dest) {
    char backup[512];SceIoStat st;
    if(snprintf(backup,sizeof(backup),"%s.bak",dest)>=(int)sizeof(backup))return 0;
    sceIoRemove(backup);
    int had_old=sceIoGetstat(dest,&st)>=0;
    if(had_old && sceIoRename(dest,backup)<0)return 0;
    if(sceIoRename(temp,dest)<0){if(had_old)sceIoRename(backup,dest);return 0;}
    if(had_old)sceIoRemove(backup);
    return 1;
}
static void recover_config(void) {
    const char *cfg=ROOT "save/Config/UserConfig.cfg", *bak=ROOT "save/Config/UserConfig.cfg.bak";
    SceIoStat st;
    if(sceIoGetstat(cfg,&st)<0 && sceIoGetstat(bak,&st)>=0) sceIoRename(bak,cfg);
}
static char *find_text_language(char *config) {
    static const char attribute[]="Language=\"";
    for(char *p=config;(p=strstr(p,attribute));p+=sizeof(attribute)-1){
        if(p==config || isspace((unsigned char)p[-1])){
            char *value=p+sizeof(attribute)-1;
            if(value[0]>='0' && value[0]<='5' && value[1]=='\"')return value;
        }
    }
    return NULL;
}
static int get_language(void) {
    FILE *f=fopen(ROOT "save/Config/UserConfig.cfg","rb");
    if(!f)return 3;
    size_t n=fread(data_buf,1,sizeof(data_buf)-1,f);fclose(f);data_buf[n]=0;
    const char *s=find_text_language(data_buf);
    return s ? s[0]-'0' : 3;
}
static int set_language(int language) {
    const char *cfg=ROOT "save/Config/UserConfig.cfg",*tmp=ROOT "save/Config/UserConfig.cfg.tmp";
    FILE *f=fopen(cfg,"rb");if(!f)return 0;
    size_t n=fread(data_buf,1,sizeof(data_buf)-1,f);int bad=ferror(f)||!feof(f);fclose(f);
    if(bad)return 0;
    data_buf[n]=0;
    char *s=find_text_language(data_buf);if(!s)return 0;
    s[0]=(char)('0'+language);
    f=fopen(tmp,"wb");if(!f)return 0;
    bad=fwrite(data_buf,1,n,f)!=n; if(fclose(f))bad=1;
    if(bad){sceIoRemove(tmp);return 0;}
    return replace_file(tmp,cfg);
}
static int copy_file(const char *source,const char *dest) {
    char tmp[512];if(snprintf(tmp,sizeof(tmp),"%s.tmp",dest)>=(int)sizeof(tmp))return 0;
    FILE *in=fopen(source,"rb");if(!in)return 0;
    FILE *out=fopen(tmp,"wb");if(!out){fclose(in);return 0;}
    size_t n;int bad=0;
    while((n=fread(data_buf,1,sizeof(data_buf),in))>0)if(fwrite(data_buf,1,n,out)!=n){bad=1;break;}
    if(ferror(in))bad=1;
    fclose(in);if(fclose(out))bad=1;
    if(bad){sceIoRemove(tmp);return 0;}
    return replace_file(tmp,dest);
}
static int use_assets(int language) {
    const char mode=language==3?'f':'e';char marker=0;
    if(read_file(ROOT "language.active",&marker,1)&&marker==mode)return 1;
    FILE *m=fopen(ROOT "language.active","wb");if(!m)return 0;
    int badmark=fputc('-',m)==EOF;if(fclose(m))badmark=1;if(badmark)return 0;
    for(unsigned i=0;i<sizeof(localized_files)/sizeof(localized_files[0]);i++){
        char src[512],dst[512];
        if(snprintf(src,sizeof(src),ROOT "language/%s/%s",mode=='f'?"fr":"en",localized_files[i])>=(int)sizeof(src))return 0;
        if(snprintf(dst,sizeof(dst),ROOT "%s",localized_files[i])>=(int)sizeof(dst))return 0;
        if(!copy_file(src,dst))return 0;
    }
    m=fopen(ROOT "language.active","wb");if(!m)return 0;
    int bad=fputc(mode,m)==EOF;if(fclose(m))bad=1;return !bad;
}
int main(void) {
    static const char *const fr[]={"app0:de.self","app0:battle.self","app0:sa2.self","app0:settings.self"};
    static const char *const en[]={"app0:de_en.self","app0:battle_en.self","app0:sa2_en.self","app0:settings_en.self"};
    SceDisplayFrameBuf frame={.size=sizeof(frame),.pitch=960,.width=960,.height=544,.pixelformat=SCE_DISPLAY_PIXELFORMAT_A8B8G8R8};
    void *buffers[2];
    for(int i=0;i<2;i++){
        SceUID uid=sceKernelAllocMemBlock("Versions",SCE_KERNEL_MEMBLOCK_TYPE_USER_CDRAM_RW,0x200000,NULL);
        if(uid<0||sceKernelGetMemBlockBase(uid,&buffers[i])<0)return 1;
    }
    recover_config();
    char choice;int start=read_file(ROOT "edition.txt",&choice,1)&&choice>='0'&&choice<='3';
    int selected=start?choice-'0':0,language=get_language();
    /* Show the Settings card before loading the legacy settings executable.
     * This exposes the text/subtitle control when launched from LiveArea. */
    if(from_settings()){selected=3;start=0;}
    int last=-1,error=0,back=0;unsigned prev=~0u;
    for(;;){
        int page=language*5+(error?4:selected);
        if(last!=page){
            char path[32];snprintf(path,sizeof(path),"app0:l%d_%d.bin",language,error?4:selected);
            frame.base=buffers[back];if(!read_file(path,frame.base,960*544*4))return 2;
            if(sceDisplaySetFrameBuf(&frame,SCE_DISPLAY_SETBUF_NEXTFRAME)<0)return 3;
            back^=1;last=page;
        }
        sceDisplayWaitVblankStart();SceCtrlData pad={0};
        if(sceCtrlPeekBufferPositive(0,&pad,1)<1)continue;
        unsigned pressed=pad.buttons&~prev;prev=pad.buttons;
        if(error){if(pressed&SCE_CTRL_CIRCLE)error=0;continue;}
        if(pressed&SCE_CTRL_LEFT)selected=(selected+3)%4;
        if(pressed&SCE_CTRL_RIGHT)selected=(selected+1)%4;
        if(pressed&SCE_CTRL_TRIANGLE){int next=(language+1)%6;if(set_language(next))language=next;else error=1;}
        if(start||(pressed&SCE_CTRL_CROSS)){
            start=0;char probe;
            if(read_file(selected==3?ROOT "set.cfg":ROOT "run.cfg",&probe,1)&&use_assets(language))
                sceAppMgrLoadExec(language==3?fr[selected]:en[selected],NULL,NULL);
            error=1;
        }
    }
}
