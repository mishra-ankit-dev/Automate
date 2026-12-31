"""RoboFi Demo Adder v2: validates the inputs and rounds the sum."""
from Framework.core.MicroBot import IOField, MicroBot, MicroBotError


def _number(name, value):
    # bool is an int subclass in Python; reject it explicitly.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise MicroBotError(
            "not_a_number",
            f"Input '{name}' must be a number, got {type(value).__name__}: {value!r}",
        )
    return value


class RoboFiDemoAdder(MicroBot):
    inputs = {
        "a": IOField(type="number", description="First addend"),
        "b": IOField(type="number", description="Second addend"),
    }
    outputs = {
        "sum": IOField(type="number", description="a plus b, rounded to 6 places"),
    }

    def execute_bot(self, **inputs):
        a = _number("a", inputs["a"])
        b = _number("b", inputs["b"])
        total = round(a + b, 6)
        print(f"adder v2: {a!r} + {b!r} = {total!r}")
        return {"sum": total}
