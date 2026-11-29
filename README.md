# PALS ID Card Generator

A small Windows desktop app (tkinter) for designing and printing CR80
(3.375" × 2.125") membership ID cards at 300 DPI.

- **Front:** logo, member name, and "Member Since &lt;year&gt;"
- **Back:** QR code linking to `https://pals-fl.com/verify/<member id>` plus a short disclaimer

![Front preview](assets/preview_front.png)
![Back preview](assets/preview_back.png)

---
## Quick Start (for everyone)

You only need to do steps 1–3 **once**. After that, just do step 4 whenever
you want to print cards.

### 1. Install Python

This program is written in Python, so your computer needs Python installed.

1. Go to <https://www.python.org/downloads/> and click the big yellow
   **Download Python** button.
2. Open the file you just downloaded.
3. **Important:** on the first screen of the installer, tick the box at the
   bottom that says **"Add python.exe to PATH"**. If you skip this, the
   program won't start.
4. Click **Install Now** and wait for it to finish, then click **Close**.

### 2. Download this program

1. On this project's GitHub page, click the green **Code** button, then
   **Download ZIP**.
2. Find the ZIP file in your **Downloads** folder, right-click it, and choose
   **Extract All…**, then click **Extract**.
3. Move the extracted folder somewhere easy to find, such as your Desktop.

### 3. Install the program's add-ons

1. Open the folder you just extracted.
2. Double-click **`install.bat`**.
3. A black window will appear and show some text while it downloads what it
   needs. When it says **Done!**, press any key to close it.

> If Windows shows a blue **"Windows protected your PC"** box, click
> **More info**, then **Run anyway**.

### 4. Start the program

Double-click **`run.bat`**. The PALS ID Card Generator window will open.

> **Tip:** to make it easier to find, right-click `run.bat` →
> **Show more options** → **Send to** → **Desktop (create shortcut)**.

### 5. Make and print cards

1. Create your member list as a CSV file. It's a simple text file with one
   member per line, like `42,John Smith,2021`.
   **📄 See [How to Generate the Member CSV](docs/HOW-TO-GENERATE-CSV.md)**
   for step-by-step instructions. It covers finding each member's ID on the
   website and creating the file in Notepad.
2. In the program, click **Load CSV** and choose your file. Your members
   appear in the list on the left.
3. Click a name to preview that person's card. Use **◄ Front** / **Back ►**
   to see each side.
4. Pick your card printer from the **Printer** drop-down at the top.
5. Click **Print This ID** for the selected person, or **Print All IDs** to
   print everyone.

> **Changing the logo:** click **Change Logo** to use a different image for
> now. To make the change permanent, replace **`assets\logo.png`** in the
> program folder with your own image. Keep the name `logo.png`, and use a
> PNG with a transparent background. Use the **Logo size (%)** box to adjust
> its size.

### Something not working?

| Problem | Fix |
| --- | --- |
| `install.bat` says Python or pip is not recognized | Python wasn't added to PATH. Run the Python installer again, choose **Modify**/**Repair**, and make sure **"Add python.exe to PATH"** is ticked. Then restart your computer and try again. |
| `run.bat` flashes and closes, or shows an error about a missing module | Run `install.bat` again and let it finish. |
| My printer isn't in the list | Make sure the printer is turned on and installed in Windows, then click the **↻** button next to the printer list. |
| "No valid rows found in that CSV" | Make sure every row has all three columns filled in and that you saved the file as **CSV**, not as an Excel file. |

---

## For developers

- [Developer notes](docs/DEVELOPMENT.md): setup, project layout and other technical details
- [Customizing the card design](docs/CUSTOMIZING-THE-CARD.md): colors, fonts, layout, QR code and logo
