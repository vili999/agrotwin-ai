import json
import unittest

from unittest.mock import patch

from agrotwin.tool_agent import ToolAgent
from agrotwin.simulator import Simulator


class ToolAgentTests(unittest.TestCase):

    def setUp(self):
        self.agent = ToolAgent()
        self.reading = Simulator(
            soil_moisture_pct=17
        ).step(rainfall_mm=0)

    def test_successful_tool_call(self):
        tool_response = {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "function": {
                        "name": "get_current_conditions",
                        "arguments": {}
                    }
                }
            ]
        }

        final_response = {
            "role": "assistant",
            "content": "I recommend starting irrigation."
        }

        with patch.object(
            self.agent,
            "chat",
            side_effect=[tool_response, final_response]
        ) as mock_chat:

            result = self.agent.ask(
                "Should I irrigate?",
                self.reading
            )

            self.assertEqual(
                result["tools_used"],
                ["get_current_conditions"]
            )

            self.assertEqual(
                result["answer"],
                "I recommend starting irrigation."
            )

            self.assertEqual(mock_chat.call_count, 2)

            messages = mock_chat.call_args.args[0]
            tool_data = json.loads(messages[-1]["content"])

            self.assertEqual(
                tool_data["recommended_action"], "START"
            )

    def test_unknown_tool_is_rejected(self):
        response = {
            "role": "assistant",
            "tool_calls": [
                {
                    "function": {
                        "name": "unknown_tool",
                        "arguments": {}
                    }
                }
            ]
        }

        with patch.object(
            self.agent, "chat", return_value=response
        ):
            with self.assertRaises(ValueError):
                self.agent.ask("Test", self.reading)

    def test_missing_tool_call_is_rejected(self):
        response = {
            "role": "assistant",
            "content": "An answer without sensor data."
        }

        with patch.object(
            self.agent, "chat", return_value=response
        ):
            with self.assertRaises(ValueError):
                self.agent.ask("Test", self.reading)

    def test_invalid_arguments_are_rejected(self):
        response = {
            "role": "assistant",
            "tool_calls": [
                {
                    "function": {
                        "name": "get_current_conditions",
                        "arguments": {"invalid": True}
                    }
                }
            ]
        }

        with patch.object(
            self.agent, "chat", return_value=response
        ):
            with self.assertRaises(ValueError):
                self.agent.ask("Test", self.reading)


if __name__ == "__main__":
    unittest.main()