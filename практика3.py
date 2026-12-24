import functools
try:
    import hashlib
except ImportError:
    hashlib = None

MASK32 = 0xFFFFFFFF


def rotl32(x, shift):
    return ((x << shift) | (x >> (32 - shift))) & MASK32


def padding(message):
    data = 0
    for char in message:
        if ord(char) > 127:
            raise ValueError("Только ASCII-символы")
        data = (data << 8) | ord(char)
    msg_len_bits = 8 * len(message)
    data = (data << 1) | 1
    total_bits = msg_len_bits + 1
    zero_bits = (448 - total_bits) % 512
    data = data << zero_bits
    data = (data << 64) | msg_len_bits
    num_blocks = (total_bits + zero_bits + 64) // 512
    mask512 = (1 << 512) - 1
    for idx in range(num_blocks - 1, -1, -1):
        yield (data >> (idx * 512)) & mask512


def genW(x):
    W = [0] * 80
    for i in range(80):
        if i < 16:
            W[i] = (x >> (32 * (15 - i))) & MASK32
        else:
            W[i] = rotl32(W[i - 3] ^ W[i - 8] ^ W[i - 14] ^ W[i - 16], 1)

    def makeGenerator(j):
        return W[j]

    return makeGenerator


def sha1(message):
    H = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
    for x in padding(message):
        W = genW(x)
        A, B, C, D, E = H
        for j in range(80):
            if j < 20:
                f = (B & C) | ((~B & MASK32) & D)
                K = 0x5A827999
            elif j < 40:
                f = B ^ C ^ D
                K = 0x6ED9EBA1
            elif j < 60:
                f = (B & C) | (B & D) | (C & D)
                K = 0x8F1BBCDC
            else:
                f = B ^ C ^ D
                K = 0xCA62C1D6
            temp = (rotl32(A, 5) + f + E + K + W(j)) & MASK32
            E = D
            D = C
            C = rotl32(B, 30)
            B = A
            A = temp
        H[0] = (H[0] + A) & MASK32
        H[1] = (H[1] + B) & MASK32
        H[2] = (H[2] + C) & MASK32
        H[3] = (H[3] + D) & MASK32
        H[4] = (H[4] + E) & MASK32
    return makeHashStr(H)


def makeHashStr(H):
    res = hex(functools.reduce(lambda a, b: (a << 32) | b, H, 0))[2:]
    return res if len(res) == 40 else "0" * (40 - len(res)) + res


# ----- Тесты -----
tests = [
    ("", "da39a3ee5e6b4b0d3255bfef95601890afd80709"),
    ("abc", "a9993e364706816aba3e25717850c26c9cd0d89d"),
    ("a" * 55, "c1c8bbdc22796e28c0e15163d20899b65621d65a"),
    ("a" * 56, "c2db330f6083854c99d4b5bfb6e8f29f201be699"),
    ("a" * 64, "0098ba824b5c16427bd7a1122a5a442a25ec644d"),
    ("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq", "84983e441c3bd26ebaae4aa1f95129e5e54670f1"),
    ("The quick brown fox jumps over the lazy dog", "2fd4e1c67a2d28fced849ee1bb76e7391b93eb12"),
    ("The quick brown fox jumps over the lazy cog", "de9f2c7fd25e1b3afad3e85a0bd17d9b100db4b3"),
]
for msg, ref_hex in tests:
    if hashlib is not None:
        expected = hashlib.sha1(msg.encode("ascii")).hexdigest()
    else:
        expected = ref_hex
    my_hash = sha1(msg)
    status = "OK" if my_hash == expected else "ERR"
    label = msg if len(msg) <= 10 else f"{msg[:10]}... (len = {len(msg)})"
    print(f"[{status}] {label:25} -> {my_hash}")
    assert my_hash == expected, f"Не совпало для {msg}"
print("--Все тесты пройдены--")

# ----- Лавинный эффект -----
hash_dog = sha1("The quick brown fox jumps over the lazy dog")
hash_cog = sha1("The quick brown fox jumps over the lazy cog")
diff_bits = bin(int(hash_dog, 16) ^ int(hash_cog, 16)).count("1")
print("Лавинный эффект:")
print(f"dog -> {hash_dog}\ncog -> {hash_cog}")
print(f"Изменилось {diff_bits} из 160 бит ({diff_bits / 160 * 100:.2f}%)")
