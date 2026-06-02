To run this project and scripts you will need to run "nix develop" first.

Try to follow the formatting and spacing conventions I force on the code.

I lump together all lines, and separate chunks. For instance:

some_action()
a = 5
x = len("something")

if a < 4:
    do_something()

b = 49
other_action()

for x in some_list:
    x += 1

    if x > 4:
        print("ok")
    else:
        print("what")

    x += 2
    print(x)

something = 45
m = "another line"
