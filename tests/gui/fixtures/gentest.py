# Fixture script: starts a generator response and never finishes it.
import time


def main(api):
    api.prompt("hello", generator=True)
    api.generator_insert("partial ")
    time.sleep(600)
