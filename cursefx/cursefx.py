import curses
from curses.textpad import Textbox, rectangle

DEFAULT_BAR_FILL = '█'

TITLE_OFFSET_LEFT = 1
TITLE_OFFSET_CENTER = 2

ITEM_OFFSET_CENTER = 0
ITEM_OFFSET_LEFT = 1
ITEM_OFFSET_RIGHT = 2

AXIS_VERTICAL = 1
AXIS_HORIZONTAL = 2

# TODO: Implement these
LIST_ITEM_HIGHLIGHT_WRAP_CONTENT = 1
LIST_ITEM_HIGHLIGHT_FILL_MAX_WIDTH = 2


class Tbox:
    """
    Creates an Outlined Textbox textfield in terminal

    Parameters:
        win(curses.window): The curses window in which to place the textbox
        label(str): The text to be displayed in the textbox as a label(displayed to left of box)
        max_len: the maximum length/char_count of the textbox
        label_attr: Curses style attribute to apply to the label
        rect_attr: Curses style attribute to apply to the rectangle outline
    """

    def __init__(self, label: str, max_len: int, win: curses.window, label_y: int, label_x: int,
                 label_attr=curses.A_NORMAL,
                 rect_attr=curses.A_NORMAL) -> None:
        self.edit_win = None
        self.label = label
        self.maxLen = max_len
        self.win = win
        self.labelY = label_y
        self.labelX = label_x
        self.labelAttr = label_attr
        self.rectAttr = rect_attr

    def render(self):
        self.win.addstr(self.labelY, self.labelX, self.label, self.labelAttr)

        self.edit_win = curses.newwin(1, self.maxLen, self.labelY, self.labelX + len(self.label) + 1)

        self.win.attron(self.rectAttr)
        rectangle(self.win, self.labelY - 1, self.labelX + len(self.label), self.labelY + 1,
                  self.labelX + len(self.label) + 1 + self.maxLen)
        self.win.attroff(self.rectAttr)

        self.win.refresh()
        self.box = Textbox(self.edit_win)
        return self.box


class Banner:
    """
    Renders a Rectangle Banner around a text
    Parameters:
        win(curses.window): The curses window in which to place the textbox
        txt: The text to be wrapped in a banner
        max_len: the maximum length/char_count of the textbox
        txt_attr: Curses style attribute to apply to the text
        rect_attr: Curses style attribute to apply to the rectangle outline
    """

    def __init__(self, win: curses.window, txt: str, ry: int, rx: int, max_len: int, txt_attr=curses.A_NORMAL,
                 rect_attr=curses.A_NORMAL) -> None:
        self.txt = txt
        self.rx = ry
        self.rx = rx

        if max_len == 0:
            self.maxLen = len(self.txt) + 1
        elif max_len < len(self.txt):
            self.maxLen = len(self.txt) + 1
        else:
            self.maxLen = len(self.txt) + 1

        win.attron(rect_attr)
        rectangle(win, ry, rx, ry + 2, self.maxLen + rx)
        win.attroff(rect_attr)

        win.addstr(ry + 1, rx + 1, self.txt, txt_attr)
        win.refresh()


class ProgressBar:
    """
    Progress Bar:

    Parameters:
        win(curses.window): The curses window in which to place the progress bar
        bar_attr: curses style attribute to apply to bar fill character as in the styling on the inner
                progress bar itself
        max: the max value for the progress bar, reminder this controls character count of the bar fill
        bar_fill:
        axis: The axis of the Progress Bar, either AXIS_VERTICAL or AXIS_HORIZONTAL for horizontal vs vertical progress bars
    """

    def __init__(self, ry: int, rx: int, win: curses.window, bar_attr=curses.A_NORMAL, bar_fill_attr=curses.A_NORMAL,
                 max: int = 30, value: int = 1, bar_fill: str = DEFAULT_BAR_FILL, axis: int = AXIS_HORIZONTAL) -> None:
        self.value = value
        self.barFill = bar_fill
        self.win = win
        self.ry = ry
        self.rx = rx
        self.max = max
        self.barAttr = bar_attr
        self.barFillAttr = bar_fill_attr
        self.axis = axis

        if self.axis == AXIS_HORIZONTAL:
            self.win.attron(bar_attr)
            rectangle(self.win, self.ry, self.rx, self.ry + 2, self.rx + self.max * len(self.barFill) + 1)
            self.win.attroff(bar_attr)

        elif self.axis == AXIS_VERTICAL:
            self.win.attron(bar_attr)
            rectangle(self.win, self.ry, self.rx, self.ry + self.max + 1, self.rx + len(self.barFill) + 1)
            self.win.attroff(bar_attr)

    def set_value(self, value):
        self.value = value
        if self.axis == AXIS_HORIZONTAL:
            self.win.addstr(self.ry + 1, self.rx + 1, self.barFill * self.value, self.barFillAttr)
            self.win.refresh()

        elif self.axis == AXIS_VERTICAL:
            for x in range(self.ry + self.max, self.ry + self.max - self.value, -1):
                self.win.addstr(x, self.rx + 1, self.barFill, self.barFillAttr)
                self.win.refresh()


