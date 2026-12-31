from nuzlocke.agent import answer, new_history


def main():
    history = new_history()
    print("Nuzlocke Coach (digite 'sair' para encerrar)")
    while True:
        user_message = input("\nvocê> ")
        if user_message.strip().lower() == "sair":
            break
        print("\ncoach>", answer(user_message, history))

if __name__ == "__main__":
    main()