"""Pure-Python compatible implementation of the StegCloak JS library.

This mirrors the parts of https://github.com/KuroLabs/stegcloak used by
Gimkit clients:

    new StegCloak(true, false).hide(message, password, cover)

It also supports ``reveal`` and the other constructor modes so hidden text can
be checked without Node.js.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import random

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


_ZWC = ["\u200c", "\u200d", "\u2061", "\u2062", "\u2063", "\u2064"]
_TABLE_MAP = [
    _ZWC[0] + _ZWC[1],
    _ZWC[0] + _ZWC[2],
    _ZWC[0] + _ZWC[3],
    _ZWC[1] + _ZWC[2],
    _ZWC[1] + _ZWC[3],
    _ZWC[2] + _ZWC[3],
]

_MIN_SEQUENCE_LENGTH = 4
_MAX_SEQUENCE_LENGTH = 31
_MAX_MATCH_DISTANCE = 32767
_PREFIX_HASH_TABLE_SIZE = 65537
_MAX_BUCKET_LENGTH = 64


def _lzutf8_compress_utf8(data: bytes) -> bytes:
    """Port of lzutf8's Compressor.compressBlock (v0.5.8)."""
    if not data:
        return b""

    buckets: dict[int, list[int]] = {}
    output = bytearray()
    latest_match_end = 0
    input_stream_offset = 1
    input_length = len(data)

    def bucket_index_for(position: int) -> int:
        return (
            data[position] * 7880599
            + data[position + 1] * 39601
            + data[position + 2] * 199
            + data[position + 3]
        ) % _PREFIX_HASH_TABLE_SIZE

    def find_longest_match(position: int, bucket_index: int):
        bucket = buckets.get(bucket_index)
        if not bucket:
            return None

        longest_distance = None
        longest_length = 0

        for stream_position in reversed(bucket):
            tested_position = stream_position - input_stream_offset
            tested_distance = position - tested_position
            if longest_distance is None:
                length_to_surpass = _MIN_SEQUENCE_LENGTH - 1
            elif longest_distance < 128 and tested_distance >= 128:
                length_to_surpass = longest_length + (longest_length >> 1)
            else:
                length_to_surpass = longest_length

            if (
                tested_distance > _MAX_MATCH_DISTANCE
                or length_to_surpass >= _MAX_SEQUENCE_LENGTH
                or position + length_to_surpass >= input_length
            ):
                break

            if data[tested_position + length_to_surpass] != data[
                position + length_to_surpass
            ]:
                continue

            offset = 0
            while True:
                if (
                    position + offset == input_length
                    or data[tested_position + offset] != data[position + offset]
                ):
                    if offset > length_to_surpass:
                        longest_distance = tested_distance
                        longest_length = offset
                    break
                if offset == _MAX_SEQUENCE_LENGTH:
                    return tested_distance, _MAX_SEQUENCE_LENGTH
                offset += 1

        if longest_distance is not None:
            return longest_distance, longest_length
        return None

    for read_position in range(input_length):
        input_value = data[read_position]
        within_matched_range = read_position < latest_match_end

        if read_position > input_length - _MIN_SEQUENCE_LENGTH:
            if not within_matched_range:
                output.append(input_value)
            continue

        bucket_index = bucket_index_for(read_position)
        if not within_matched_range:
            match = find_longest_match(read_position, bucket_index)
            if match is not None:
                distance, length = match
                if distance < 128:
                    output.append(192 | length)
                    output.append(distance)
                else:
                    output.append(224 | length)
                    output.append(distance >> 8)
                    output.append(distance & 255)
                latest_match_end = read_position + length
                within_matched_range = True

        if not within_matched_range:
            output.append(input_value)

        bucket = buckets.setdefault(bucket_index, [])
        if len(bucket) == _MAX_BUCKET_LENGTH - 1:
            bucket[:] = bucket[-32:]
        bucket.append(input_stream_offset + read_position)

    return bytes(output)


