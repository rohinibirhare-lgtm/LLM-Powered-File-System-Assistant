from llm_file_assistant import ask_assistant

def main():

    print("===================================")
    print("      LLM File Assistant")
    print("===================================")
    print("Type 'exit' to quit.\n")

    while True:

        user_query = input("You: ")

        if user_query.lower() in {
            "exit",
            "quit"
        }:
            break

        try:

            answer = ask_assistant(user_query)

            print("\nAssistant:")
            print(answer)
            print()

        except Exception as e:

            print(
                f"\nError: {e}\n"
            )

if __name__=="__main__":
    main()