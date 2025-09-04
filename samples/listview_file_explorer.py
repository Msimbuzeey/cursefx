import curses
from curses import wrapper
from os import scandir, system
from os.path import isdir

import cursefx


def dir_list_builder(path: str):
    # print(scandir(path))
    return (x.name for x in tuple(scandir(path)))

# Planned to migrate to this
def dir_list_builder2(path: str):
    lst = []
    with scandir(path) as entries:
        for file_entry in entries:
            lst.append([file_entry.name, file_entry.stat().st_size, file_entry.stat()])


def main(stdscr):
    path = "C:/"

    def file_down(f):
        nonlocal path
        print(f">>{path} down")

        if isdir(path + f[1] + "/"):
            stdscr.clear()

            path = path + f[1] + "/"
            stdscr.addstr(0, 0, ">> " + path)

            file_list = dir_list_builder(path)
            lv = cursefx.ListView(file_list, stdscr, 2, 4, file_down, curses.color_pair(1), curses.color_pair(2),
                                  0, key_callbacks=(
                    (("e",), file_up),
                ))
            lv.render()
        else:
            print(f"{path + f[1]}")
            # Open the file, try using the
            system(fr'"{path + f[1]}"')

    def file_up():
        nonlocal path

        print(f">>{path} up")

        path = path[:path.rfind("/")]

        stdscr.clear()

        if isdir(path):
            print("screen cleared")
            stdscr.addstr(0, 0, ">> " + path)

            file_list = dir_list_builder(path)
            lv = cursefx.ListView(file_list, stdscr, 2, 4, file_down, curses.color_pair(1), curses.color_pair(2),
                                  0, key_callbacks=(
                    (("e",), file_up),
                )).render()

    stdscr.clear()

    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_GREEN)
    dir_list = (x.name for x in tuple(scandir(path)))

    lv = cursefx.ListView(dir_list, stdscr, 1, 1, file_down, curses.color_pair(1), curses.color_pair(2), 0,
                          key_callbacks=(
                              (("e",), file_up),
                          )
                          ).render()


wrapper(main)
