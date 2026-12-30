# REPORT memfiles: Memory is a file explorer with a text editor

With the + on, Memory opens on Storage Memory, which is now CG100+'s own (`explorer.c`, `textedit.c`). With the + off it
is Casio's as before (`memory.c`; v1apps2test compares it with the real OS's frames). Main Memory is the other tab.

- OK opens: folders; texts and .py files in the editor; .md, .csv and pictures in My Files' own viewers (`cudb_open_path`);
  a Geometry .g4m is loaded; any other file is shown as its bytes, read only.
- TOOLS: Open, Edit, New File, New Folder, Copy, Move (then Paste Here), Rename, Delete, Detail, Sort. DEL deletes. A letter
  key goes to the next name that starts with it.
- The editor: up to 64 KB, wrapped; ALPHA, VARIABLE, CATALOG as in eActivity; SHIFT 0 marks, SHIFT . pastes, SHIFT BACK /
  SHIFT OK undo and redo; Find. A PC's line ends, and letters the calculator cannot show, stay in the file.

Care with files:
- Never changed from here: `CG100P.*`, `CUSTART.BIN`, `CUHOOKS.BIN` (the password's and what starts CG100+), `CGOS.g3a`, `EACT.g3a`.
- A file is replaced only after the new one (`NAME.cgt`) is written and read back; after a power cut between the two steps
  the folder puts it right when it is listed. A move deletes the original only after the copy is read back.
- A folder with anything in it that cannot be reached (hidden, name or path too long, over 400 entries) is not copied,
  moved, renamed or deleted at all.
- Text not saved goes to `CG100P.DFT` on a pause and at power-off; Memory asks about it the next time.

Limits: folders three deep, paths of 92 characters, 400 names a folder, names typed up to 20 letters and digits.

## Checked, in the simulator only

`tests/memfilestest.py`, also with the new files built with ASan. **Nothing here has run on a real calculator**: there, look
first at a rename of a file with a long name, a new empty file, and the time a folder's list takes.
