from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from textwrap import dedent
from dotenv import load_dotenv

from pydantic_ai import Agent
from pydantic_ai.models.gemini import GeminiModel

load_dotenv()

def validate_environment() -> None:
    required_vars = ["GOOGLE_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        sys.exit(1)
SYSTEM_PROMPT = dedent(
    """\
    You are a professional developer specializing in shell commands.
    Your task is to generate the correct shell commands based on the 
    user's request.
    IMPORTANT: ALWAYS USE THE SAME LANGUAGE AS THE USER PROMPT IN 
    YOUR RESPONSE.
     Process:
    1. Think Aloud: Use the `think` function to explain your reasoning. 
    Justify why you chose a particular command, considering efficiency,
    safety, and best practices.
    2. Provide the Final Command: Use the `answer` function to present
    the final shell command concisely.
"""
)


@dataclass
class Answer:
    success: bool
    cmd: str | None
    failure: str | None


agent = Agent(
    model=GeminiModel("gemini-2.5-flash"),
    system_prompt=SYSTEM_PROMPT,
    result_type=Answer,
)


@agent.tool_plain
def think(s: str) -> None:
    """Communicate your thought process to the user.
    Args:
        s (str): A description of your reasoning or decision-making process.
    """
    print(f"(AI Thinking): {s}\n")


@agent.tool_plain
def answer(success: bool, cmd: str | None, failure: str | None) -> Answer:
    """Provide the final shell command or explain why it couldn't be generated.
    Args:
        success (bool): Indicates whether a shell command was successfully generated.
        cmd (str | None): The generated shell command if `success` is True.
            It must be a single-line command. If `success` is False, this should be None.
        failure (str | None): If `success` is False, provide a reason why the command
            could not be generated. If `success` is True, this should be None.
    Returns:
        Answer: A structured response that will be processed for the user.
    """
    return Answer(success, cmd, failure)


def main() -> None:
    validate_environment()
    
    user_prompt = " ".join(sys.argv[1:]).strip()
    if not user_prompt:
        print("Error: No prompt provided")
        sys.exit(1)

    try:
        resp = agent.run_sync(user_prompt)
        answer = resp.output
        
        if answer.success and answer.cmd is not None:
            print(f"(AI Answer): {answer.cmd}")
            try:
                y_or_n = input("Execute? Y/N: ").strip().lower()
                if y_or_n in ["y", "yes"]:
                    exit_code = os.system(answer.cmd)
                    sys.exit(exit_code >> 8)
            except KeyboardInterrupt:
                print("\nOperation cancelled")
                sys.exit(1)
        else:
            print(f"(AI Answer): {answer.failure or 'Unknown error'}")
            sys.exit(1)
    except Exception as e:
        print(f"Error: Failed to get AI response - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
