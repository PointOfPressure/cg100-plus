"""Where the search's list is on the screen (V210BIGSEARCH: src/popup_panel.h pop_large, popup coordinates as SIM_TEXTLOG prints them).
The one place the suites have it from: a panel of another size is another line here."""
X = 22                          # a found row's words
PIC_X = 51                      # ... beside its picture (a type of Solve a Question)
END = 365                       # where a row's words end
NONE_X = 45                     # "No Match"
TITLE_Y, Y0, PITCH, ROWS = 33, 57, 25, 6
YS = tuple(Y0 + PITCH * k for k in range(ROWS))
def same(a, b):
    """the same row: its command in front or its place behind is left out where it doesn't fit (GitHub's stand-in font is narrower)"""
    return a == b or any(p.startswith(q + '  ') or p.endswith('  ' + q) for p, q in ((a, b), (b, a)))
XS = (X, PIC_X, NONE_X, 67)     # any of them, and the words of a list in Casio's panel
SMALL_YS = (72, 97, 122, 147, 172)      # the rows of Casio's panel
