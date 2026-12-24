# patches.py: every change to the decompiled source. The copy in ../decomp stays untouched, the changed one goes to build/gsrc
import re
SKIP={'module/libsio/dummy','module/mts/mask'}
A='source/';M='module/'
P={}                                                # file -> [(old, new)]; the old text has to be there exactly once
def p(f,*l):P.setdefault(f,[]).extend(l)
R=lambda n:'(g_ram + 0x%X)'%n                       # the console's memory
p(A+'include/psxdefs.h',('#define SetSpadStack(addr) {','#define SetSpadStack(addr) {}\n#define OLD_SetSpadStack(addr) {'),('#define ResetSpadStack() {','#define ResetSpadStack() {}\n#define OLD_ResetSpadStack() {'),('#define GetStackAddr(addr) {','#define GetStackAddr(addr) {}\n#define OLD_GetStackAddr(addr) {'))
p(A+'libgv/libgv.h',('((void *)0x801E0000)','((void *)%s)'%R(0x1E0000)))
p(A+'game/strctrl.c',('( void * )0x801E7800','( void * )'+R(0x1E7800)))
p(M+'sound/sd_main.c',('(unsigned char *)0x801E0000',R(0x1E0000)))
p(A+'menu/radiofacedraw.c',('(u_long *)(0x80010000 +','(u_long *)(%s +'%R(0x10000)))
p(A+'equip/jpegcam.c',('(char *)0x801B1000','(char *)'+R(0x1B1000)),('(char *)0x801A1000','(char *)'+R(0x1A1000)))
# 3D Reso: channels 0 and 1 (the world) smaller, from channel 2 on (menus, radar, texts) in full size; only where there are 3D objects
p(A+'libdg/chanl.c',('    DrawOTag( &DG_Chanls[ 0 ].env1[ which ].tag );','    { extern void gpu_lowList( void *, int, int ); gpu_lowList( DG_Chanls[ 1 ].objs_index > 0 ? (void *)&DG_Chanls[ 2 ].env1[ which ].tag : 0, which ? chanl_shift : 0, 0 );\n    DrawOTag( &DG_Chanls[ 0 ].env1[ which ].tag ); gpu_lowList( 0, 0, 0 ); }'))
# two vectors written at the place of one: the second is meant to lie right behind it
p(A+'okajima/claymore.c',('    SVECTOR  vec;\n    SVECTOR  vec2;\n    HZD_FLR *floor;','    SVECTOR  vecs[2];\n    HZD_FLR *floor;\n#define vec vecs[0]\n#define vec2 vecs[1]'),('    work->field_128 = var_s2;\n\n    return len;\n}','    work->field_128 = var_s2;\n\n    return len;\n}\n#undef vec\n#undef vec2'))
p(A+'equip/jpegcam.c',('    SVECTOR vector1;\n    SVECTOR vector2;\n    int     retval;\n    int     cond;','    SVECTOR vectors[2];\n    int     retval;\n    int     cond;\n#define vector1 vectors[0]\n#define vector2 vectors[1]'),('            retval = GV_VecLen3(&vector1);\n        }\n    }\n    return retval;\n}','            retval = GV_VecLen3(&vector1);\n        }\n    }\n    return retval;\n}\n#undef vector1\n#undef vector2'))
# Frame Skip: a picture that comes too late is not drawn, never two in a row, so that the game keeps its speed (see hle_late in src/hle.c)
p(A+'libdg/dgd.c',('        mts_wait_vbl( DG_FrameRate );\n        DG_TickCount = -1;','        { extern int hle_late( int, int ); int n; while ( ( n = hle_late( mts_get_tick_count(), DG_FrameRate ) ) != 0 ) mts_wait_vbl( n > 0 ? n : 1 ); }\n        DG_TickCount = -1;'))
p(A+'libdg/frame.c',('            PutDispEnv( &g_dispenv );\n\n            if ( !DG_HikituriFlagOld ) DG_DrawChanlSystem( 1 - which );',
 '            { extern int hle_skip( int ); extern int s_skipDraw;                /* the picture left out is not shown: the one before it stays */\n            int old = hle_skip( 0 ); if ( !old ) PutDispEnv( &g_dispenv );\n            if ( !DG_HikituriFlagOld ) { int s = s_skipDraw; if ( hle_skip( 1 ) ) s_skipDraw = 1; DG_DrawChanlSystem( 1 - which ); s_skipDraw = s; } }'))
