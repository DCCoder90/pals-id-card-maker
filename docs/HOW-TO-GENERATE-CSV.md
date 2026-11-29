# How to Generate the Member CSV

The ID Card Generator reads your members from a **CSV file**. CSV
means "comma-separated values". It is a plain text file where each line is one
member and commas separate the pieces of information.

This guide shows you how to:

1. [Understand the file's layout](#1-the-file-layout)
2. [Find each member's ID on the WordPress website](#2-find-a-members-id-on-the-wordpress-website)
3. [Create the CSV file in Notepad](#3-create-the-csv-file-in-notepad)
4. [Load it into the program](#4-load-the-csv-into-the-program)

---

## 1. The file layout

Each line holds **three things**, in this order, separated by commas:

```
ID,Full Name,Year
```

| Position | What it is | Example | Where it shows up |
| --- | --- | --- | --- |
| 1st | Member's ID from the website | `42` | Inside the QR code on the back of the card |
| 2nd | Member's name as it should print | `John Smith` | Large text on the front |
| 3rd | Year they became a member | `2021` | "Member Since 2021" on the front |

A complete file with three members looks like this:

```
42,John Smith,2021
57,Jane Doe,2019
103,Alex Example,2024
```

### Rules

- **One member per line.**
- **No header line.** Don't put `ID,Name,Year` at the top, because the
  program would print a card for a member called "Name".
- **No extra spaces needed.** Spaces around the commas are ignored.
- **Every line needs all three parts.** Lines with a missing part are
  skipped.
- **Names that contain a comma** must go inside double quotes:
  `88,"Smith, Jr., Robert",2020`
- **The ID must be exactly right.** The QR code on the back of the card links
  to `https://pals-fl.com/verify/<ID>`. A wrong ID makes the card scan as the
  wrong person, or as nobody.

There's a ready-made example in
[`examples/members.sample.csv`](../examples/members.sample.csv).

---

## 2. Find a member's ID on the WordPress website

Each member's ID is their **WordPress user ID**, a number the website
assigns to every account.

1. Log in to the website's admin area (usually `https://pals-fl.com/wp-admin`).
2. In the left-hand menu, click **Users → All Users**.
3. Find the member. You can type their name or email into the
   **Search Users** box at the top right.
4. Click the member's **username** to open their profile.
5. Look at the web address in your browser's address bar. It will end with
   something like:

   ```
   user-edit.php?user_id=42
   ```

   The number after `user_id=` is the member's ID. In this example it's
   **42**.

> **Shortcut:** on the **All Users** list you can also hover your mouse over
> a member's name. The same link, including `user_id=42`, appears at the
> bottom-left corner of your browser window. You don't have to open each
> profile.

Write down each member's **ID** and **name**. You'll also need the **year
they joined**. Get that from your membership records.

---

## 3. Create the CSV file in Notepad

You don't need Excel. Notepad, which comes with Windows, works fine.

1. Click the **Start** button, type **Notepad**, and open it.
2. Type one line per member, using the layout from
   [step 1](#1-the-file-layout):

   ```
   42,John Smith,2021
   57,Jane Doe,2019
   ```

3. Click **File → Save As**.
4. In the Save window:
   - Choose where to save it, for example **Documents**.
   - Set **Save as type** to **All files (\*.\*)**. *This step is
     important.* Without it, Notepad adds `.txt` to the end and the file
     won't show up in the program.
   - For **File name**, type a name ending in `.csv`, for example
     `members.csv`.
   - Set **Encoding** to **UTF-8**. This is usually already selected, and it
     keeps accented letters like é or ñ printing correctly.
5. Click **Save**.

**Check your work:** the file's icon should no longer look like a Notepad
document. In File Explorer it may show an Excel icon, or "CSV file" in the
**Type** column.

### Already saved it as a `.txt` file?

You can rename it instead of starting over:

1. Open File Explorer and go to the folder with the file.
2. Click **View** at the top. Then click **Show → File name extensions** on
   Windows 11, or tick **File name extensions** on Windows 10.
3. Right-click the file, choose **Rename**, and change `members.txt` to
   `members.csv`.
4. Click **Yes** when Windows asks if you're sure.

### Editing it later

To add or change members, right-click the CSV file and choose
**Open with → Notepad**. Make your changes, then press **Ctrl + S** to save.
Double-clicking the file may open it in Excel instead, which can change the
formatting. Notepad is the safer choice.

---

## 4. Load the CSV into the program

1. Start the program by double-clicking **`run.bat`**.
2. Click **Load CSV** at the top left.
3. Find your `members.csv` file, select it, and click **Open**.
4. Your members appear in the **Members** list on the left. The top-right
   corner shows how many were loaded, for example "3 member(s) loaded."
5. Click any name to preview their card.

### If something goes wrong

| What you see | What to do |
| --- | --- |
| Your file doesn't appear in the Open window | It was probably saved as `.txt`. See [Already saved it as a `.txt` file?](#already-saved-it-as-a-txt-file) |
| "No valid rows found in that CSV" | Check that every line has an ID, a name **and** a year, separated by commas. |
| Fewer members than expected | One or more lines is missing a part, or has an extra blank comma. Open the file in Notepad and check each line. |
| A card shows a name split oddly, or the year is wrong | The name probably contains a comma. Put the name in double quotes, e.g. `"Smith, Jr."` |
| Accented letters look wrong (e.g. `Ã©` instead of `é`) | Save the file again in Notepad with **Encoding: UTF-8**. |

---

> **Keep member files private.** Your CSV files contain members' personal
> information. Don't email them around unnecessarily, and don't upload them
> to GitHub. The project automatically ignores `.csv` files to help prevent
> that.
