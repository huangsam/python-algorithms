def zig_zag(content: str, k: int) -> list[list[str]]:
    """Driver function for zig-zag."""
    frame = [[" "] * len(content) for _ in range(k)]
    xn, yn = len(frame[0]), len(frame)

    def fill(x: int, y: int, direction: str = "down") -> None:
        # Frame fill is complete
        if x >= xn - 1:
            return

        # Fill frame with letters
        if direction == "down":
            while x < xn and y < yn:
                frame[y][x] = content[x]
                x += 1
                y += 1
            fill(x - 1, y - 1, direction="up")
        else:
            while x < xn and y >= 0:
                frame[y][x] = content[x]
                x += 1
                y -= 1
            fill(x - 1, y + 1, direction="down")

    fill(0, 0, direction="down")
    return frame


def print_frame(frame: list[list[str]]) -> None:
    for row in frame:
        print(" ".join(row))


def main() -> None:
    sentence = "thisisazigzag"
    print_frame(zig_zag(sentence, 8))
    print("\n===\n")
    print_frame(zig_zag(sentence, 4))
    print("\n===\n")
    print_frame(zig_zag(sentence, 2))


if __name__ == "__main__":
    main()