def apply(f,t,used):
    if f in P:
        used.add(f)
        for o,n,*k in P[f]:                          # a third value: how many times the text is there
            if t.count(o)!=(k[0] if k else 1):raise SystemExit('patch for %s: %d times: %r'%(f,t.count(o),o[:80]))
            t=t.replace(o,n)
    return t
def post(u,t):                                      # after the preprocessor
    t=re.sub(r'\b0x1[fF]80([0-9a-fA-F]{4})\b',lambda m:'((unsigned)g_scratch + 0x%s)'%m.group(1),t)
    t=re.sub(r'(?m)^#pragma\s+INCLUDE_ASM\b.*$','',t)              # those functions: tools/link.py
    t=re.sub(r'->addr\)\s*\|\s*0x80000000\)',r'->addr)|((unsigned)g_scratch & 0xff000000))',t)   # nextPrim
    t=re.sub(r'\b(GM_FindMap|GM_GetMap)((?:\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)))\s*->',r'hle_map(\1\2)->',t)
    # the console's processor shifts by the lowest five bits of the amount only (ARM gives 0 from 32 on)
    t=''.join(s if s[:1]=='"' else re.sub(r'(<<|>>)(=?)(\s*)([A-Za-z_]\w*(?:(?:->|\.)\w+|\[[^\[\]]*\]|\([^()]*\))*|\([^()]*[A-Za-z_][^()]*\))',r'\1\2\3((\4) & 31)',s) for s in re.split(r'("(?:[^"\\\n]|\\.)*")',t))
    if u.endswith('mts_new'):t=t.replace('(struct ToT *)0x100;','(struct ToT *)hle_tot();').replace('(struct ToT *)0x100','(struct ToT *)hle_tot()')
    return t
