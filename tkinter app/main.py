import ctypes,os
from tkinter import *
import tkinter.messagebox as tkMessageBox
import tkinter.filedialog as filedialog
from time import sleep
import cv2
import sqlite3
from PIL import ImageTk, Image
from SudokuMain.sudukoMain import *
from datetime import datetime

conn = sqlite3.connect('resources/AutoSudokuApp.db')

cursor = conn.cursor()

cursor.execute(''' CREATE TABLE IF NOT EXISTS user (
	username varchar(350),
	email varchar(350),
	password varchar(350)
)
''')
conn.commit()

window = Tk()
window.title("AutoSudoku App")

user32 = ctypes.windll.user32
user32.SetProcessDPIAware()
[w, h] = [user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)]
w = w-100
h = h-150
window.geometry(f"{w}x{h}+{25}+{25}")
window.resizable(0,0)

LOGEDIN = False

loading_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
authentication_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
register_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
login_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
select_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
camera_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
image_frame = Frame(window, bg="#FFFFFF", width=w, height=h)
show_result_frame = Frame(window, bg="#FFFFFF", width=w, height=h)

def clear_all_grids():
    try:
        loading_frame.place_forget()
    except Exception:
        pass

def ShowResultFrame(file_path):
	show_result_frame.place(x=0, y=0)

	ALL_FILES = [os.path.join(file_path, 'solved_plotted.jpg'), os.path.join(file_path, 'row_solved.jpg'), os.path.join(file_path, 'row.jpg')]
	global CURRENT_IMAGE_INDEX
	CURRENT_IMAGE_INDEX = 0
	
	def render_result_image():
		global panel
		img = Image.open(ALL_FILES[CURRENT_IMAGE_INDEX])
		image_size = img.size
		img = ImageTk.PhotoImage(img)
		image_size = ((w-image_size[0])//2, (h-image_size[1])//2)
		panel = Label(show_result_frame, image=img)
		panel.imgtk = img
		panel.place(x=image_size[0], y=image_size[1])

	render_result_image()

	def ShowResultFrameBack():
		panel.place_forget()
		show_result_frame.place_forget()
		SelectScreen()

	def ShowResultFramePrevious():
		global CURRENT_IMAGE_INDEX
		if CURRENT_IMAGE_INDEX == 0:
			CURRENT_IMAGE_INDEX = 2
			panel.place_forget()
			render_result_image()
		else:
			CURRENT_IMAGE_INDEX -= 1
			panel.place_forget()
			render_result_image()

	def ShowResultFrameNext():
		global CURRENT_IMAGE_INDEX
		if CURRENT_IMAGE_INDEX == 2:
			CURRENT_IMAGE_INDEX = 0
			panel.place_forget()
			render_result_image()
		else:
			CURRENT_IMAGE_INDEX += 1
			panel.place_forget()
			render_result_image()

	Button(show_result_frame, text = "Back", font = ("Agency FB", 12, "bold"), relief = FLAT, bd = 0, width=10, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:ShowResultFrameBack()).place(x=900, y = 880)

	Button(show_result_frame, text = "Previous", font = ("Agency FB", 12, "bold"), relief = FLAT, bd = 0, width=10, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:ShowResultFramePrevious()).place(x=800, y = 880)
	Button(show_result_frame, text = "Next", font = ("Agency FB", 12, "bold"), relief = FLAT, bd = 0, width=10, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:ShowResultFrameNext()).place(x=1000, y = 880)

	Label(show_result_frame, text="AutoSudoku", font=("Comic Sans MS", 16, "bold"), bg="#FFFFFF").place(x=25, y=25)


def SelectImageScreen():
	image_frame.place(x=0, y=0)

	selected_image = filedialog.askopenfilename(initialdir=os.getcwd(), title="Select file", filetypes=( ("Image Files",(".jpg",".png",".jpeg")),("All Files", "*.*")))
	if not selected_image:
		image_frame.place_forget()
		SelectScreen()
		return
	
	img_read = cv2.imread(filename=selected_image, flags=1)
	if img_read is None:
		image_frame.place_forget()
		SelectScreen()
		return
		
	selected_image_rgb = cv2.cvtColor(img_read, cv2.COLOR_BGR2RGB)
	image_path = os.path.join(os.getcwd(), 'images', datetime.now().strftime("%d-%m-%Y %H-%M-%S"))
	os.makedirs(image_path, exist_ok=True)

	cv2.imwrite(os.path.join(image_path, 'row.jpg'), selected_image_rgb)

	Label(image_frame, text="Solving...", font=("Agency FB", 16, "bold"), bg="#FFFFFF").place(x=900, y=460)

	image, result = sudokuMain(os.path.join(image_path, 'row.jpg'))

	cv2.imwrite(os.path.join(image_path, 'row_solved.jpg'), image)
	cv2.imwrite(os.path.join(image_path, 'solved_plotted.jpg'), result)

	image_frame.place_forget()

	ShowResultFrame(image_path)

	def SelectImageScreenBack():
		image_frame.place_forget()
		SelectScreen()

	Button(image_frame, text = "Back", font = ("Agency FB", 12, "bold"), relief = FLAT, bd = 0, width=10, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:SelectImageScreenBack()).place(x=900, y = 880)

	Label(image_frame, text="AutoSudoku", font=("Comic Sans MS", 16, "bold"), bg="#FFFFFF").place(x=25, y=25)

def StartCameraScreen():
	camera_frame.place(x=0, y=0)

	imageFrame = Frame(window, width=640, height=480, borderwidth=4, bg='black')
	imageFrame.place(x=590, y=200)

	cap = cv2.VideoCapture(0)
	def show_frame():
		try:
			_, frame = cap.read()
			global frame_copy
			frame_copy = frame.copy()
			cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
			img = Image.fromarray(cv2image)
			imgtk = ImageTk.PhotoImage(image=img)
			display1.imgtk = imgtk
			display1.configure(image=imgtk)
			window.after(10, show_frame) 
		except Exception:
			pass
	display1 = Label(imageFrame)
	display1.grid(row=1, column=0)

	def capture_frame():
		if 'frame_copy' not in globals():
			return
		image_path = os.path.join(os.getcwd(), 'images', datetime.now().strftime("%d-%m-%Y %H-%M-%S"))
		os.makedirs(image_path, exist_ok=True)

		cv2.imwrite(os.path.join(image_path, 'row.jpg'), frame_copy)
		
		image, result = sudokuMain(os.path.join(image_path, 'row.jpg'))
		
		cv2.imwrite(os.path.join(image_path, 'row_solved.jpg'), image)
		cv2.imwrite(os.path.join(image_path, 'solved_plotted.jpg'), result)
		
		camera_frame.place_forget()
		imageFrame.place_forget()
		cap.release()
		cv2.destroyAllWindows()

		ShowResultFrame(image_path)

	Button(camera_frame, text = "Capture", font = ("Agency FB", 16, "normal"), relief = FLAT, bd = 0, width=12, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:capture_frame()).place(x=890, y = 700)

	show_frame()	

	def StartCameraScreenBack():
		camera_frame.place_forget()
		imageFrame.place_forget()
		cap.release()
		cv2.destroyAllWindows()
		SelectScreen()

	Button(camera_frame, text = "Back", font = ("Agency FB", 12, "bold"), relief = FLAT, bd = 0, width=10, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:StartCameraScreenBack()).place(x=900, y = 880)

	Label(camera_frame, text="AutoSudoku", font=("Comic Sans MS", 50, "bold"), bg="#FFFFFF").place(x=700, y=25)

def SelectScreen():
	select_frame.place(x=0, y=0)

	Label(select_frame, text="AutoSudoku", font=("Comic Sans MS", 75, "bold"), bg="#FFFFFF").place(x=600, y=200)

	Button(select_frame, text = "Start Camera", font = ("Agency FB", 28, "bold"), relief = FLAT, bd = 0, width=20, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:StartCameraScreen()).place(x=500, y = 600)

	Button(select_frame, text = "Select Image", font = ("Agency FB", 28, "bold"), relief = FLAT, bd = 0, width=20, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:SelectImageScreen()).place(x=1100, y = 600)

def RegisterScreen():
	register_frame.place(x=0, y=0)

	Label(register_frame, text="AutoSudoku", font=("Comic Sans MS", 50, "bold"), bg="#FFFFFF").place(x=700, y=25)
	Label(register_frame, text="Register User", font=("Comic Sans MS", 28, "bold"), bg="#FFFFFF").place(x=750, y=250)

	username_label = Label(register_frame, text="UserName", font = ("Agency FB",20,"bold"),relief = FLAT, fg="black", bg="#FFFFFF")
	username_label.place(x = 650, y = 350)
	username_entry = Entry(register_frame, font = ("Agency FB",20,"normal"), highlightthickness=2, bg="#FFFFFF", fg="black", highlightcolor="#006EFF", selectbackground="black", width=25)
	username_entry.place(x=800, y=350)
	
	email_label = Label(register_frame, text="Email", font = ("Agency FB",20,"bold"),relief = FLAT, fg="black", bg="#FFFFFF")
	email_label.place(x = 650, y = 425)
	email_entry = Entry(register_frame, font = ("Agency FB",20,"normal"), highlightthickness=2, bg="#FFFFFF", fg="black", highlightcolor="#006EFF", selectbackground="black", width=25)
	email_entry.place(x=800, y=425)
	
	password_label = Label(register_frame, text="Password", font = ("Agency FB",20,"bold"),relief = FLAT, fg="black", bg="#FFFFFF")
	password_label.place(x = 650, y = 500)
	password_entry = Entry(register_frame, font = ("Agency FB",20,"normal"), highlightthickness=2, bg="#FFFFFF", fg="black", highlightcolor="#006EFF", selectbackground="black", width=25, show='*')
	password_entry.place(x=800, y=500)

	def register_user():
		global LOGEDIN
		cursor.execute('''INSERT INTO user (username, email, password) VALUES (?, ?, ?)''', (username_entry.get(), email_entry.get(), password_entry.get()))
		conn.commit()
		LOGEDIN = True
		register_frame.place_forget()
		SelectScreen()
	registerbtn = Button(register_frame, text = "Register", font = ("Agency FB", 20, "bold"), relief = FLAT, bd = 0, width=31, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda : register_user())	
	registerbtn.place(x=725, y = 600)


def LoginScreen():
	login_frame.place(x=0, y=0)

	Label(login_frame, text="AutoSudoku", font=("Comic Sans MS", 50, "bold"), bg="#FFFFFF").place(x=700, y=25)
	Label(login_frame, text="Login User", font=("Comic Sans MS", 28, "bold"), bg="#FFFFFF").place(x=750, y=325)

	email_label = Label(login_frame, text="Email", font = ("Agency FB",20,"bold"),relief = FLAT, fg="black", bg="#FFFFFF")
	email_label.place(x = 650, y = 425)
	email_entry = Entry(login_frame, font = ("Agency FB",20,"normal"), highlightthickness=2, bg="#FFFFFF", fg="black", highlightcolor="#006EFF", selectbackground="black", width=25)
	email_entry.place(x=800, y=425)
	
	password_label = Label(login_frame, text="Password", font = ("Agency FB",20,"bold"),relief = FLAT, fg="black", bg="#FFFFFF")
	password_label.place(x = 650, y = 500)
	password_entry = Entry(login_frame, font = ("Agency FB",20,"normal"), highlightthickness=2, bg="#FFFFFF", fg="black", highlightcolor="#006EFF", selectbackground="black", width=25, show='*')
	password_entry.place(x=800, y=500)

	invalid_credentials_label = Label(login_frame, text="INVALID CREDENTIALS!!", font=("Comic Sans MS", 12, "bold"), bg="#FFFFFF", fg="red")
	def login_user():
		global LOGEDIN
		cursor.execute('''SELECT * FROM user where email = ? and password = ?''', (email_entry.get(), password_entry.get()))
		data = cursor.fetchone()
		if data == None:
			LOGEDIN = False
			invalid_credentials_label.place(x=750, y=675)
		else:
			LOGEDIN = True
			invalid_credentials_label.place_forget()
			loading_frame.place_forget()
			SelectScreen()
	loginbtn = Button(login_frame, text = "Login", font = ("Agency FB", 20, "bold"), relief = FLAT, bd = 0, width=31, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command= lambda : login_user())	
	loginbtn.place(x=725, y = 600)


def AuthenticationScreen():
	authentication_frame.place(x=0, y=0)

	Label(authentication_frame, text="AutoSudoku", font=("Comic Sans MS", 75, "bold"), bg="#FFFFFF").place(x=600, y=200)

	registerbtn = Button(authentication_frame, text = "Register", font = ("Agency FB", 28, "bold"), relief = FLAT, bd = 0, width=20, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:RegisterScreen())	
	registerbtn.place(x=500, y = 600)

	loginbtn = Button(authentication_frame, text = "Login", font = ("Agency FB", 28, "bold"), relief = FLAT, bd = 0, width=20, fg="#FFFFFF", bg='black', activebackground = "#E3E3E3",activeforeground = "#006EFF", command=lambda:LoginScreen())	
	loginbtn.place(x=1100, y = 600)
	
	
def LoadingScreen():
	loading_frame.place(x=0, y=0)

	Label(loading_frame, text="AutoSudoku", font=("Comic Sans MS", 75, "bold"), bg="#FFFFFF").place(x=600, y=200)
	
	for i in range(28):
		Label(loading_frame, bg="#574D72",width=2,height=1).place(x=(i+4)*50,y=690) 

	def play_animation(): 
		for j in range(28):
			Label(loading_frame, bg= 'black',width=2,height=1).place(x=(j+4)*50,y=690) 
			sleep(0.07)
			loading_frame.update_idletasks()
		else:
			loading_frame.place_forget()
			AuthenticationScreen()

	loading_frame.update()
	play_animation()
	
LoadingScreen()

# SelectScreen()
window.configure(background='#FFFFFF')
window.mainloop()

