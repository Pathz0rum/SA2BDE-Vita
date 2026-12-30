#include <psp2/kernel/sysmem.h>
#include <psp2/display.h>
#include <psp2/ctrl.h>
#include <psp2/appmgr.h>
#include <stdio.h>
#include <psp2/apputil.h>
#include <string.h>

static int from_settings(void) {
    char live[2048]={0}, args[1024]={0};
    SceAppUtilInitParam init={0};
    SceAppUtilBootParam boot={0};
    SceAppUtilAppEventParam event={0};
    if (sceAppUtilInit(&init,&boot)>=0) {
        if (sceAppUtilReceiveAppEvent(&event)>=0)
            sceAppUtilAppEventParseLiveArea(&event,live);
        sceAppUtilShutdown();
    }
    sceAppMgrGetAppParam(args);
    args[sizeof(args)-1]=live[sizeof(live)-1]=0;
    return strstr(live,"options") || strstr(args,"options");
}

static int read_file(const char *name, void *dst, size_t length) {
    FILE *fp = fopen(name, "rb");
    if (!fp) return 0;
    size_t n = fread(dst, 1, length, fp);
    fclose(fp);
    return n == length;
}
int main(void) {
    static const char *const games[] = {"app0:de.self", "app0:battle.self", "app0:sa2.self", "app0:settings.self"};
    SceDisplayFrameBuf frame = {.size=sizeof(frame), .pitch=960, .width=960, .height=544,
        .pixelformat=SCE_DISPLAY_PIXELFORMAT_A8B8G8R8};
    void *buffers[2];
    for (int i=0;i<2;i++) {
        SceUID uid=sceKernelAllocMemBlock("Versions", SCE_KERNEL_MEMBLOCK_TYPE_USER_CDRAM_RW, 0x200000, NULL);
        if (uid<0 || sceKernelGetMemBlockBase(uid,&buffers[i])<0) return 1;
    }
    char choice;
    int start=read_file("ux0:data/sa2v/edition.txt",&choice,1) && choice>='0' && choice<='3';
    int selected=start ? choice-'0' : 0;
    if (from_settings()) { selected=3; start=1; }
    int last=-1, error=0, back=0;
    unsigned prev=~0u;
    for (;;) {
        int page=error ? 4 : selected;
        if (last!=page) {
            char path[]="app0:0.bin";
            path[5]+=(char)page;
            frame.base=buffers[back];
            if (!read_file(path,frame.base,960*544*4)) return 2;
            if (sceDisplaySetFrameBuf(&frame,SCE_DISPLAY_SETBUF_NEXTFRAME)<0) return 3;
            back^=1;
            last=page;
        }
        sceDisplayWaitVblankStart();
        SceCtrlData pad={0};
        if (sceCtrlPeekBufferPositive(0,&pad,1)<1) continue;
        unsigned pressed=pad.buttons & ~prev;
        prev=pad.buttons;
        if (error) {
            if (pressed&SCE_CTRL_CIRCLE) error=0;
            continue;
        }
        if (pressed&SCE_CTRL_LEFT) selected=(selected+3)%4;
        if (pressed&SCE_CTRL_RIGHT) selected=(selected+1)%4;
        if (start || (pressed&SCE_CTRL_CROSS)) {
            start=0;
            char probe;
            if (read_file(selected==3?"ux0:data/sa2v/set.cfg":selected==1?"ux0:data/sa2b/run.cfg":"ux0:data/sa2v/run.cfg",&probe,1))
                sceAppMgrLoadExec(games[selected],NULL,NULL);
            error=1;
        }
    }
}