# ---- does not compile, or not as meant, with a newer compiler ----
p(M+'mts/private.h',('__STDC_VERSION__ >= 199901L','1'))
p(A+'animal/ninja/think.c',('s08b_bunsin2_800CF958(work)','s08b_bunsin2_800CF958()'),('s08b_bunsin2_800CF950(work)','s08b_bunsin2_800CF950()'))
# ---- walls and floors in one pointer: on the console bit 31 of a plain address is set, and cleared it says "floor" (the address works either way). Here it is the other way round: set = floor, and it has to go before use ----
FL='((HZD_FLR *)((u_int)(%s) & 0x7FFFFFFF))'
p(A+'libhzd/online.c',('( (u_int)flr & ~0x80000000 )','( (u_int)flr | 0x80000000 )'))
p(A+'takabe/elevator.c',('if ((int)ptr & 0x80000000)','if (!((int)ptr & 0x80000000))'),('(HZD_FLR *)((int)ptr | 0x80000000)',FL%'ptr'))
p(A+'takabe/thing.c',('(int)find |= 0x80000000;','find = %s;'%(FL%'find')),('if ((int)iter->data & tag)','if (!((int)iter->data & tag))'))
p(A+'chara/snake/snake.c',('(void *)((int)flr[i] & ~0x80000000)','(void *)((int)flr[i] | 0x80000000)'))
p(A+'bullet/jirai.c',('(HZD_FLR *)((int)floor | 0x80000000)',FL%'floor'))
p(A+'kojo/bloodhzd.c',('if((DWORD)HZD_GetOnlineHazard() & 0x80000000)','if(!((DWORD)HZD_GetOnlineHazard() & 0x80000000))'),('lpFloor = HZD_GetOnlineHazard();','lpFloor = %s;'%(FL%'HZD_GetOnlineHazard()')))
p(A+'takabe/revbullt.c',('if (((int)floor & 0x80000000) != 0)','if (((int)floor & 0x80000000) == 0)'),('work->normal.vx = floor->p1.h * 16;','floor = %s; work->normal.vx = floor->p1.h * 16;'%(FL%'floor')))
p(A+'okajima/bullet.c',('if ((unsigned int)work->seg & 0x80000000) // Wall','if (!((unsigned int)work->seg & 0x80000000)) // Wall'),('work->normal.vx = work->seg->p1.h * 16;','work->seg = (void *)%s; work->normal.vx = work->seg->p1.h * 16;'%(FL%'work->seg')))
p(A+'overlays/s19b/takabe/jeep/jbullet.c',('if ((int)work->hit_surface & 0x80000000)','if (!((int)work->hit_surface & 0x80000000))'),('floor = work->hit_surface;','floor = work->hit_surface = (void *)%s;'%(FL%'work->hit_surface')))
p(A+'okajima/claymore.c',('if ((int)floor < 0)','if ((int)floor >= 0)'),('work->field_118.vx = floor->p1.h;','floor = %s; work->field_118.vx = floor->p1.h;'%(FL%'floor')))
p(A+'menu/radioanim.c',('((int)(offset) = (int)(ptr) + (int)(offset))','(*(int *)&(offset) = (int)(ptr) + (int)(offset))'))
# ---- the code of the stages is in the program (src/hle.c) ----
p(A+'game/chara.c',('    chara = (CHARA *)StageCharacterEntries;\n    // overwrite the first entry with the end-of-table marker\n    *((int *)&chara->func) = 0;\n    *((int *)&chara->class_id) = 0;','    { extern void hle_noCharas(void); hle_noCharas(); }'),('            chara = (CHARA *)StageCharacterEntries;','            { extern CHARA *hle_charas(void); chara = hle_charas(); }'))
p(A+'libfs/cdstage.c',('            task->buffer = StageCharacterEntries;','            { extern void *hle_program(int); task->buffer = hle_program(tag->size); }'),('    printf( "load %s\\n", dirname );','    printf( "load %s\\n", dirname ); { extern void hle_stage(const char *); hle_stage(dirname); }'))
p(A+'game/gamed.c',('    memcpy(StageCharacterEntries, buf, gOverlayBinSize_800B5290);','    { extern void *hle_program(int); hle_program(gOverlayBinSize_800B5290); }'))
# ---- waiting loops ----
p(M+'mts/mts_new.c',('        while ( !mts_sio_unlocked )\n            ;','        while ( !mts_sio_unlocked )\n            hle_wait();'))
# ---- interrupts are looked for between two actors ----
p(A+'libgv/actor.c',('                    act( this );\n                }\n                GM_CurrentMap = 0;','                    act( this ); { extern void hle_poll(void); hle_poll(); }\n                }\n                GM_CurrentMap = 0;'))
# ---- the disc is much faster here than the console's drive. The stage loader takes what has arrived once per picture and lets the next file overwrite the one before: the drive waits until it has (see cd_poll in src/hle.c) ----
p(A+'libfs/cdstage.c',('static int StageConfigReadyCallback( CDBIOS_TASK *task )','''static CDBIOS_TASK *hle_task;
int hle_cdHold( void )
{
    FS_STAGE_INFO *info = fs_stage_info;
    DATACNF_TAG   *now;
    if ( !hle_task || hle_task->callback != (void *)&StageFileReadyCallback || hle_task->remaining <= 0 ) return 0;
    now = info->tag_start1 - 1;                                 /* the file on its way */
    { DATACNF_TAG *q; for ( q = info->tag; q < now; q++ ) if ( q->mode == 'r' || q->mode == 'n' ) return 1; }   /* an archive that has not been taken yet */
    if ( ( now->mode == 'r' || now->mode == 'n' ) && info->size <= FS_SECTOR_SIZE && !( info->tag == now && info->field_28 == 0 ) ) return 1;
    return 0;
}

static int StageConfigReadyCallback( CDBIOS_TASK *task )'''),('        info->task = task;\n','        hle_task = info->task = task;\n'))
# ---- lists linked with 24 bit addresses, read by the game itself ----
HI='((u_int)g_scratch & 0xff000000)'
p(A+'libdg/sort.c',('            list = (unsigned int *)(index & 0xffffff);','            list = (index & 0xffffff) ? (unsigned int *)((index & 0xffffff) | %s) : 0;'%HI),('        list = *buf++;\n','        list = *buf++; if (list) list = (unsigned int *)((u_int)list | %s);\n'%HI),('            *ot_ptr = (unsigned int)list;','            *ot_ptr = (unsigned int)list & 0xffffff;'))
p(A+'takabe/libdg2.c',('            tag = (unsigned int *)(val & 0xFFFFFF);','            tag = (val & 0xFFFFFF) ? (unsigned int *)((val & 0xFFFFFF) | %s) : 0;'%HI),('        tag = *buf++;\n','        tag = *buf++; if (tag) tag = (unsigned int *)((u_int)tag | %s);\n'%HI),('            *next = (unsigned int)tag;','            *next = (unsigned int)tag & 0xffffff;'))
# ---- more pointers with a mark in bit 31 ----
p(A+'takabe/lift.c',('floor == TAG(iter->data, tag))','(u_int)floor == ((u_int)iter->data & 0x7FFFFFFF))'),('floor == TAG(iter->data, tag2))','(u_int)floor == ((u_int)iter->data & 0x7FFFFFFF))'))
p(A+'menu/life.c',('    ot = prim->ot;\n\n    sp2C = 5 - bconf->height;','    int red = (u_int)bconf >> 31;\n    bconf = (void *)((u_int)bconf & 0x7FFFFFFF);\n    ot = prim->ot;\n\n    sp2C = 5 - bconf->height;'),('    if ( !((int)bconf & 0x80000000) )','    if ( red )'),('(u_int)pBar & ~0x80000000','(u_int)pBar | 0x80000000'))
p(A+'libdg/divide.c',('(POLY_GT4*)getaddr( &org_pack )','(POLY_GT4*)org_pack'))
# ---- "negative: an address, otherwise the number of a procedure" ----
p(A+'game/delay.c',('    if (work->gcl_exec.proc_id < 0)','    if ((u_int)work->gcl_exec.proc_id > 0xFFFF)'))
p(A+'game/item.c',('        if (work->end_proc < 0)','        if ((u_int)work->end_proc > 0xFFFF)'))
# ---- pictures are unpacked in a place of their own: the console gives the memory back once per picture shown, and here hundreds arrive in one ----
p(A+'libdg/loader.c',('    if ( GV_AllocMemory2( GV_Clock, w * h + 512 + 16, (void **)&im ) )','    static u_long pic[ ( 0x20000 + 512 + 16 ) / 4 ];\n    if ( w * h <= 0x20000 && ( im = (DG_IMAGE *)pic ) )'),('        GV_FreeMemory2( GV_Clock, (void **)&im );\n\n        if ( id != 0 )','        if ( id != 0 )'))
# ---- address 0 can be read on the console; here it cannot ----
p(A+'game/motion.c',('    m_ctrl->oar = GV_GetCache(GV_CacheID(name, \'o\'));','    m_ctrl->oar = GV_GetCache(GV_CacheID(name, \'o\')); { static int none[ 64 ]; static DG_OAR no; if ( !m_ctrl->oar ) { no.table = (void *)none; no.archive = (void *)none; m_ctrl->oar = &no; } }'))
p(A+'libfs/srchfile.c',('top, size, found->pos);','top, size, found ? found->pos : 0);'))
p(A+'chara/snake/sna_init.c',('    snake_weapon_max_ammo_800BDCBC = *work->field_918_n_bullets;','    snake_weapon_max_ammo_800BDCBC = work->field_918_n_bullets ? *work->field_918_n_bullets : 0;'))
p(A+'chara/pocket/entry.c',('    job->next = old;\n    old->prev = job;\n    rank_dword_800E59F0++;','    job->next = old;\n    if ( old ) old->prev = job;\n    rank_dword_800E59F0++;'),('    job     = rank_dword_800E59F4;\n    out_ft4','    job     = rank_dword_800E59F4; if ( !job ) return;\n    out_ft4'),('= work->prim_ft4->packs[ GV_Clock ];\n    out_gt4 = work->prim_gt4->packs[ GV_Clock ];','= hle_map(work->prim_ft4)->packs[ GV_Clock ];\n    out_gt4 = hle_map(work->prim_gt4)->packs[ GV_Clock ];'))
p(A+'chara/pocket/pkt_back.c',('    job->next = old;\n    old->prev = job;\n    rank_dword_800E1970++;','    job->next = old;\n    if ( old ) old->prev = job;\n    rank_dword_800E1970++;'),('    job     = rank_dword_800E1974;\n    out_ft4','    job     = rank_dword_800E1974; if ( !job ) return;\n    out_ft4'),('= work->prim1->packs[ GV_Clock ];\n    out_gt4 = work->prim2->packs[ GV_Clock ];','= hle_map(work->prim1)->packs[ GV_Clock ];\n    out_gt4 = hle_map(work->prim2)->packs[ GV_Clock ];'))
p(A+'takabe/drum2.c',('    if ( ctrl->msg->message_len != 0 &&','    if ( ctrl->msg && ctrl->msg->message_len != 0 &&'))
p(A+'game/script.c',('        control = GM_PlayerControl;\n        GM_PlayerPosX','        control = GM_PlayerControl; { static CONTROL none; if ( !control ) control = &none; }\n        GM_PlayerPosX'))
p(A+'libdg/light.c',('        ret = DG_GetLightMatrix(pos, light);','        { static SVECTOR zero; ret = DG_GetLightMatrix(pos ? pos : &zero, light); }'))
# ---- writes past the end of an array (harmless on the console's stack) ----
p(A+'okajima/valcan/dyncon.c',('    long data[20];\n    long *iter;','    long data[24];\n    long *iter;'))
p(A+'menu/pocket.c',('    unsigned char buf[ 8 ][ 12 ];\n    unsigned char sp60[ 8 ];','    unsigned char buf[ 10 ][ 12 ];\n    unsigned char sp60[ 10 ];'),('    for ( i = 1; i < n; i++ )\n    {\n        for ( j = 0; j < 0xC; j++ )','    for ( i = 1; i < n && i < 8; i++ )\n    {\n        for ( j = 0; j < 0xC; j++ )'))
p(A+'onoda/open/open.c',('card1 = *memcard_files(0);','card1 = *hle_map(memcard_files(0));',2),('card2 = *memcard_files(1);','card2 = *hle_map(memcard_files(1));',2))
# the entry before the first one is the one for no weapon: not left to the order in memory
p(A+'chara/snake/sna_init.c',('&weapon_actions_8009ED8C[GM_Weapon];','( GM_Weapon < 0 ? &actions_no_weapon_8009ED70 : &weapon_actions_8009ED8C[GM_Weapon] );',2))
# save states: the window is opened between two rounds of the main loop
p(A+'main/mgs.c',('        GV_ExecActorSystem();','        { extern void popup_poll(void); popup_poll(); } GV_ExecActorSystem();'))
# what a body touches may be a floor, whose address carries the tag; the console reads through it all the same
p(A+'game/control.c',('ctrl->segs[1]->p1.h','hle_seg(ctrl->segs[1])->p1.h'),('ctrl->segs[0]->p1.h','hle_seg(ctrl->segs[0])->p1.h'))
p(A+'chara/snake/sna_init.c',('seg = pCtrl->segs[0];','seg = hle_seg(pCtrl->segs[0]);'),('seg = pCtrl->segs[i];','seg = hle_seg(pCtrl->segs[i]);'))
p(A+'chara/rope/rope.c',('ctrl->segs[ 0 ]->p1.z','hle_seg(ctrl->segs[ 0 ])->p1.z',2))
# models written into the source (the searchlight of s01a, the lasers of REX): clang throws the contents of an array [ 0 ] away, the game then took what lay behind for a model and crashed
p(A+'include/fmt_kmd.h',('    DG_MDL          models[ 0 ];','    DG_MDL          models[];'))
# a zone has up to six neighbours (NearZones), the sixth went past the end: on the PlayStation into a gap of the stack, here into another variable
p(A+'enemy/think.c',('    int unk[5]; //?','    int unk[6];'))
p(A+'enemy/mlthink.c',('    int unk[5]; //?','    int unk[6];'))
# sna_line_check takes a line, two vectors one after the other. These four gave the address of one and relied on the next variable lying behind it. Walls and low ceilings around Snake were
# checked against anything, and the hit point went into another variable (stack overrun in s07a, s07c)
p(A+'chara/snake/snake.c',('    SVECTOR vec, vec_saved;\n    MATRIX  mtx;','    SVECTOR pair[2];\n    MATRIX  mtx;\n#define vec pair[0]\n#define vec_saved pair[1]'),
 ('    return (levels[1] - pVec->vy) < a4;\n}\n\nint sna_8004E808','    return (levels[1] - pVec->vy) < a4;\n}\n#undef vec\n#undef vec_saved\n\nint sna_8004E808'),
 ('    SVECTOR SStack48;\n    SVECTOR auStack40;','    SVECTOR pair[2];\n#define SStack48 pair[0]\n#define auStack40 pair[1]'))
