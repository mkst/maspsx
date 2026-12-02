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

    def test_gp_rel_extern_small(self):
        """
        A symbol defined in another file is small data when its
        `.extern` size is within the -G limit.
        """
        lines = [
            "	.extern	small, 4",
            "	lw	$2,small",
            "	sw	$3,small",
        ]
        expected_lines = [
            ".extern\tsmall, 4",
            "lw\t$2,%gp_rel(small)($gp)",
            "sw\t$3,%gp_rel(small)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:3])

    def test_gp_rel_extern_over_limit(self):
        lines = [
            "	.extern	big, 16",
            "	lw	$2,big",
        ]
        expected_lines = [
            ".extern\tbig, 16",
            "lw\t$2,big",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_extern_sdata_limit_zero(self):
        lines = [
            "	.extern	small, 4",
            "	lw	$2,small",
        ]
        expected_lines = [
            ".extern\tsmall, 4",
            "lw\t$2,small",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=0,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_extern_store_after_load_needs_nop(self):
        """
        The store is one $gp-relative instruction, so nothing fills the
        delay slot of the load before it.
        """
        lines = [
            "	.extern	small, 4",
            "	lw	$2,0($4)",
            "	sw	$2,small",
        ]
        expected_lines = [
            ".extern\tsmall, 4",
            "lw\t$2,0($4)",
            "nop",
            "sw\t$2,%gp_rel(small)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:4])

    def test_gp_rel_extern_over_limit_store_after_load(self):
        """
        The store expands to lui/sw and the lui sits in the delay slot.
        """
        lines = [
            "	.extern	big, 16",
            "	lw	$2,0($4)",
            "	sw	$2,big",
        ]
        expected_lines = [
            ".extern\tbig, 16",
            "lw\t$2,0($4)",
            "sw\t$2,big",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:3])

    def test_gp_rel_extern_with_offset_not_allowed(self):
        """
        Without gp_allow_offset an extern is reached through $gp only at
        offset 0, as a .comm symbol is.
        """
        lines = [
            "	.extern	small, 8",
            "	lw	$2,small+4",
            "	sw	$3,small+4",
        ]
        expected_lines = [
            ".extern\tsmall, 8",
            "lui\t$2,%hi(small+4)",
            "lw\t$2,%lo(small+4)($2)",
            ".set\tnoat",
            "lui\t$at,%hi(small+4)",
            "sw\t$3,%lo(small+4)($at)",
            ".set\tat",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
            gp_allow_offset=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:7])

    def test_gp_rel_extern_with_offset_allowed(self):
        lines = [
            "	.extern	small, 8",
            "	lw	$2,small+4",
            "	sw	$3,small+4",
        ]
        expected_lines = [
            ".extern\tsmall, 8",
            "lw\t$2,%gp_rel(small+4)($gp)",
            "sw\t$3,%gp_rel(small+4)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
            gp_allow_offset=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:3])

    def test_gp_rel_extern_load_address_gp_allow_la_false(self):
        lines = [
            "	.extern	small, 4",
            "	la	$4,small",
        ]
        expected_lines = [
            ".extern\tsmall, 4",
            "la\t$4,small",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
            gp_allow_la=False,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_extern_load_address_gp_allow_la_true(self):
        lines = [
            "	.extern	small, 4",
            "	la	$4,small",
        ]
        expected_lines = [
            ".extern\tsmall, 4",
            "la\t$4,%gp_rel(small)($gp)",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
            gp_allow_la=True,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:2])

    def test_gp_rel_extern_indexed_load_after_load(self):
        """
        An indexed access of an extern never reads $gp: it expands to
        lui/addu, and the lui sits in the delay slot of the load before it.
        """
        lines = [
            "	.extern	small, 4",
            "	lw	$2,0($4)",
            "	lbu	$4,small($2)",
        ]
        expected_lines = [
            ".extern\tsmall, 4",
            "lw\t$2,0($4)",
            ".set\tnoat",
            "lui\t$at,%hi(small)",
            "addu\t$at,$at,$2",
            "lbu\t$4,%lo(small)($at)",
            ".set\tat",
        ]

        mp = MaspsxProcessor(
            lines,
            sdata_limit=8,
        )
        res = mp.process_lines()

        clean_lines = strip_comments(res)
        self.assertEqual(expected_lines, clean_lines[:7])
