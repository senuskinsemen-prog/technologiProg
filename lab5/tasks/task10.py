"""Задание 10. Учёт транзакций по адресу.

Нужно выбрать все транзакции, где адрес выступает отправителем или
получателем, и посчитать баланс: поступления минус списания.
"""

TRANSACTIONS = [
    ("Alice", "Bob", 50),
    ("Bob", "Alice", 20),
    ("Alice", "Carol", 10),
    ("Carol", "Alice", 5),
]


def select_by_address(txs, address):
    return [tx for tx in txs if tx[0] == address or tx[1] == address]


def balance(txs, address):
    incoming = sum(amount for sender, receiver, amount in txs
                   if receiver == address)
    outgoing = sum(amount for sender, receiver, amount in txs
                   if sender == address)
    return incoming - outgoing


def run():
    address = "Alice"
    selected = select_by_address(TRANSACTIONS, address)
    print("Транзакции {} ({} шт.):".format(address, len(selected)))
    for sender, receiver, amount in selected:
        print("  {} -> {}: {}".format(sender, receiver, amount))
    print("\nБаланс {}: {}".format(address, balance(TRANSACTIONS, address)))
