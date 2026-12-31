"""RoboFi Demo Formatter: turns a number into the text "Result: <value>"."""
from Framework.core.MicroBot import IOField, MicroBot


class RoboFiDemoFormatter(MicroBot):
    inputs = {
        "value": IOField(type="number", description="Number to format"),
    }
    outputs = {
        "text": IOField(type="string", description="Result: <value>"),
    }

    def execute_bot(self, **inputs):
        value = inputs["value"]
        text = f"Result: {value}"
        print(f"formatter: {text}")
        return {"text": text}
