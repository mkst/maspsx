	.set noreorder
	beq	$2,$0,lab1
	addu	$3,$4,$5
	.set reorder
lab1:
	.set	noreorder
	beq	$2,$0,lab2
	addu	$3,$4,$5
	.set	reorder
lab2:
	beq	$2,$0,lab3
	addu	$3,$4,$5
lab3:
