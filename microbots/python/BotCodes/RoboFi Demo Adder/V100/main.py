"""RoboFi Demo Adder: returns the sum of two numbers."""
from Framework.core.MicroBot import IOField, MicroBot


class RoboFiDemoAdder(MicroBot):
    inputs = {
        "a": IOField(type="number", description="First addend"),
        "b": IOField(type="number", description="Second addend"),
    }
    outputs = {
        "sum": IOField(type="number", description="a plus b"),
    }

    def execute_bot(self, **inputs):
        a, b = inputs["a"], inputs["b"]
        print(f"adder v1: {a!r} + {b!r}")
        return {"sum": a + b}
