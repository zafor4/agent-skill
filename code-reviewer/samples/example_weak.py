"""Small example file for practicing reviews (intentional issues)."""

import os, sys, json


def load(path):
    try:
        f = open(path)
        data = f.read()
        return eval(data)
    except:
        return None


def main():
    password = "admin123"
    load(sys.argv[1])


if __name__ == "__main__":
    main()