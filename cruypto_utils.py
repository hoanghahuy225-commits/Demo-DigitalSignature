import secrets
import math

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization


def _is_probable_prime(n, rounds=40):
    """Kiểm tra nguyên tố xác suất bằng Miller-Rabin."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False

    r = 0
    d = n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)

        if x == 1 or x == n - 1:
            continue

        witness_found = True
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                witness_found = False
                break

        if witness_found:
            return False

    return True


def _generate_prime(bits):
    """Sinh số nguyên tố có đúng số bit mong muốn."""
    while True:
        candidate = secrets.randbits(bits)
        candidate |= (1 << (bits - 1))
        candidate |= 1

        if _is_probable_prime(candidate):
            return candidate


def _extended_gcd(a, b):
    """Thuật toán Euclid mở rộng: trả về (gcd, x, y) sao cho ax + by = gcd."""
    if b == 0:
        return a, 1, 0
    gcd, x1, y1 = _extended_gcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return gcd, x, y


def _mod_inverse(a, m):
    """Tính nghịch đảo modulo: a^-1 mod m."""
    gcd, x, _ = _extended_gcd(a, m)
    if gcd != 1:
        raise ValueError("Không tồn tại nghịch đảo modulo.")
    return x % m


def generate_rsa_keypair(key_size=2048):
    """
    Tự sinh khóa RSA:
    - tự sinh p, q
    - tự tính n, phi, d
    - sau đó dựng private/public key object để tương thích code cũ
    """
    if key_size < 1024:
        raise ValueError("key_size nên từ 1024 bit trở lên.")

    e = 65537
    half_bits = key_size // 2

    while True:
        p = _generate_prime(half_bits)
        q = _generate_prime(key_size - half_bits)

        if p == q:
            continue

        n = p * q
        if n.bit_length() != key_size:
            continue

        phi = (p - 1) * (q - 1)

        if math.gcd(e, phi) != 1:
            continue

        d = _mod_inverse(e, phi)
        break

    dmp1 = d % (p - 1)
    dmq1 = d % (q - 1)
    iqmp = _mod_inverse(q, p)

    public_numbers = rsa.RSAPublicNumbers(e, n)
    private_numbers = rsa.RSAPrivateNumbers(
        p=p,
        q=q,
        d=d,
        dmp1=dmp1,
        dmq1=dmq1,
        iqmp=iqmp,
        public_numbers=public_numbers
    )

    private_key = private_numbers.private_key()
    public_key = private_key.public_key()

    return private_key, public_key


def save_private_key_to_pem(private_key, file_path, password=None):
    """Lưu private key ra file PEM."""
    if password is not None:
        encryption = serialization.BestAvailableEncryption(password.encode("utf-8"))
    else:
        encryption = serialization.NoEncryption()

    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=encryption
    )

    with open(file_path, "wb") as f:
        f.write(pem)


def save_public_key_to_pem(public_key, file_path):
    """Lưu public key ra file PEM."""
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(file_path, "wb") as f:
        f.write(pem)


def load_private_key_from_pem(file_path, password=None):
    """Đọc private key từ file PEM."""
    with open(file_path, "rb") as f:
        key_data = f.read()

    if password is not None:
        password = password.encode("utf-8")

    private_key = serialization.load_pem_private_key(
        key_data,
        password=password
    )
    return private_key


def load_public_key_from_pem(file_path):
    """Đọc public key từ file PEM."""
    with open(file_path, "rb") as f:
        key_data = f.read()

    public_key = serialization.load_pem_public_key(key_data)
    return public_key


def sign_text(private_key, text):
    """
    Ký văn bản bằng RSA-PSS + SHA-256.
    Bước băm được thực hiện bên trong khi gọi hashes.SHA256().
    """
    if isinstance(text, str):
        text = text.encode("utf-8")

    signature = private_key.sign(
        text,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return signature


def verify_text_signature(public_key, text, signature):
    """
    Xác minh chữ ký bằng RSA-PSS + SHA-256.
    """
    if isinstance(text, str):
        text = text.encode("utf-8")

    try:
        public_key.verify(
            signature,
            text,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False