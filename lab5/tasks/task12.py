"""Задание 12. Цифровая подпись и её проверка.

В учебных целях вместо ECDSA используется HMAC-SHA256: подпись зависит
и от сообщения, и от секретного ключа. Подмена сообщения ломает проверку.
"""

import hashlib
import hmac


def sign(message, private_key):
    """Hex-подпись сообщения секретным ключом."""
    return hmac.new(private_key.encode("utf-8"), message.encode("utf-8"),
                    hashlib.sha256).hexdigest()


def verify(message, signature, private_key):
    """Сравнение подписи в постоянном времени."""
    expected = sign(message, private_key)
    return hmac.compare_digest(expected, signature)


def run():
    key = "secret-key"
    message = "transfer 10 BTC"
    signature = sign(message, key)
    print("Сообщение: {}".format(message))
    print("Подпись: {}...".format(signature[:24]))
    print("Проверка верной подписи: {}".format(verify(message, signature, key)))
    print("Проверка при подмене сообщения: {}".format(
        verify("transfer 100 BTC", signature, key)))
    print("Проверка с чужим ключом: {}".format(
        verify(message, signature, "other-key")))
