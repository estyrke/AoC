import fileinput
from io import StringIO, TextIOBase

from aoc.tools.input import transform_lines

part1_test_input = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

part1_test_output = 16


def part1(inp: TextIOBase):
    answer = 0

    barcodes = transform_lines(inp, str)

    for b in barcodes:
        cycle = 0
        for l in range(1, len(b) + 1):
            for i in range(0, l + 1):
                if len(set(b[i::l]) - set("?")) > 1:
                    break
            else:
                answer += l
                break
        else:
            answer += len(b)
        answer += cycle

    return answer


part2_test_input = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""

part2_test_output = 16


def part2(inp: TextIOBase):
    answer = 0

    barcode = "".join(transform_lines(inp, str))

    cycle = 0
    for l in range(1, len(barcode) + 1):
        for i in range(0, l + 1):
            if len(set(barcode[i::l]) - set("?")) > 1:
                break
        else:
            answer += l
            break
    else:
        answer += len(barcode)
    answer += cycle

    return answer


if __name__ == "__main__":
    inp = "".join(fileinput.input(encoding="utf-8"))
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