p(A+'chara/snake/sna_init.c',('    MATRIX mtx;\n    SVECTOR vec1;\n    SVECTOR vec2;\n    SVECTOR vec3;\n\n    int bVar1;\n    int iVar2;\n\n    vec1 = param_2;','    MATRIX mtx;\n    SVECTOR pair[2];\n    SVECTOR vec3;\n\n    int bVar1;\n    int iVar2;\n\n    pair[0] = param_2;'),
 ('    DG_PutVector(&vec3, &vec2, 1);\n    DG_SetPos(&mtx);\n\n    iVar2 = sna_line_check(&vec1,','    DG_PutVector(&vec3, &pair[1], 1);\n    DG_SetPos(&mtx);\n\n    iVar2 = sna_line_check(pair,'),
 ('    MATRIX rot;\n    SVECTOR vec;\n    SVECTOR vec2;\n    SVECTOR vec3;\n    SVECTOR vec4;\n\n    int len;','    MATRIX rot;\n    SVECTOR pair[2];\n    SVECTOR vec3;\n    SVECTOR vec4;\n\n    int len;'),
 ('    vec = *pPos;\n    vec2 = *pVec;\n\n    if (sna_line_check(&vec, work->control.map->hzd, HZD_CHK_ALL, SEGMENT_ATR) < 0)\n    {\n        vec2 = *pVec;\n    }\n\n    GV_SubVec3(&vec2, pPos, &vec3);','    pair[0] = *pPos;\n    pair[1] = *pVec;\n\n    if (sna_line_check(pair, work->control.map->hzd, HZD_CHK_ALL, SEGMENT_ATR) < 0)\n    {\n        pair[1] = *pVec;\n    }\n\n    GV_SubVec3(&pair[1], pPos, &vec3);'))