def _lzutf8_decompress_utf8(data: bytes) -> bytes:
    """Port of lzutf8's Decompressor.decompressBlock (single-block use)."""
    output = bytearray()
    read_position = 0
    input_length = len(data)

    while read_position < input_length:
        input_value = data[read_position]

        if input_value >> 6 != 3:
            output.append(input_value)
            read_position += 1
            continue

        sequence_length_identifier = input_value >> 5
        if read_position == input_length - 1 or (
            read_position == input_length - 2 and sequence_length_identifier == 7
        ):
            raise ValueError("Truncated LZUTF8 pointer sequence")

        if data[read_position + 1] >> 7 == 1:
            output.append(input_value)
            read_position += 1
            continue

        match_length = input_value & 31
        if sequence_length_identifier == 6:
            match_distance = data[read_position + 1]
            read_position += 2
        else:
            match_distance = (data[read_position + 1] << 8) | data[read_position + 2]
            read_position += 3

        match_position = len(output) - match_distance
        if match_position < 0:
            raise ValueError("Invalid LZUTF8 match distance")
        for offset in range(match_length):
            output.append(output[match_position + offset])

    return bytes(output)


def _compress_string(text: str) -> bytes:
    return _lzutf8_compress_utf8(text.encode("utf-8"))


def _decompress_bytes(data: bytes) -> str:
    return _lzutf8_decompress_utf8(data).decode("utf-8", errors="replace")


def _complement(data: bytes) -> bytes:
    return bytes((~value) & 0xFF for value in data)


def _derive_key_iv(password: str, salt: bytes) -> tuple[bytes, bytes]:
    derived = hashlib.pbkdf2_hmac(
        "sha512", password.encode("utf-8"), salt, 10000, dklen=48
    )
    return derived[:16], derived[16:]


def _encrypt(password: str, data: bytes, integrity: bool) -> bytes:
    salt = os.urandom(8)
    iv, key = _derive_key_iv(password, salt)

    encryptor = Cipher(algorithms.AES(key), modes.CTR(iv)).encryptor()
    payload = encryptor.update(data) + encryptor.finalize()

    if integrity:
        digest = hmac.new(key, data, hashlib.sha256).digest()
        return salt + digest + payload
    return salt + payload


def _decrypt(password: str, data: bytes, integrity: bool) -> bytes:
    if len(data) < 8:
        raise ValueError("Invalid StegCloak payload")

    salt = data[:8]
    if integrity:
        if len(data) < 40:
            raise ValueError("Invalid StegCloak payload")
        hmac_data = data[8:40]
        encrypted = data[40:]
    else:
        hmac_data = None
        encrypted = data[8:]

    iv, key = _derive_key_iv(password, salt)
    decryptor = Cipher(algorithms.AES(key), modes.CTR(iv)).decryptor()
    decrypted = decryptor.update(encrypted) + decryptor.finalize()

    if integrity:
        digest = hmac.new(key, decrypted, hashlib.sha256).digest()
        if not hmac.compare_digest(hmac_data, digest):
            raise ValueError("Wrong password or wrong payload (Hmac Integrity failure)")
    return decrypted


def _byte_to_bin(data: bytes) -> str:
    return "".join(f"{value:08b}" for value in data)


def _bin_to_bytes(bits: str) -> bytes:
    return bytes(int(bits[index : index + 8], 2) for index in range(0, len(bits), 8))


def _find_optimal(secret: str, characters: list[str]) -> list[str]:
    """Port of compact.js findOptimal, including its JS object ordering quirks."""
    per_char: dict[str, dict[int, int]] = {char: {} for char in characters}
    size = len(secret)
    index = 0

    while index < size:
        count = 1
        while index < size - 1 and secret[index] == secret[index + 1]:
            count += 1
            index += 1
        if count >= 2:
            char = secret[index]
            if char in per_char:
                iteration = count
                while iteration >= 2:
                    per_char[char][iteration] = per_char[char].get(iteration, 0) + (
                        count // iteration
                    ) * (iteration - 1)
                    iteration -= 1
        index += 1

    optimal: list[list] = []
    for char in characters:
        # JS enumerates integer-like object keys in ascending numeric order.
        for count in sorted(per_char[char]):
            optimal.append([char + str(count), per_char[char][count]])

    ranked = sorted(optimal, key=lambda entry: -entry[1])
    required = [
        entry[0][0] for entry in ranked if len(entry[0]) > 1 and entry[0][1] == "2"
    ][:2]

    if len(required) != 2:
        extra = [char for char in characters if char not in required]
        required.extend(extra[: 2 - len(required)])

    return sorted(required)


def _compress_flag(first: str, second: str) -> str:
    return _ZWC[_TABLE_MAP.index(first + second)]