# TODO: Patch experimental fix to enable content scroll upon reaching bounds
class ListView:
    """
    Creates a ListView in terminal. Pass data in through the lst parameter. Provides basic list navigation cathing
    the up and down keys, and exposes key_callbacks for custom actions

    Parameters:
        on_select: Callback to do upon Enter key pressed on an item
        re_scroll: Enables or disables the re-scrolling of the list when bounds are reached
        axis: The axis of the ListView, either AXIS_VERTICAL or AXIS_HORIZONTAL for vertical or horizontal lists
        key_callbacks: takes a tuple of the form tuple(tuple_of_chars, function) for each key and callback you wish. eg (
                    (("e", "E",), print). This detects the key/keys in the tuple of chars and if they are pressed, runs the function.
                    NOTE: Each entry exposes a tuple of chars not a single, to allow defining lower and upper case keys for example for a single callback
    """

    def __init__(self, lst, win, ry: int, rx: int, on_select, item_attr=curses.A_NORMAL,
                 cur_select_attr=curses.A_REVERSE,
                 cur_index: int = 0, re_scroll: bool = True, axis: int = AXIS_VERTICAL,
                 key_callbacks: tuple = None) -> None:

        self.lst = tuple(enumerate(lst))
        self.win = win
        self.ry = ry
        self.rx = rx
        self.itemAttr = item_attr
        self.curSelectAttr = cur_select_attr
        self.curIndex = cur_index
        self.re_scroll = re_scroll
        self.onSelect = on_select
        self.axis = axis
        self.key_callbacks = key_callbacks

        self.win_size = self.win.getmaxyx()
        self.win_max_rows = self.win_size[0] - 1

    def set_lst(self, lst):
        self.lst = tuple(enumerate(lst))
        self.curIndex = 0

    def render(self):
        k = 0  # To be used throughout the listview loop for key input

        # curses.curs_set(0)
        if self.axis == AXIS_VERTICAL:
            current_start_slice = 0
            current_end_slice = self.win_max_rows - 1
            while k != ord("q"):
                if len(self.lst) > self.win_max_rows:
                    self._visible_list_lines = self.lst[current_start_slice:current_end_slice]
                else:
                    self._visible_list_lines = self.lst

                if k == curses.KEY_DOWN:
                    if self.curIndex == len(self._visible_list_lines):
                        current_end_slice += 1
                        current_start_slice += 1
                    # if at the last item in the list
                    if self.curIndex == len(self.lst) - 1:
                        self.curIndex = 0
                    else:
                        self.curIndex += 1

                if k == curses.KEY_UP:
                    # if at the first item in the list
                    if self.curIndex == 0:
                        self.curIndex = len(self.lst) - 1
                    else:
                        self.curIndex -= 1

                # char ENTER(newline) used for selecting an item which runs the custom on_select
                # function provided and also ends the loop
                if k == ord("\n"):
                    if self.onSelect is None:
                        return self.lst[self.curIndex]
                    self.onSelect(self.lst[self.curIndex])
                    break

                if self.key_callbacks:
                    _detected = False
                    for key_callback in self.key_callbacks:
                        if chr(k) in key_callback[0]:
                            key_callback[1]()
                            _detected = True
                    if _detected:
                        break

                # if self.curIndex > self.win_max_rows:
                #     self._visible_list_lines = self.lst[1:self.win_max_rows + 1]

                # loop that adds the list items
                # redrawn on each key up or down movement so that the item with cur_index is
                # drawn with the selection attributes
                for i, _list_item in self._visible_list_lines:
                    if i == self.curIndex:
                        self.win.addstr(self.ry + i, self.rx, _list_item,
                                        self.curSelectAttr)
                    else:
                        self.win.addstr(self.ry + i, self.rx, _list_item, self.itemAttr)
                    self.win.refresh()

                k = self.win.getch()

        elif self.axis == AXIS_HORIZONTAL:
            while k != ord("q"):
                old = " "

                if k == curses.KEY_RIGHT:
                    if self.curIndex == len(self.lst) - 1:
                        self.curIndex = 0
                    else:
                        self.curIndex += 1

                if k == curses.KEY_LEFT:
                    if self.curIndex == 0:
                        self.curIndex = len(self.lst) - 1
                    else:
                        self.curIndex -= 1

                if k == ord("\n"):
                    return self.onSelect(self.lst[self.curIndex])

                if self.key_callbacks:
                    for key_callback in self.key_callbacks:
                        if chr(k) in key_callback[0]:
                            key_callback[1]()

                for i, _list_item in self.lst:
                    if i == self.curIndex:
                        self.win.addstr(self.ry, self.rx + len(old), _list_item, self.curSelectAttr)
                    else:
                        self.win.addstr(self.ry, self.rx + len(old), _list_item, self.itemAttr)
                    self.win.refresh()
                    old = old + " " + _list_item

                k = self.win.getch()
        return None

        # curses.curs_set(1)


