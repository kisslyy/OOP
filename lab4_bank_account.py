from typing import ClassVar, Protocol, override, runtime_checkable


class BankAccount:
    owner: str
    _balance: float
    __pin: str

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        if balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")

        self.owner = owner
        self.__pin = pin
        self._balance = balance

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")

        self._balance += amount

    def withdraw(self, amount: float, pin: str) -> None:
        if not self.check_pin(pin):
            raise ValueError("Неверный ПИН-код")
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if amount > self._balance:
            raise ValueError("Недостаточно средств")

        self._balance -= amount

    def check_pin(self, pin: str) -> bool:
        return self.__pin == pin


class SavingsAccount(BankAccount):
    interest_rate: ClassVar[float] = 0.10

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        super().__init__(owner, pin, balance)

    def add_interest(self) -> None:
        self._balance += self._balance * self.interest_rate

    @override
    def withdraw(self, amount: float, pin: str) -> None:
        if amount > self.balance / 2:
            raise ValueError("Нельзя снять больше половины баланса")

        super().withdraw(amount, pin)


@runtime_checkable
class SupportsDeposit(Protocol):
    def deposit(self, amount: float) -> None:
        ...


class Wallet:
    money: float

    def __init__(self) -> None:
        self.money = 0.0

    def deposit(self, amount: float) -> None:
        self.money += amount


def transfer(source: BankAccount, target: SupportsDeposit, amount: float, pin: str) -> None:
    source.withdraw(amount, pin)
    target.deposit(amount)


if __name__ == "__main__":
    account = BankAccount("Иван", "1234", 1000.0)
    account.deposit(500.0)
    account.withdraw(200.0, "1234")
    print(f"Баланс счёта: {account.balance}")

    for withdrawal_amount, entered_pin in ((1400.0, "1234"), (100.0, "0000"), (0.0, "1234")):
        try:
            account.withdraw(withdrawal_amount, entered_pin)
        except ValueError as error:
            print(f"Ошибка снятия: {error}")

    try:
        setattr(account, "balance", 100.0)
    except AttributeError:
        print("Баланс доступен только для чтения")

    try:
        getattr(account, "__pin")
    except AttributeError:
        print("account.__pin вызывает AttributeError")

    # Доступ через искажённое имя обходит инкапсуляцию, поэтому так делать не следует.
    print(f"Доступ через искажённое имя: {getattr(account, '_BankAccount__pin')}")

    savings = SavingsAccount("Мария", "0000", 10000.0)
    savings.add_interest()
    print(f"Баланс накопительного счёта после начисления процентов: {savings.balance}")
    try:
        savings.withdraw(6000.0, "0000")
    except ValueError as error:
        print(f"Ошибка снятия: {error}")
    savings.withdraw(5000.0, "0000")
    print(f"Баланс после снятия: {savings.balance}")

    print(f"issubclass(SavingsAccount, BankAccount): {issubclass(SavingsAccount, BankAccount)}")
    print(f"isinstance(account, BankAccount): {isinstance(account, BankAccount)}")
    print(f"isinstance(savings, BankAccount): {isinstance(savings, BankAccount)}")

    wallet = Wallet()
    print(f"isinstance(wallet, SupportsDeposit): {isinstance(wallet, SupportsDeposit)}")
    transfer(account, wallet, 300.0, "1234")
    print(f"Баланс счёта после перевода: {account.balance}")
    print(f"Баланс кошелька: {wallet.money}")
