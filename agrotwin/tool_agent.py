import json

from dataclasses import asdict
from urllib.request import Request, urlopen

from agrotwin.agent import AgricultureAgent
from agrotwin.simulator import Reading


class ToolAgent(AgricultureAgent):

    TOOLS = [
        {
            "type": "function",
            "function": {
                "name": "get_current_conditions",
                "description": (
                    "Get current simulated sensor measurements, "
                    "pump status and irrigation recommendation."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }
    ]

    def get_current_conditions(self, reading):
        return {
            "sensor_data": asdict(reading),
            "recommended_action": self.recommend_action(reading)
        }

    def chat(self, messages, tools=None):
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": False
        }

        if tools:
            payload["tools"] = tools

        request = Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urlopen(request, timeout=120) as response:
            return json.load(response)["message"]

    def ask(self, question: str, reading: Reading):
        messages = [
            {
                "role": "system",
                "content": (
                    "You are AgroTwin AI. Use the "
                    "get_current_conditions tool before "
                    "answering questions about the simulation. "
                    "Use only the returned data. "
                    "Do not invent measurements or claim "
                    "that devices have been activated."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ]

        message = self.chat(messages, self.TOOLS)
        messages.append(message)

        tools_used = []

        for call in message.get("tool_calls", []):
            function = call["function"]
            name = function["name"]
            arguments = function.get("arguments", {})

            if name != "get_current_conditions" or arguments != {}:
                raise ValueError("Invalid tool request")

            result = self.get_current_conditions(reading)

            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result)
            })

            tools_used.append(name)

        if not tools_used:
            raise ValueError("The model did not request sensor data")

        final_message = self.chat(messages)

        answer = final_message["content"]
        answer = answer.rsplit("</think>", 1)[-1].strip()

        return {
            "answer": answer,
            "tools_used": tools_used
        }