def entry_builder(txt: str, max_len: int, shorten_char: str = "..", cell_bound_char: str = "|",
                  alignment: int = ITEM_OFFSET_LEFT) -> str:
    """
    Use this optionally to build items to be placed in the tabular view
    Provides text overflow characters, alignment options, cell boundary characters

    """
    txt = str(txt)
    if len(txt) > max_len:
        shortened = cell_bound_char + txt[:max_len - len(shorten_char) - 1] + shorten_char  # + cell_bound_char
        return shortened
    elif len(txt) < max_len:
        if alignment == ITEM_OFFSET_CENTER:
            lengthened = txt.center(max_len)
            # offset = max_len - len(txt) // 2ed
            # lengthened = " " * offset + txt +
        else:
            offset = max_len - len(txt) - 1
            lengthened = cell_bound_char + txt + " " * offset  # + cell_bound_char
        return lengthened
    else:
        return txt


class TabularView:
    """
    Renders data in a tabular form
    Uses entry_builder function internally(to be migrated) to create elements to be rendered in tabular form

    Parameters:
        data_table: Takes a list of data which represents the entire table. Format is a list of a collection of strings.
                For example a list of a list of strings. Usually the first item is the heading, if so customize the title row with the title_row_attr
        parent_win: The curses window to place the table
        ry: The top left corner y coordinate of the table in the parent window
        rx: The top left corner x coordinate of the table in the parent window
        entry_weights: Takes a tuple of weights for the different columns in the table which controls column sizing,
            if Nothing is passed, defaults to a uniform weight(same size columns) of the columns
    """

    def __init__(self,
                 data_table: list,
                 parent_win,
                 ry: int,
                 rx: int,
                 title_row_attr=curses.A_REVERSE,
                 entry_weights: tuple = None, ) -> None:

        if entry_weights is None:
            self.entry_weights = tuple(1 for _ in range(len(data_table[0])))
        else:
            self.entry_weights = tuple(abs(x) for x in entry_weights)

        self.data_table = tuple(enumerate(data_table))
        self.parent_win = parent_win
        self.ry = ry
        self.rx = rx
        self.titleRowAttr = title_row_attr

        assert len(self.entry_weights) == len(data_table[0])

        self.win_size = self.parent_win.getmaxyx()
        self.max_cols = self.win_size[1] - rx

    def render(self):
        for enumerated_tuple_items in self.data_table:
            row_enum_index = enumerated_tuple_items[0]
            row = enumerated_tuple_items[1]

            # Title Row with differing color
            if row_enum_index == 0:
                self.parent_win.attron(self.titleRowAttr)
            else:
                self.parent_win.attroff(self.titleRowAttr)

                # row_index = shorten(str(row_enum_index),1)
            self.parent_win.addstr(row_enum_index + self.ry, self.rx, "")

            curses.napms(1)
            self.parent_win.refresh()

            for entry in row:
                entry_len = int((self.entry_weights[row.index(entry)] / sum(self.entry_weights)) * self.max_cols)
                entry_modified = entry_builder(entry, entry_len)
                # if entry == "Female":
                #     self.parent_win.attron(curses.color_pair(3))
                # else:
                #     self.parent_win.attroff(curses.color_pair(3))
                self.parent_win.addstr(entry_modified)
                # if row.index(entry) == 0:
                #     self.parent_win.addstr(row_enum_index,0,entry)
                #     # self.parent_win.attron(self.title_row_attr)
                #     entry = shorten(entry, 12) + "   "
                #     self.parent_win.addstr(row_enum_index,0,entry)
                #     # self.parent_win.attroff(self.title_row_attr)
                # else:
                #     entry = shorten(entry, 12) + "   "
                #     self.parent_win.addstr(entry)
                self.parent_win.refresh()

        self.parent_win.refresh()

    def select_row(self, row_index: int):
        pass

    def select_column(self, column_index: int):
        pass

    def select_entry(self, row_index: int, column_index: int):
        pass


