#include "sa2v_optscreen.c"
#include <assert.h>
static uint32_t pixels[960*544];
static sa2v_canvas canvas={pixels,960,544,960};
static void blit(const sa2v_optpack *a,const char *name,int x,int y,uint32_t tint){
 sa2v_optimg im;
 assert(sa2v_optpack_image(a,name,&im));
 sa2v_optpack_blit(&canvas,a,name,x,y,im.w,im.h,tint);
}
int main(int argc,char **argv){
 int only_settings=argc==2 && strcmp(argv[1],"--settings-only")==0;
 const char *names[]={"ENGLISH","DEUTSCH","ESPANOL","FRANCAIS","ITALIANO","JAPANESE"};
 for(int lang=0;lang<6;lang++){
 assert(sa2v_optscreen_use_pack(lang==3?"fr/mods/ui/optscreen.pak":"en/mods/ui/optscreen.pak"));
 assert(sa2v_optscreen_use_gs(lang==3?"fr/mods/ui/gsui.pak":"en/mods/ui/gsui.pak"));
 sa2v_optpack *a=sa2v_optpack_load(lang==3?"fr/mods/ui/svui.pak":"en/mods/ui/svui.pak",NULL);
 const char *large[]={"card_de","card_battle","card_sa2","card_settings"};
 const char *small[]={"small_de","small_battle","small_sa2","small_settings"};
 const char *labels_fr[]={"Du contenu en plus, des bonus secrets et un meilleur confort de jeu.","Sonic Adventure 2: Battle dans sa version HD de 2012.","Retrouve Sonic Adventure 2 dans sa version Dreamcast de 2001.","Ouvre les options de jeu. Les voix se changent en jeu."};
 const char *labels_en[]={"An enhanced experience with new content and unlockables.","Sonic Adventure 2: Battle in its 2012 HD version.","Sonic Adventure 2 in its 2001 Dreamcast style.","Open game settings. Change the voice language in-game."};
 const char **labels=lang==3?labels_fr:labels_en;
 for(int i=0;i<5;i++){
  if(only_settings && i!=3)continue;
  blit(a,"sv_base",0,0,0xffffffff);
  if(i<4){
   blit(a,small[(i+3)%4],-41,170,0xff999999);
   blit(a,small[(i+1)%4],731,170,0xff999999);
   blit(a,large[i],254,116,0xffffffff);
   blit(a,"sv_cursor",235,97,0xffffffff);
   if(!i)blit(a,"sv_recommend",411,104,0xffffffff);
   sa2v_gs_text(&canvas,480,448,GF19,labels[i],G_WHT,1);
   for(int k=0;k<4;k++)for(int x=-5;x<=5;x++)for(int y=-5;y<=5;y++)if(x*x+y*y<=(k==i?25:13))pixels[(399+y)*960+444+24*k+x]=k==i?G_WHT:G_CYAN;
   blit(g_gs,"pr_select",425,503,0xffffffff);
  }else{
   sa2v_gs_text(&canvas,480,245,GF19,lang==3?"Impossible de lancer le jeu.":"Unable to start the game.",G_WHT,1);
   sa2v_gs_text(&canvas,480,445,GF19,lang==3?"Verifie le dossier sa2v puis appuie sur Rond.":"Check the sa2v folder and press Circle.",G_WHT,1);
  }
  const char *hint=i==3
      ? (lang==3?"TRIANGLE : TEXTE ET SOUS-TITRES  %s":"TRIANGLE : TEXT AND SUBTITLES  %s")
      : (lang==3?"TRIANGLE : LANGUE  %s":"TRIANGLE : LANGUAGE  %s");
  char msg[128];snprintf(msg,sizeof msg,hint,names[lang]);
  sa2v_gs_text(&canvas,480,477,GF19,msg,G_WHT,1);
  char f[80];snprintf(f,sizeof f,"l%d_%d.bin",lang,i);FILE *fp=fopen(f,"wbx");assert(fp);fwrite(pixels,1,sizeof pixels,fp);fclose(fp);
 }
 }
}
