# Demonstrates use of textbox, Banner , Live type and CoolWindow
# Basic simulation of login system, password is 1234 Enjoy

import curses
from curses import wrapper

import cursefx


def main(stdscr):
    stdscr.clear()
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_CYAN, curses.COLOR_BLACK)

    win_y, win_x = stdscr.getmaxyx()

    stdscr.attron(curses.color_pair(5))
    stdscr.border()
    stdscr.attroff(curses.color_pair(5))
    title = "HELLO CURSEFX"

    stdscr.addstr(1, 0, title, curses.color_pair(5))

    name_box = cursefx.Tbox("Username:", 20, stdscr, label_y=12, label_x=15, label_attr=curses.color_pair(2),
                            rect_attr=curses.color_pair(1)).render()
    pwd_box = cursefx.Tbox("Password:", 20, stdscr, label_y=15, label_x=15, label_attr=curses.color_pair(2),
                           rect_attr=curses.color_pair(1)).render()

    name_box.edit(lambda x: 7 if x == 10 else x)
    pwd_box.edit(lambda x: 7 if x == 10 else x)

    name = name_box.gather()
    pwd = pwd_box.gather()

    pb = cursefx.ProgressBar(18, 50, stdscr, max=20, bar_attr=curses.color_pair(1), bar_fill_attr=curses.color_pair(5))
    for x in range(1, pb.max):
        pb.set_value(x)
        curses.napms(30)

    if pwd == "1234 ":

        cursefx.Banner(stdscr, "ACCESS GRANTED", 10, 53, 20, txt_attr=curses.color_pair(2),
                       rect_attr=curses.color_pair(2))
        stdscr.getkey()
        stdscr.clear()

        stdscr.attron(curses.color_pair(5))
        stdscr.border()
        stdscr.attroff(curses.color_pair(5))

        cursefx.Banner(stdscr, "WELCOME MR/MRS." + name.split(" ")[1], 0, 40, 20, txt_attr=curses.A_BOLD,
                       rect_attr=curses.color_pair(2))
        curses.napms(2000)
        # stdscr.addstr(4,0,"What would you like me to do for you sir?\n")
        cursefx.live_type(stdscr, "\n\nWhat would you like me to do for you?\n>>", 30)


    else:
        cursefx.Banner(stdscr, "ACCESS DENIED", 10, 50, 20, txt_attr=curses.color_pair(3),
                       rect_attr=curses.color_pair(3))
        stdscr.getkey()
        stdscr.clear()
        cursefx.Banner(stdscr, "INTRUDER DETECTED!!!", 10, 50, 20, txt_attr=curses.color_pair(3),
                       rect_attr=curses.color_pair(3))
        curses.napms(1500)
        cursefx.Banner(stdscr, "ALERTING OWNER", 10, 50, 20, txt_attr=curses.A_BOLD,
                       rect_attr=curses.color_pair(2))

    stdscr.refresh()
    stdscr.getkey()


wrapper(main)