class CoolWindow:
    """
    Renders a cool window with an outline border by default, offers extra customization like window title and relevant placement
    """

    def __init__(self,
                 win: curses.window,
                 ul_y: int,
                 ul_x: int,
                 lry: int,
                 lrx: int,
                 title: str = None,
                 win_attr=curses.A_NORMAL,
                 title_offset=TITLE_OFFSET_CENTER) -> None:
        self.win = win
        self.ul_y = ul_y
        self.ul_x = ul_x
        self.lry = lry
        self.lrx = lrx
        self.winAttr = win_attr
        self.title = title
        self.titleOffset = title_offset

        self.render()

    def render(self):
        self.win.attron(self.winAttr)
        rectangle(self.win, self.ul_y, self.ul_x, self.lry, self.lrx)

        if self.title:
            if self.titleOffset == TITLE_OFFSET_CENTER:
                self.xOffset = self.ul_x + ((self.lrx - self.ul_x) - len(self.title)) // 2
            self.win.addstr(self.ul_y, self.xOffset, self.title)  # entry_builder(self.title, self.lrx - self.ul_x - 1))

        self.win.attron(self.winAttr)

        self.cool_win = curses.newwin(self.lry - self.ul_y - 1,
                                      self.lrx - self.ul_x - 1,
                                      self.ul_y + 1,
                                      self.ul_x + 1)
        self.cool_win.clear()
        self.win.refresh()
        return self.cool_win


# class Pbar:
#     def __init__(self, ry: int, rx: int, value: int, max: int, bar: str = DEFAULT_BAR_FILL) -> None:
#         self.value = value
#         self.bar = bar
#
#         self.win = curses.newwin(3, 32, 3, 15)
#         self.win.border(0)
#
#     def set_value(self, value):
#         self.win.curIndex()
#         self.win.border(0)
#
#         self.win.addstr(1, 1, self.bar * value, curses.color_pair(3))
#         self.win.refresh()
#

def live_type(win, txt: str, delay: int = 50, on_each_char=None):
    """Performs a live typing of passed `txt` with speed or delay of `delay` for each character.
    on_each_char argument pass in custom callback that gets called whenever a character is livetyped"""
    for c in txt:
        if on_each_char:
            on_each_char(c)
        win.addch(c)
        win.refresh()
        curses.napms(delay)


# def live_type(win, txt: str, speed_level: str, on_each_char: None = None):
#     """Performs a live typing of passed `txt` with a speed or delay of `delay` for each character.
#     on_each_char argument pass in custom callback that gets called whenever a character is livetyped"""
#     for c in txt:
#         if on_each_char is not None:
#             on_each_char(c)
#         win.addch(c)
#         win.refresh()
#         curses.napms(delay)

# TODO: Animations API, WinBlink
# TODO: Progress Bar n Wx, Button, Cursor ctrl, ScanUI, Animations, input_counter,

# TODO: Cool Window, HorizontalList, CodeView,Scrollable,Vert ProgressBar,Livetype


if __name__ == '__main__':
    print(entry_builder("eddie", 7, alignment=ITEM_OFFSET_CENTER))
