	.sdata
	.align	2
sdVar1:
	.word	0
	.section .data,"aw",@progbits
	.align	2
dVar:
	.word	0
	.section .sdata,"aw",@progbits
	.align	2
sdVar2:
	.word	0
	.section .sbss,"aw",@progbits
	.align	2
sbVar:
	.space	4
	.text
	lw	$2,sdVar1
	lw	$3,dVar
	lw	$4,sdVar2
	lw	$5,sbVar
