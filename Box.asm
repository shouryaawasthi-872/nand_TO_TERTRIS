// Box.asm  —  Shourya Awasthi, Roll 2501350073, K = 73
// Box starts at row 73, is 20 rows tall and 2 words (32 pixels) wide.
// Start address = SCREEN + 32*73 = 16384 + 2336 = 18720

(LOOP)
    // Check whether any key is pressed
    @KBD
    D=M
    @BLACK
    D;JNE

    // No key pressed: set color to white (0)
    @color
    M=0
    @DRAW
    0;JMP

(BLACK)
    // Key pressed: set color to black (-1)
    @color
    M=-1

(DRAW)
    // Set total number of rows to 20
    @20
    D=A
    @rows
    M=D

    // Set starting screen address to row 73  (SCREEN + 32*73 = 18720)
    @18720
    D=A
    @addr
    M=D

(ROW)
    // Each row spans 2 words (32 pixels)
    @2
    D=A
    @cols
    M=D

    // Store current row start address in p
    @addr
    D=M
    @p
    M=D

(COL)
    // Load color
    @color
    D=M

    // Write color to current pixel word
    @p
    A=M
    M=D

    // Advance to next word
    @p
    M=M+1

    // Decrement column counter; loop if cols > 0
    @cols
    MD=M-1
    @COL
    D;JGT

    // Advance addr by 32 to reach next screen row
    @32
    D=A
    @addr
    M=D+M

    // Decrement row counter; loop if rows > 0
    @rows
    MD=M-1
    @ROW
    D;JGT

    // Go back to keyboard check
    @LOOP
    0;JMP
