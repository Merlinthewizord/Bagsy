#!/usr/bin/env python3
"""
Terminal chat interface for Bloomed Terminal API
"""
import requests
import sys
import os

API_URL = "http://localhost:8000/v1/chat"
USER_ID = os.getenv("USER_ID", "default_user")

def chat():
    """Interactive terminal chat"""
    print("=" * 60)
    print("Divine Conversation with Lord Fishnu 🐔🚬🐟")
    print("=" * 60)
    print("Type 'exit' or 'quit' to end the conversation")
    print("Type 'clear' to start a new conversation")
    print("-" * 60)

    messages = []

    while True:
        try:
            # Get user input
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            # Handle commands
            if user_input.lower() in ['exit', 'quit']:
                print("\nGoodbye!")
                break

            if user_input.lower() == 'clear':
                messages = []
                print("\nConversation cleared!")
                continue

            # Add user message to history
            messages.append({
                "role": "user",
                "content": user_input
            })

            # Send request to API
            print("\nLord Fishnu: ", end="", flush=True)

            try:
                response = requests.post(API_URL, json={
                    "messages": messages,
                    "user_id": USER_ID,
                    "use_memory": True
                })
                response.raise_for_status()

                assistant_message = response.json()["content"]
                print(assistant_message)

                # Add assistant response to history
                messages.append({
                    "role": "assistant",
                    "content": assistant_message
                })

            except requests.exceptions.ConnectionError:
                print("\nError: Could not connect to the API server.")
                print("Make sure the server is running on http://localhost:8000")
                print("Start it with: python -m app.server")
                break
            except requests.exceptions.RequestException as e:
                print(f"\nError: {e}")
                # Remove the user message since we couldn't get a response
                messages.pop()

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except EOFError:
            print("\n\nGoodbye!")
            break

if __name__ == "__main__":
    chat()
