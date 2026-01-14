import tkinter as tk
from datetime import datetime
import os
import pyautogui
import time
import threading
import webbrowser
from tkinter import messagebox




#Data about the Participants: Username, Completion or faliure and if the use their Phone to do Duolingo
students = {
    "Kid01     ": {"uname" :"01", "complete": 0, "failed" : False , "phone": True},
    "Kid02     ": {"uname" :"02", "complete": 0, "failed" : False , "phone": True},
    "Kid03     ": {"uname" :"03", "complete": 0, "failed" : False , "phone": True},
    "Kid04     ": {"uname" :"04", "complete": 0, "failed" : False , "phone": False},
    "Kid05     ": {"uname" :"05", "complete": 0, "failed" : False , "phone": False},
    "Kid06     ": {"uname" :"06", "complete": 0, "failed" : False , "phone": False},
    "Kid07     ": {"uname" :"07", "complete": 0, "failed" : False , "phone": False},
    "Kid08     ": {"uname" :"08", "complete": 0, "failed" : False , "phone": True},
    "Kid09     ": {"uname" :"09", "complete": 0, "failed" : False , "phone": False},
    "Kid10     ": {"uname" :"10", "complete": 0, "failed" : False , "phone": False},
    "Kid11     ": {"uname" :"11", "complete": 0, "failed" : False , "phone": True},

}

ADMIN_PASSWORD = "admin"  # to acsess the hidden panel
WIN_IMAGE = 'winsymbol.png' 
CONFIDENCE_LEVEL = 0.9
FILE_PATH = "duolingo_log.html"  
waiting_for_result = False
adminpannelon= False
current_student = None  



def submit_student():
    global waiting_for_result, current_student

    # marks current kid as failed if a new one begins his lesson and currents hasnt finished
    if waiting_for_result and current_student:
        students[current_student]["failed"] = True

    #get selected name and warning if no selection
    selected_index = student_listbox.curselection()
    if not selected_index:
        messagebox.showwarning("No Selección", "¡Por favor elige un nombre!")
        return

    # changes the displayed information
    selected_name = student_listbox.get(selected_index)
    username = students[selected_name]["uname"]
    username_var.set(username)

    current_student = selected_name
    #set the waitingflag
    waiting_for_result = True

    # Start looking for a win
    threading.Thread(target=waitandlisten, args=(selected_name,), daemon=True).start()

    refresh_all_listboxes()

# waiting and search screen for the winning image(flamesymbol)
def waitandlisten(name):
    global waiting_for_result

    try:
        while True:
            try:
                location = pyautogui.locateOnScreen(WIN_IMAGE, confidence=CONFIDENCE_LEVEL)
                if location: 
                    students[name]["complete"] = 1
                    break
            except pyautogui.ImageNotFoundException:
                time.sleep(0.5)
    finally:
        waiting_for_result = False  # Reset flag when done

#opens the html table of past sessions
def open_html():
    if os.path.exists(FILE_PATH):
        webbrowser.open_new_tab(os.path.abspath(FILE_PATH))
    else:
        messagebox.showerror("File Not Found", f"{FILE_PATH} does not exist.")

#click unlock admin again to close the pannel
def try_unlock_admin():
    global adminpannelon  
    entered_password = password_entry.get()
    #toggles adminpannel 
    if entered_password == ADMIN_PASSWORD:
        if not adminpannelon:
            admin_frame.grid(row=4, column=0, padx=10, pady=10)  
            adminpannelon = True
            password_entry.delete(0, tk.END)
    elif adminpannelon:
        admin_frame.grid_forget() 
        adminpannelon = False
    else:
        messagebox.showerror("Access Denied", "Incorrect password.")

# way to manualy mark students as completed who use a phone
def markstudent(mark):
    selected_index = phone_listbox.curselection()
    if not selected_index:
        messagebox.showwarning("No selection", "please select a student")
        return
    selected_name = phone_listbox.get(selected_index)
    if(mark == "#"):
        students[selected_name]["complete"] = 1
        
    elif(mark == "-"):
        students[selected_name]["failed"] = True
    students[selected_name]["phone"] = False
    refresh_all_listboxes()
    
def refresh_all_listboxes():
    # students
    student_listbox.delete(0, tk.END)
    for name in students:
        s = students[name]
        if s["complete"] == 0 and not s["failed"] and not s["phone"] and name != current_student:
            student_listbox.insert(tk.END, name)

    # completed
    admin_listbox.delete(0, tk.END)
    for name in students:
        s = students[name]
        if s["complete"] > 0:
            admin_listbox.insert(tk.END, name + "   " +str(s["complete"]) +"#")
        elif s["failed"]:
            admin_listbox.insert(tk.END, name +"    "+"-")

    # phone
    phone_listbox.delete(0, tk.END)
    for name, s in students.items():
        if s["phone"]:
            phone_listbox.insert(tk.END, name)

