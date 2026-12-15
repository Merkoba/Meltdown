# Fixture script: asks for input, then reports what it got.


def main(api):
    answer = api.get_input("x")
    api.print("got:" + repr(answer))
    api.print("raw:" + repr(api.get_raw()[:8]))
