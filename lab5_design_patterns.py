from typing import Protocol


class EmailNotification:
    @staticmethod
    def send(message: str) -> str:
        return f"[EMAIL] {message}"


class SmsNotification:
    @staticmethod
    def send(message: str) -> str:
        return f"[SMS] {message}"


class PushNotification:
    @staticmethod
    def send(message: str) -> str:
        return f"[PUSH] {message}"


Notification = EmailNotification | SmsNotification | PushNotification


def create_notification(kind: str) -> Notification:
    if kind == "email":
        return EmailNotification()
    if kind == "sms":
        return SmsNotification()
    if kind == "push":
        return PushNotification()

    raise ValueError(f"Неизвестный тип уведомления: {kind}")


class FahrenheitSensor:
    temperature: float

    def __init__(self, temperature: float) -> None:
        self.temperature = temperature

    def get_fahrenheit(self) -> float:
        return self.temperature


class CelsiusSensor(Protocol):
    def get_celsius(self) -> float:
        ...


class CelsiusAdapter:
    sensor: FahrenheitSensor

    def __init__(self, sensor: FahrenheitSensor) -> None:
        self.sensor = sensor

    def get_celsius(self) -> float:
        return (self.sensor.get_fahrenheit() - 32) * 5 / 9


def show_temperature(sensor: CelsiusSensor) -> None:
    print(f"Температура: {sensor.get_celsius():.1f} °C")


class DeliveryStrategy(Protocol):
    def cost(self, weight: float) -> float:
        ...


class StandardDelivery:
    @staticmethod
    def cost(weight: float) -> float:
        return weight * 10


class ExpressDelivery:
    @staticmethod
    def cost(weight: float) -> float:
        return weight * 25


class PickupDelivery:
    @staticmethod
    def cost(weight: float) -> float:
        _ = weight
        return 0.0


class Order:
    weight: float
    delivery: DeliveryStrategy

    def __init__(self, weight: float, delivery: DeliveryStrategy) -> None:
        self.weight = weight
        self.delivery = delivery

    def total(self) -> float:
        return self.delivery.cost(self.weight)

    def set_delivery(self, delivery: DeliveryStrategy) -> None:
        self.delivery = delivery


if __name__ == "__main__":
    for notification_kind in ("email", "sms", "push"):
        print(create_notification(notification_kind).send("Заказ готов"))

    try:
        create_notification("pigeon")
    except ValueError as error:
        print(f"Ошибка фабрики: {error}")

    show_temperature(CelsiusAdapter(FahrenheitSensor(212.0)))
    show_temperature(CelsiusAdapter(FahrenheitSensor(32.0)))

    order = Order(2.0, StandardDelivery())
    print(f"Стандартная доставка: {order.total()}")
    order.set_delivery(ExpressDelivery())
    print(f"Экспресс-доставка: {order.total()}")
    order.set_delivery(PickupDelivery())
    print(f"Самовывоз: {order.total()}")
