
from agents.manager import run

print("=" * 40)
print("Welcome to Roohu AI")
print("=" * 40)

while True:
    user = input("\nYou: ")

    if user.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    reply = run(user)

    try:
        print("\nRoohu:", reply)
    except UnicodeEncodeError:
        print("\nRoohu:", reply.encode('utf-8', errors='replace').decode('utf-8'))