# ads a new entry to the html table
def pushHtml(students, file_path="duolingo_log.html"):
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    sorted_names = sorted(students.keys(), key=lambda x: x.strip().lower())
    
    # header if necesarry
    header_row = "<tr><th>Date</th>" + "".join(f"<th>{name.strip()}</th>" for name in sorted_names) + "</tr>"
    
    # todays row
    week_number = datetime.now().isocalendar().week

    #only for readability
    if week_number % 2 == 0:
       weekclass = "week-0"
    else:
        weekclass = "week-1"
    row_cells = [f'<td class="{weekclass}">{date_str}</td>']
    id=""
    for name in sorted_names:
        s = students[name]
        if s["complete"] >= 1:
            symbol = "#"
            id = "won"
        elif s["failed"]:
            symbol = "-"
            id ="lost"
        elif s["phone"]:
            symbol = "?"
            id ="qm"
        else:
            symbol = ""
            id = ""
        row_cells.append(f'<td class="{id}">{symbol}</td>')
    data_row = "<tr>" + "".join(row_cells) + "</tr>"

    #check for file and table
    if not os.path.exists(file_path) or "<table" not in open(file_path, encoding="utf-8").read():
        full_html = f"<html><body><table border='1'>\n{header_row}\n{data_row}\n</table></body></html>"
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()
        full_html = html.replace("</table>", data_row + "\n</table>")

    #write to file
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(full_html)


#check for admin password before closing
def ask_password():
    #checks admipassword and pushes to html before closing
    def check_password():
            entered = entry.get()
            if entered == ADMIN_PASSWORD:
                popup.destroy()  
                pushHtml(students) 
                root.destroy()             
            else:
                messagebox.showerror("Error", "Wrong password")
                popup.destroy() 

    popup = tk.Toplevel(root)  
    popup.title("Enter Password")
    popup.geometry("300x120")
    popup.transient(root)      
    popup.grab_set()           # grab focus and disable main window
    popup.lift()               # put popup ontop
    popup.attributes('-topmost', True)  

    label = tk.Label(popup, text="Enter admin password:")
    label.pack(pady=5)

    entry = tk.Entry(popup, show="*")
    entry.pack(pady=5)
    entry.focus()
    entry.bind("<Return>", lambda event: check_password())
    btn = tk.Button(popup, text="Submit", command=check_password)
    btn.pack(pady=5)
    
    popup.wait_window()        






# so the kids cant acidently close it
def on_app_close():
    ask_password()
    
    

# --- UI Setup ---
root = tk.Tk()
root.title("Programm Duolingo")
root.attributes("-topmost", True)
#student listbox
student_listbox = tk.Listbox(root, width=30, height=15)
student_listbox.grid(row=0, column=0, padx=10, pady=10)

# Username Dispplay
username_var = tk.StringVar()
username_entry = tk.Entry(root, textvariable=username_var, state="readonly", width=30)
username_entry.grid(row=1, column=0, padx=10, pady=(0, 10))

# Submit Button
submit_button = tk.Button(root, text="entregar", command=submit_student)
submit_button.grid(row=2, column=0, padx=10, pady=(0, 10))

# Admin Unlock Section
password_entry = tk.Entry(root, show="*", width=20)
password_entry.grid(row=3, column=0, padx=10, sticky="w")
password_entry.bind("<Return>", lambda event: try_unlock_admin())
unlock_button = tk.Button(root, text="Toggle Admin", command=try_unlock_admin)
unlock_button.grid(row=3, column=0, padx=10, sticky="e")

# --- Hidden Admin Panel ---
admin_frame = tk.Frame(root)

tk.Label(admin_frame, text="✅ Completed / Failed:").pack(anchor="w")
admin_listbox = tk.Listbox(admin_frame, width=30, height=10)
admin_listbox.pack(pady=5)

tk.Label(admin_frame, text="Duolingo on Phone:").pack(anchor="w")
phone_listbox = tk.Listbox(admin_frame, width=30, height=10 )
phone_listbox.pack(pady=5)

    

mark_studentcompletebtn = tk.Button(admin_frame, text="---", command=lambda: markstudent("-"))
mark_studentcompletebtn.pack(pady=5)

mark_studentfailbtn = tk.Button(admin_frame, text="###", command=lambda: markstudent("#"))
mark_studentfailbtn.pack(pady=5)


openhtmlbtn = tk.Button(admin_frame, text="Open HTML", command=open_html)
openhtmlbtn.pack(pady=5)


root.protocol("WM_DELETE_WINDOW", on_app_close)


# Start the app
refresh_all_listboxes()
root.mainloop()
