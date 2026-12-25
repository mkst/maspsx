import unittest

from maspsx import MaspsxProcessor

from .util import strip_comments


class TestGpRel(unittest.TestCase):
    def test_gp_rel_load_with_offset(self):
        lines = [
            "	.comm	savedInfoTracker,16",
            "	lw	$4,savedInfoTracker+4",
            "	lw	$2,savedInfoTracker+8",
        ]
        expected_lines = [
            "lw\t$4,%gp_rel(savedInfoTracker+4)($gp)",
            "lw\t$2,%gp_rel(savedInfoTracker+8)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_comm_with_alignment(self):
        lines = [
            "	.comm	savedInfoTracker,16,4",
            "	lw	$4,savedInfoTracker",
        ]
        expected_lines = [
            "lw\t$4,%gp_rel(savedInfoTracker)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:1])

    def test_gp_rel_load_with_offset_not_allowed(self):
        lines = [
            "	.comm	savedInfoTracker,16",
            "	lw	$4,savedInfoTracker+4",
            "	lw	$2,savedInfoTracker+8",
        ]
        expected_lines = [
            "lw\t$4,savedInfoTracker+4",
            "lw\t$2,savedInfoTracker+8",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_load_with_offset_not_allowed_lcomm(self):
        lines = [
            "	.lcomm	savedInfoTracker,16",
            "	lw	$4,savedInfoTracker+4",
            "	lw	$2,savedInfoTracker+8",
        ]
        expected_lines = [
            "lw\t$4,%gp_rel(savedInfoTracker+4)($gp)",
            "lw\t$2,%gp_rel(savedInfoTracker+8)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_not_used_for_comm_ignoring_sdata_limit(self):
        lines = [
            "	.comm	gCount,4",
            "	lw	$4,gCount",
            "	sw	$4,gCount",
        ]
        expected_lines = [
            "lw\t$4,gCount",
            "sw\t$4,gCount",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
            comm_uses_sdata_limit=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_not_used_when_disabled(self):
        lines = [
            "	.sdata",
            "	gValue:",
            "	.word	1",
            "	.lcomm	gCount,4",
            "	.section .text",
            "	lw	$4,gValue",
            "	sw	$4,gCount",
            "	la	$2,gCount",
        ]
        expected_lines = [
            "lw\t$4,gValue",
            "sw\t$4,gCount",
            "la\t$2,gCount",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
            gp_allow_la=True,
            gp_allow=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[4:7])

    def test_gp_rel_load_with_offset_not_allowed_sdata(self):
        lines = [
            "	.sdata",
            "	savedInfoTracker:",
            "	.word	1",
            "	.word	2",
            "	.word	3",
            "	.word	4",
            "	.section .text",
            "	lw	$4,savedInfoTracker+4",
            "	lw	$2,savedInfoTracker+8",
        ]
        expected_lines = [
            "lw\t$4,%gp_rel(savedInfoTracker+4)($gp)",
            "lw\t$2,%gp_rel(savedInfoTracker+8)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[-2:])

    def test_gp_rel_store_with_offset(self):
        lines = [
            "	.comm	savedInfoTracker,16",
            "	sw	$4,savedInfoTracker+4",
            "	sw	$2,savedInfoTracker+8",
        ]
        expected_lines = [
            "sw\t$4,%gp_rel(savedInfoTracker+4)($gp)",
            "sw\t$2,%gp_rel(savedInfoTracker+8)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_load_address_with_offset(self):
        """
        https://decomp.me/scratch/X5k0K uses %gp_rel for accessing the Raziel struct
        """
        lines = [
            "	.comm	Raziel,1464",
            "	la	$5,Raziel+1380",
        ]
        expected_lines = [
            "la\t$5,%gp_rel(Raziel+1380)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=True,
            gp_allow_la=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:1])

    def test_gp_rel_load_address_with_offset_not_allowed(self):
        """
        https://decomp.me/scratch/X5k0K uses %gp_rel for accessing the Raziel struct
        """
        lines = [
            "	.comm	Raziel,1464",
            "	la	$5,Raziel+1380",
        ]
        expected_lines = [
            "la\t$5,Raziel+1380",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_offset=False,
            gp_allow_la=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:1])

    def test_gp_rel_load_address_gp_allow_la_false(self):
        """
        https://decomp.me/scratch/AcqnS does not use %gp_rel for accessing the struct.
        """
        lines = [
            "	.comm	DefaultStateTable,248",
            "	la	$2,DefaultStateTable",
        ]
        expected_lines = [
            "la\t$2,DefaultStateTable",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_la=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:1])

    def test_gp_rel_load_address_gp_allow_la_true(self):
        lines = [
            "	.comm	DefaultStateTable,248",
            "	la	$2,DefaultStateTable",
        ]
        expected_lines = [
            "la\t$2,%gp_rel(DefaultStateTable)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=65536,
            gp_allow_la=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:1])

    def test_gp_rel_section_sdata_with_flags(self):
        """
        gcc emits `.section .sdata,"aw",@progbits` for
        `__attribute__((section(".sdata")))`, and the same for .sbss
        """
        lines = [
            '	.section .sdata,"aw",@progbits',
            "	.align	2",
            "sdVar:",
            "	.word	0",
            '	.section .sbss,"aw",@progbits',
            "	.align	2",
            "sbVar:",
            "	.space	4",
            "	.text",
            "	lw	$2,sdVar",
            "	lw	$3,sbVar",
        ]
        expected_lines = [
            "lw\t$2,%gp_rel(sdVar)($gp)",
            "lw\t$3,%gp_rel(sbVar)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[-2:])

    def test_gp_rel_section_leaves_sdata(self):
        """
        A `.section` directive for any other section ends the .sdata block
        """
        lines = [
            "	.sdata",
            "	.align	2",
            "sdVar:",
            "	.word	0",
            '	.section .data,"aw",@progbits',
            "	.align	2",
            "dVar:",
            "	.word	0",
            "	.text",
            "	lw	$2,sdVar",
            "	lw	$3,dVar",
        ]
        expected_lines = [
            "lw\t$2,%gp_rel(sdVar)($gp)",
            "lw\t$3,dVar",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[-2:])
