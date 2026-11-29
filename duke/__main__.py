"""Entry point: python -m duke"""

from .agent import Duke


def main():
    Duke().repl()


if __name__ == "__main__":
    main()
