@ Segment 0 at 0x13b000. Only the following half-open ranges replace code.
@ 116-118, 120-122, 12c-144, 3f9c-3fa8, 3fac-3fce, 409e-40a0.
@ Keep the BLX at 128, the custom BL at 3fa8 and all other existing bytes.
@ Move the stock BL relocation at 3fba to 3fc4 in segment 2.
.syntax unified
.cpu cortex-a9
.thumb
.text
.balign 4
.org 0x74
stock:
.org 0x116
 @ Supply the lifted renderer PC. Save the buffer cursor in r7, leaving r6 as memory.
 ldr.n r1, draw_pc
.org 0x120
 add r7, sp, #8
.org 0x12c
 ldmia r7!, {r0-r3}
 stmia r4!, {r0-r3}
 ldmia r7!, {r0-r1}
 stmia r4!, {r0-r1}
 strh.w fp,[r5,#0xeb1]
 mov r0,r6
 add sp,#0x24
 pop.w {r4-r11,pc}
draw_pc:
 .word 0x440ad0
.org 0x3f26
guest_return:
.org 0x3f9c
 mov r0,r5
 ldr r3,[sp,#0x14]
 cbz r3, compact
 ldr r3,[sp,#0xc]
 add r2,sp,#0x28
 mov r1,r4
.org 0x3fac
 movs r3,#0
 b.n guest_return
compact:
 @ r2 still points to guest base + 0x1933000. Test bit 7 of the signed display flag.
 add.w r2,r2,#0x1000
 ldrb.w r2,[r2,#0xb06]
 lsls r2,r2,#24
 bmi.n guest_return
 ldr r3,[sp,#0xc]
 str r3,[sp]
 mov r2,r4
 add r3,sp,#0x28
 bl stock
 movs r3,#0
 str.w r3,[r5,#0x8a8]
.org 0x409e
 @ Stock already popped its return. The custom path still uses gc_return.
 b.n epilogue
.org 0x40bc
epilogue:
 nop
