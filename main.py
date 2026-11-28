from orchestrator import Orchestrator

if __name__ == "__main__":
    app = Orchestrator()
    while True:
        app.run()
        again = input("\nRegister another patient? (y/n): ").strip().lower()
        if not again.startswith("y"):
            break
