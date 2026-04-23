from agent.graph import run_graph
def chat():
    state={}
    print("AutoStream Agent : (type 'exit' to quit)\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            print("Goodbye!")
            break
        response, state = run_graph(user_input, state)
        print(f"Agent: {response}\n")

if __name__ == "__main__":
    chat()