#include "sa2v_optscreen.c"
#include <assert.h>
static uint32_t pixels[960*544];
static sa2v_canvas canvas={pixels,960,544,960};
static void blit(const sa2v_optpack *a,const char *name,int x,int y,uint32_t tint){
 sa2v_optimg im;
 assert(sa2v_optpack_image(a,name,&im));
 sa2v_optpack_blit(&canvas,a,name,x,y,im.w,im.h,tint);
}
int main(void){
 assert(sa2v_optscreen_use_pack("mods/ui/optscreen.pak"));
 assert(sa2v_optscreen_use_gs("mods/ui/gsui.pak"));
 sa2v_optpack *a=sa2v_optpack_load("mods/ui/svui.pak",NULL);
 const char *large[]={"card_de","card_battle","card_sa2","card_settings"};
 const char *small[]={"small_de","small_battle","small_sa2","small_settings"};
 const char *labels[]={"Du contenu en plus, des bonus secrets et un meilleur confort de jeu.","Sonic Adventure 2: Battle dans sa version HD de 2012.","Retrouve Sonic Adventure 2 dans sa version Dreamcast de 2001.","Personnalise les options de jeu de la Definitive Edition."};
 for(int i=0;i<5;i++){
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
   sa2v_gs_text(&canvas,480,245,GF19,"Impossible de lancer le jeu.",G_WHT,1);
   sa2v_gs_text(&canvas,480,445,GF19,"Copie les dossiers sa2v et sa2b dans ux0:data puis appuie sur Rond.",G_WHT,1);
  }
  char f[80];snprintf(f,sizeof f,"%d.bin",i);FILE *fp=fopen(f,"wbx");assert(fp);fwrite(pixels,1,sizeof pixels,fp);fclose(fp);
 }
}
