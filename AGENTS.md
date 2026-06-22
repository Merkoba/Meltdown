To run this project and scripts you will need to run "nix develop" first.

FOLLOW the formatting and spacing conventions I force on the code:

I lump together all LINES, and separate CHUNKS.
Don't "group" lines and chunks if they're supposed to be "related" like you usually do.
Instead use a strict rule, singe lines go with single lines always, and chunks are separate.

For instance:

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

---

Also Don't use _these_type_of variables. Don't prepend _ to them.

For instance don't do self._something, always do self.something.

---

scripts/* are extra python files, not part of the main program.

They can do things different and they don't need translation.