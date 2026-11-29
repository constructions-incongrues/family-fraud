"""The 65816 mini-assembler (ADR-0003): each instruction it knows, labels, branches, and refusals."""
import pytest

import familyfraud as G


@pytest.mark.parametrize("line, code", [
    ("php", "08"), ("plp", "28"), ("pha", "48"), ("pla", "68"), ("phx", "da"), ("plx", "fa"), ("phy", "5a"), ("ply", "7a"),
    ("rtl", "6b"), ("rts", "60"), ("inx", "e8"), ("iny", "c8"), ("dex", "ca"), ("dey", "88"), ("clc", "18"), ("sec", "38"),
    ("tax", "aa"), ("txa", "8a"), ("tay", "a8"), ("tya", "98"), ("nop", "ea"), ("xba", "eb"), ("cld", "d8"),
    ("asl a", "0a"), ("lsr a", "4a"), ("rol a", "2a"), ("ror a", "6a"),
    ("rep #$30", "c2 30"), ("sep #$20", "e2 20"),
    ("lda #$12", "a9 12"), ("lda #$1234", "a9 34 12"), ("ldx #$00", "a2 00"), ("ldx #$000c", "a2 0c 00"),
    ("ldy #$0004", "a0 04 00"), ("cmp #$0001", "c9 01 00"), ("cpx #$000c", "e0 0c 00"), ("cpy #$0002", "c0 02 00"),
    ("and #$3def", "29 ef 3d"), ("ora #$2108", "09 08 21"), ("eor #$ace1", "49 e1 ac"), ("adc #$0001", "69 01 00"),
    ("lda $0646", "ad 46 06"), ("sta $06ba", "8d ba 06"), ("ldx $0646", "ae 46 06"), ("stz $0646", "9c 46 06"),
    ("lda $7e0701", "af 01 07 7e"), ("sta $004300", "8f 00 43 00"),
    ("lda $7e0701,x", "bf 01 07 7e"), ("sta $7e0334,x", "9f 34 03 7e"), ("lda $7e0334,x", "bf 34 03 7e"),
    ("lda $01,s", "a3 01"), ("sta $01,s", "83 01"), ("eor $01,s", "43 01"), ("and $03,s", "23 03"), ("adc $01,s", "63 01"),
    ("ora $01,s", "03 01"),
    ("jsl $008149", "22 49 81 00"), ("jml $0093dc", "5c dc 93 00"), ("jsr $93d7", "20 d7 93"),
])
def test_each_instruction_encodes_as_the_65816_does(line, code):
    assert G.assemble([line], 0x018000).hex(" ") == code


def test_labels_and_branches_forward_and_backward():
    code = G.assemble(["loop:", "dex", "bne loop", "beq done", "nop", "done:", "rtl"], 0x01ee40)
    assert code.hex(" ") == "ca d0 fd f0 01 ea 6b"


def test_comments_and_blank_lines_are_ignored():
    assert G.assemble(["  ; nothing", "", "rtl   ; back"], 0x018000) == b"\x6b"


def test_a_label_can_be_an_absolute_operand():
    code = G.assemble(["jsl entry", "rtl", "entry:", "rtl"], 0x01ee40)
    assert code.hex(" ") == "22 45 ee 01 6b 6b"


@pytest.mark.parametrize("lines, message", [
    (["mvn $00,$00"], "unknown instruction"),
    (["lda ($12),y"], "unknown instruction"),
    (["bne nowhere"], "unknown label"),
    (["x:", "x:"], "label defined twice"),
    (["far:"] + ["nop"] * 130 + ["bne far"], "branch out of range"),
    (["rep #$1234"], "8-bit operand"),
])
def test_what_it_does_not_know_is_refused(lines, message):
    with pytest.raises(AssertionError, match=message):
        G.assemble(lines, 0x018000)


def test_the_option_defaults_code_assembles_to_its_former_bytes():
    former = bytes([0x22, 0x49, 0x81, 0x00, 0x08, 0xE2, 0x20]) + b"".join(
        bytes([0xA9, v, 0x8D, 0xBA + i, 0x06]) for i, v in enumerate((0, 1, 0, 1))) + bytes([0x28, 0x6B])
    assert G.option_code({"think_music": False, "bullseye_round": False}) == former
