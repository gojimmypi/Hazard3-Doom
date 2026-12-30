def pattern(bank, addr):
    value = (addr ^ (addr >> 5) ^ ((addr >> 10) << 3) ^ 5 ^ bank) & 31
    return value ^ (31 if bank >= 32 and addr & 1 else 0)


if __name__ == '__main__':
    for bank in range(64):
        with open(f'bank{bank:02}.hex', 'w') as f:
            for addr in range(4096):
                print(f'{pattern(bank, addr):02x}', file=f)