# the runs of the sound driver are counted: together with the ticks they show in the log whether any got lost
p(M+'sound/sd_main.c',('        mts_receive(MTS_TASK_INTR, NULL);\n        IntSdMain();','        mts_receive(MTS_TASK_INTR, NULL);\n        { extern int g_sdRuns; g_sdRuns++; }\n        IntSdMain();'))
# after a long picture several sound ticks are due at once: the next one is held back until the driver has finished with the last (hle_poll), or it would be lost and the music slow
p(M+'mts/mts_new.c',('int mts_isend( int dst )\n{','int mts_isReady( int no )\n{\n    return task[ no ].state == MTS_TASK_READY;\n}\n\nint mts_isend( int dst )\n{'))
# cheats (g_optCheat, bits in src/hle.c): 32 the enemies do not see Snake, wherever the game asks for the camouflage itself; 64 the radar works in alert, evasion and jamming too
p(A+'game/g_extern.h',('extern int      GM_AlertMode;','extern int      g_optCheat;\n#define HLE_UNSEEN      ( GM_Item == IT_Stealth || ( g_optCheat & 32 ) )\nextern int      GM_AlertMode;'))
p(A+'enemy/enemy.c',('if ( sna_current_item_8004FB38() == IT_Stealth &&','if ( ( sna_current_item_8004FB38() == IT_Stealth || ( g_optCheat & 32 ) ) &&'))
p(A+'enemy/mlact.c',('if ( GM_Item == IT_Stealth )','if ( HLE_UNSEEN )'))
p(A+'enemy/camera.c',('if (GM_Item == IT_Stealth)','if (HLE_UNSEEN)'))
p(A+'enemy/searchli.c',('if (GM_Item == IT_Stealth)','if (HLE_UNSEEN)'))
p(A+'okajima/guncame.c',('if ((GM_Item != IT_Stealth) || (work->field_3A4 != 0))','if ((!HLE_UNSEEN) || (work->field_3A4 != 0))'),('        if (GM_Item == IT_Stealth)','        if (HLE_UNSEEN)'))
p(A+'takabe/ir_cens.c',('work->fF0 != 0 && GM_Item != IT_Stealth','work->fF0 != 0 && !HLE_UNSEEN'))
p(A+'menu/radar.c',('    if (alertMode > ALERT_ACTIVE)\n','    if (alertMode > ALERT_ACTIVE || (g_optCheat & 64))\n'),
 ('        if (GM_Configuration & GM_CONFIG_RADAR_OFF)','        if ((GM_Configuration & GM_CONFIG_RADAR_OFF) && !(g_optCheat & 64))'),
 ('            if (GM_GameStatus & (STATE_CHAFF | STATE_JAMMING))','            if ((GM_GameStatus & (STATE_CHAFF | STATE_JAMMING)) && !(g_optCheat & 64))'))