def _extract_compress_flag(flag: str) -> list[str]:
    return list(_TABLE_MAP[_ZWC.index(flag)])


def _recursive_replace(
    data: str, patterns: list[str], replacements: list[str]
) -> str:
    for pattern, replacement in zip(reversed(patterns), reversed(replacements)):
        data = data.replace(pattern, replacement)
    return data


def _shrink(secret: str) -> str:
    repeat_chars = _find_optimal(secret, _ZWC[:4])
    stream = _recursive_replace(
        secret,
        [char + char for char in repeat_chars],
        [_ZWC[4], _ZWC[5]],
    )
    return _compress_flag(*repeat_chars) + stream


def _expand(secret: str) -> str:
    if not secret:
        raise ValueError("Invisible stream not detected")
    flag = secret[0]
    repeat_chars = _extract_compress_flag(flag)
    return _recursive_replace(
        secret[1:],
        [_ZWC[4], _ZWC[5]],
        [char + char for char in repeat_chars],
    )


def _data_to_zwc(
    integrity: bool, encrypt: bool, bits: str
) -> str:
    if integrity and encrypt:
        flag = _ZWC[0]
    elif encrypt:
        flag = _ZWC[1]
    else:
        flag = _ZWC[2]

    chars = [flag]
    for index in range(0, len(bits), 2):
        pair = bits[index : index + 2]
        chars.append(_ZWC[int(pair, 2)])
    return "".join(chars)


def _zwc_to_data(secret: str):
    if not secret:
        raise ValueError("Invisible stream not detected")

    flag_index = _ZWC.index(secret[0]) if secret[0] in _ZWC else -1
    if flag_index == 0:
        encrypt, integrity = True, True
    elif flag_index == 1:
        encrypt, integrity = True, False
    elif flag_index == 2:
        encrypt, integrity = False, False
    else:
        raise ValueError("Invalid StegCloak flag")

    bits = []
    for char in secret[1:]:
        if char not in _ZWC:
            raise ValueError("Invalid StegCloak stream")
        bits.append(format(_ZWC.index(char), "02b"))
    return {
        "encrypt": encrypt,
        "integrity": integrity,
        "data": _bin_to_bytes("".join(bits)),
    }


def _detach(text: str) -> str:
    detached = ""
    for word in text.split(" "):
        if any(char in _ZWC for char in word):
            limit = len(word)
            for index, char in enumerate(word):
                if char not in _ZWC:
                    limit = index
                    break
            detached = word[:limit]
    if not detached:
        raise ValueError(
            "Invisible stream not detected! Please copy and paste the StegCloak text sent by the sender."
        )
    return detached


def _embed(cover: str, stream: str) -> str:
    words = cover.split(" ")
    target_index = random.randrange(len(words) // 2)
    return " ".join(
        words[: target_index + 1]
        + [stream + words[target_index + 1]]
        + words[target_index + 2 :]
    )


class StegCloak:
    def __init__(self, encrypt: bool = True, integrity: bool = False):
        self.encrypt = encrypt
        self.integrity = integrity

    @staticmethod
    def zwc():
        return list(_ZWC)

    def hide(
        self,
        message: str,
        password: str,
        cover: str = "This is a confidential text",
    ) -> str:
        if len(cover.split(" ")) == 1:
            raise ValueError("Minimum two words required")

        secret = _complement(_compress_string(message))

        if self.encrypt:
            payload = _encrypt(password, secret, self.integrity)
        else:
            payload = secret

        bits = _byte_to_bin(payload)
        if self.integrity and self.encrypt:
            concealed = _data_to_zwc(True, True, bits)
        elif self.encrypt:
            concealed = _data_to_zwc(False, True, bits)
        else:
            concealed = _data_to_zwc(False, False, bits)

        stream = _shrink(concealed)
        return _embed(cover, stream)

    def reveal(self, secret: str, password: str) -> str:
        detached = _detach(secret)
        expanded = _expand(detached)
        info = _zwc_to_data(expanded)

        data = info["data"]
        if info["encrypt"]:
            data = _decrypt(password, data, info["integrity"])

        return _decompress_bytes(_complement(data))


def hide(
    message: str,
    password: str,
    cover: str = "This is a confidential text",
) -> str:
    return StegCloak(True, False).hide(message, password, cover)


def reveal(secret: str, password: str) -> str:
    return StegCloak(True, False).reveal(secret, password)
