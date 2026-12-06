/*
 * M19 OS-managed Copper publication probe (NDK39+, AGA, MC68020+).
 * Standalone C reference for WinUAE/real Amiga; NOT an AMOS command.
 * USER Copper COLOR00 only: deliberately no OS Sprite0/1 register edits.
 * This is a real MakeScreen/RethinkDisplay path, NOT a DMA fence test.
 *
 * Build with your configured Amiga NDK39 68k C compiler and -m68020
 * (or equivalent target). No externally downloaded dependencies.
 * Must be run from CLI on an otherwise idle custom screen.
 */
#include <exec/types.h>
#include <exec/memory.h>
#include <exec/libraries.h>
#include <intuition/intuition.h>
#include <intuition/intuitionbase.h>
#include <intuition/screens.h>
#include <graphics/gfxbase.h>
#include <graphics/view.h>
#include <graphics/copper.h>
#include <graphics/gfxmacros.h>
#include <hardware/custom.h>
#include <utility/tagitem.h>
#include <proto/exec.h>
#include <proto/graphics.h>
#include <proto/intuition.h>
#include <stdio.h>

struct IntuitionBase *IntuitionBase = NULL;
struct GfxBase *GfxBase = NULL;

/* CMOVE takes &register; this lvalue supplies the COLOR00 ADDRESS only.
 * There is NO CPU read/write of $DFF180 in this source. */
#define OSCP_COLOR00 (*(UWORD *)0x00dff180UL)

static struct UCopList *make_bands(UWORD upper,UWORD lower)
{
    struct UCopList *u;
    u=(struct UCopList *)AllocMem(sizeof(*u),MEMF_PUBLIC|MEMF_CLEAR);
    if(!u) return NULL;
    /* CINIT allocates the internal CopList. Refuse an OOM BEFORE CWAIT. */
    if (CINIT(u,8)==NULL) {
        FreeMem(u,sizeof(*u));
        return NULL;
    }
    CWAIT(u,20,0);
    CMOVE(u,OSCP_COLOR00,upper);
    CWAIT(u,112,0);
    CMOVE(u,OSCP_COLOR00,lower);
    CEND(u);
    if(!u->FirstCopList) {
        FreeMem(u,sizeof(*u));
        return NULL;
    }
    return u;
}

/* Return 1 installed; 0 ownership mismatch; -211 uncertain after swap.
 * Never free either list on -211. Caller owns the private Screen.
 * No interrupt disable or long Forbid around Intuition calls.
 */
static LONG os_rebuild(struct Screen *s,struct UCopList *expected,
                       struct UCopList *next)
{
    struct ViewPort *vp=&s->ViewPort;
    LONG rc;
    Forbid();
    if(vp->UCopIns!=expected) {
        Permit();
        return 0;
    }
    vp->UCopIns=next;
    Permit();
    rc=MakeScreen(s);
    if(rc) return -211;
    rc=RethinkDisplay();
    if(rc) return -211;
    return 1;
}

static void hold_frames(int n)
{
    int i;
    for(i=0;i<n;i++) WaitTOF();
}

int main(void)
{
    struct Screen *s=NULL;
    struct UCopList *a=NULL,*b=NULL;
    LONG rc,ok=0;
    ULONG late_beam=0;
    struct TagItem attrs[]={
        { SA_Width, 320 },{ SA_Height, 200 },{ SA_Depth, 2 },
        { SA_Type, CUSTOMSCREEN },{ SA_Quiet, TRUE },
        { SA_ShowTitle, FALSE },{ TAG_DONE,0 }
    };
    IntuitionBase=(struct IntuitionBase *)OpenLibrary("intuition.library",39);
    if(!IntuitionBase) {
        printf("FAIL cannot open intuition.library v39+\n");
        return 20;
    }
    GfxBase=(struct GfxBase *)OpenLibrary("graphics.library",39);
    if(!GfxBase) {
        printf("FAIL cannot open graphics.library v39+\n");
        CloseLibrary((struct Library *)IntuitionBase);
        return 20;
    }
    s=OpenScreenTagList(NULL,attrs);
    if(!s) {
        printf("FAIL OpenScreenTagList\n");
        goto no_screen;
    }
    if(s->ViewPort.UCopIns!=NULL) {
        printf("REFUSE foreign UCopIns; leaving screen and OS state intact\n");
        goto uncertain;
    }
    a=make_bands(0x0000,0x0f00);
    b=make_bands(0x0000,0x000f);
    if(!a || !b) {
        printf("REFUSE missing two detached UCopLists\n");
        goto uncertain;
    }
    rc=os_rebuild(s,NULL,a);
    printf("FIRST OS COPPER RC %ld\n",rc);
    if(rc!=1) goto uncertain;
    hold_frames(65);
    late_beam=VBeamPos();
    rc=os_rebuild(s,a,b);
    printf("SECOND OS COPPER RC %ld ; VBeamPos before call %lu\n",
           rc,late_beam);
    if(rc!=1) goto uncertain;
    hold_frames(65);
    rc=os_rebuild(s,b,NULL);
    printf("DETACH OS COPPER RC %ld\n",rc);
    if(rc!=1) goto uncertain;
    hold_frames(2);
    if(!CloseScreen(s)) {
        printf("FAIL CloseScreen; keep all resources pinned\n");
        goto uncertain;
    }
    s=NULL;
    ok=1;
uncertain:
    if(!ok) {
        /* Fail closed: no speculative FreeCopList/FreeMem. This is a
         * diagnostic one-shot, NOT a resource ownership solution.
         * A failed display rebuild may still reference both lists.
         * Close/reset this test screen manually before re-running.
         */
        printf("INCOMPLETE: UCopLists pinned; no automatic DMA retirement\n");
        return 10;
    }
    if(a) { FreeCopList(a->FirstCopList); FreeMem(a,sizeof(*a)); }
    if(b) { FreeCopList(b->FirstCopList); FreeMem(b,sizeof(*b)); }
no_screen:
    CloseLibrary((struct Library *)GfxBase);
    CloseLibrary((struct Library *)IntuitionBase);
    printf("OSCP PROBE %s (not Sprite DMA proof)\n",ok?"PASS":"FAIL");
    return ok?0:20;
}
