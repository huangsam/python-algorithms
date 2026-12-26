# https://www.geeksforgeeks.org/c-program-for-tower-of-hanoi/
def hanoi3(n: int, src: str = "A", dst: str = "C", piv: str = "B") -> None:
    if n == 0:
        return
    hanoi3(n - 1, src, piv, dst)
    print(f"Move disk {n} from {src} to {dst}")
    hanoi3(n - 1, piv, dst, src)


# https://www.geeksforgeeks.org/recursive-tower-hanoi-using-4-pegs-rods/
def hanoi4(n: int, src: str = "A", dst: str = "D", piv1: str = "B", piv2: str = "C") -> None:
    if n == 0:
        return
    if n == 1:
        print(f"Move disk 1 from {src} to {dst}")
        return
    hanoi4(n - 2, src, piv1, dst, piv2)
    print(f"Move disk {n - 1} from {src} to {piv2}")
    print(f"Move disk {n} from {src} to {dst}")
    print(f"Move disk {n - 1} from {piv2} to {dst}")
    hanoi4(n - 2, piv1, dst, src, piv2)
