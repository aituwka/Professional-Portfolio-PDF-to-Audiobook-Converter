from tkinter import *
from tkinter import filedialog
from tkinter.ttk import Combobox, Scale, Style
from tkinter import messagebox
import shutil
from api_handler import ElevenlabsAPI
from pypdf import PdfReader
import os
import pygame
from PIL import ImageTk
import threading
from mutagen.mp3 import MP3
import time

pygame.mixer.init()

PLACEHOLDER_TEXT = "Start typing..."
BG_COLOR = '#FF88BA'
BG_DISABLED = '#66D0BC'
BG_NORMAL = '#3A8B95'

class TTSApp:
    def __init__(self):
        self.text = None
        self.api = ElevenlabsAPI()
        self.player = None

        self.voice = None
        self.gender = None
        self.lang = None
        self.accent = None
        self.description = None
        self.path = None


        self.window = Tk()
        self.window.title('TTS App')
        self.window.geometry('600x600')
        self.window.config(padx=50, pady=20, bg=BG_COLOR)

        self.title_label = Label(self.window,
                                 text="Let's convert text to speech",
                                 font=('Comic Sans MS', 27, 'bold'),
                                 bg=BG_COLOR)
        self.title_label.grid(row=0, columnspan=5, pady=20)

        self.selection_frame = Frame(self.window, bg=BG_COLOR)
        self.selection_frame.grid(row=1, column=1, columnspan=3, pady=5)

        self.input_label = Label(self.selection_frame, text='Choose an input option:', justify='left', font=('Ariel', 13), bg=BG_COLOR)
        self.input_label.grid(row=0, columnspan=2, pady=5)

        self.source = StringVar(value='text')
        self.text_radio = Radiobutton(self.selection_frame, text='Write text', font=('Ariel', 12), variable=self.source, value='text', bg=BG_COLOR, command=self.source_changed)
        self.pdf_radio = Radiobutton(self.selection_frame, text='Upload PDF', font=('Ariel', 12), variable=self.source, value='pdf', bg=BG_COLOR, command=self.source_changed)
        self.text_radio.grid(row=1, column=0, pady=5)
        self.pdf_radio.grid(row=1, column=1, pady=5)

        self.text_entry = Text(self.window, width=40, height=5, fg='grey', bg='#ffb5d4', font=('Ariel', 14))
        self.text_entry.insert('1.0', PLACEHOLDER_TEXT, 'center')
        self.text_entry.tag_configure("center", justify='center')
        self.text_entry.bind('<FocusIn>', self.on_entry_click)
        self.text_entry.bind('<FocusOut>', self.on_focusout)
        self.text_entry.bind('<KeyRelease>', self.on_typing)

        self.select_file_button = Button(self.window, text='Select File', bg='#3A8B95',
                                         command=self.select_file)

        self.voice_option_frame = Frame(self.window, bg=BG_COLOR)
        self.voice_option_frame.grid(row=3, column=1, columnspan=2, pady=10)

        self.gender_label = Label(self.voice_option_frame, text="Voice gender", font=('Ariel', 11), bg=BG_COLOR)
        self.gender_label.grid(row=0, column=1, sticky='w')

        self.gender_choice = Combobox(self.voice_option_frame, values=self.api.get_genders())
        self.gender_choice.current(0)
        self.gender_choice.bind('<<ComboboxSelected>>', self.on_gender_change)
        self.gender_choice.grid(row=0, column=2)
        self.gender=self.gender_choice.get()

        self.lang_label = Label(self.voice_option_frame, text="Language", font=('Ariel', 11), bg=BG_COLOR)
        self.lang_label.grid(row=1, column=1, sticky='w')
        self.lang_choice = Combobox(self.voice_option_frame,
                                    values=self.api.get_languages(self.gender_choice.get()))
        self.lang_choice.current(0)
        self.lang_choice.bind('<<ComboboxSelected>>', self.on_lang_change)
        self.lang_choice.grid(row=1, column=2)
        self.lang = self.lang_choice.get()

        self.voice_label = Label(self.voice_option_frame, text='Voice', font=('Ariel', 11), bg=BG_COLOR)
        self.voice_label.grid(row=2, column=1, sticky='w')
        self.voice_choice = Combobox(self.voice_option_frame,
                                     values=self.api.get_voices(self.gender_choice.get(), self.lang_choice.get()))
        self.voice_choice.current(0)
        self.voice_choice.bind('<<ComboboxSelected>>', self.on_voice_change)
        self.voice_choice.grid(row=2, column=2)
        self.voice = self.voice_choice.get()

        self.info_frame = Frame(self.window, bg=BG_COLOR)
        self.info_frame.grid(row=3, column=3, columnspan=2, pady=5)

        self.voice_info_label = Label(self.info_frame, bg=BG_COLOR, font=('Arial', 9, 'italic'), justify='left')
        self.voice_info_label.grid(row=0, columnspan=2, sticky='w')

        self.preview_button = Button(self.info_frame, text="Preview", state='disabled', command=self.play_preview)

        self.convert_button = Button(self.window, text='Convert', state='disabled', command=self.convert, font=('Ariel', 13), bg=BG_DISABLED)
        self.convert_button.grid(row=5, column=2, pady=10)

        self.status_label = Label(self.window, text="Converting...", font=('Ariel', 13), bg=BG_COLOR)
        self.download_button = Button(self.window, text='Download Audio', width=15, bg=BG_NORMAL, command=self.download_audio)

        self.source_changed()
        self.window.mainloop()

    def source_changed(self):
        if self.source.get() == 'text':
            self.text_entry.grid(row=2, columnspan=5, pady=5)
            self.select_file_button.grid_forget()
        else:
            self.select_file_button.grid(row=2, column=2, pady=15, sticky='w')
            self.text_entry.grid_forget()

    def on_gender_change(self, event):
        self.gender = self.gender_choice.get()
        filtered_languages = self.api.get_languages(gender=self.gender_choice.get())
        self.lang_choice.config(values=filtered_languages)
        self.lang_choice.current(0)

        filtered_voices = self.api.get_voices(gender=self.gender_choice.get(), language=self.lang_choice.get())
        self.voice_choice.config(values=filtered_voices)
        self.voice_choice.current(0)

    def on_lang_change(self, event):
        self.lang = self.lang_choice.get()
        filtered_voices = self.api.get_voices(gender=self.gender_choice.get(), language=self.lang_choice.get())
        self.voice_choice.config(values=filtered_voices)
        self.voice_choice.current(0)

    def on_voice_change(self, event):
        self.voice = self.voice_choice.get()
        info = self.api.get_details(self.voice)
        accent = ''.join([l.accent for l in info.languages if l.locale==self.lang])
        if accent=='':
            accent = 'None'

        self.path = self.api.get_preview_voice(self.voice, self.lang)

        text = (f'Accent: {accent}\n'
                f'{info.description}'
            )
        self.voice_info_label.config(text=text)
        self.preview_button.config(state='normal')
        self.preview_button.grid(row=1, column=0, sticky='w')

    def on_entry_click(self, event):
        """Function to be called when the entry is clicked."""
        if self.text_entry.get('1.0', 'end-1c') == PLACEHOLDER_TEXT:
            self.text_entry.delete('1.0', END)
            self.text_entry.config(fg='black')  # Change text color to normal

    def on_focusout(self, event):
        """Function to be called when the entry loses focus."""
        if self.text_entry.get('1.0', 'end-1c') == '':
            self.text_entry.insert('1.0', PLACEHOLDER_TEXT)
            self.text_entry.config(fg='grey')  # Change text color to gray

    def on_typing(self, event):
        """Function to be called when the user starts typing."""
        self.text = self.text_entry.get('1.0', 'end-1c')
        if self.text_entry.get('1.0', 'end-1c') == '' or self.text_entry.get('1.0', 'end-1c') == PLACEHOLDER_TEXT:
            self.convert_button.config(state='disabled', bg=BG_DISABLED)
        else:
            self.convert_button.config(state='normal', bg=BG_NORMAL)

    def play_preview(self):
        pygame.mixer.music.load(self.path)
        pygame.mixer.music.play()

    def convert(self):
        self.convert_button.config(state='disabled', bg=BG_DISABLED)
        self.text_entry.config(state='disabled')
        self.text_radio.config(state='disabled')
        self.pdf_radio.config(state='disabled')
        self.status_label.grid(row=6, column=1, columnspan=3)
        threading.Thread(target=self.run_conversion, daemon=True).start()

    def run_conversion(self):
        self.api.convert(self.text, self.voice)
        self.window.after(0, self.finish_processing)

    def select_file(self):
        filetypes = [("PDF files", "*.pdf")]
        filename = filedialog.askopenfilename(title='Select a file', initialdir=os.getcwd(), filetypes=filetypes)

        if filename:
            self.select_file_button.config(state='disabled')
            self.text = self.extract_text_from_pdf(filename)
            self.convert_button.config(state='normal', bg=BG_NORMAL)

    def extract_text_from_pdf(self, filename):
        reader = PdfReader(filename)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:  # Ensure text was successfully extracted
                text += page_text + "\n"

        return text

    def finish_processing(self):
        if os.path.exists(self.api.OUTPUT_FILE):
            self.player = AudioPlayer(self.window, self.api.OUTPUT_FILE)
            self.player.create_widgets(row=8, column=1)
            self.status_label.config(text='Audio is ready, you can save it', fg='green')
            self.select_file_button.config(state='normal')
            self.download_button.grid(row=9, column=2, pady=10)
            self.download_button.config(state='normal')
        else:
            self.status_label.config(text='Error occurred while converting. Please try again', fg='green')
            self.convert_button.config(state='normal', bg=BG_NORMAL)

    def download_audio(self):
        file_path = filedialog.asksaveasfilename(defaultextension='.mp3',
                                                 filetypes=[('mp3 files', '*.mp3')],
                                                 title='Save audio as',
                                                 initialfile='tts.mp3')
        if file_path:
            try:
                source_path = self.api.OUTPUT_FILE
                shutil.copy2(source_path, file_path)
                messagebox.showinfo('Success', 'Audio saved successfully')
                os.remove(source_path)
            except Exception as e:
                print(f"Error copying file: {e}")
                self.window.after(0, lambda: messagebox.showerror('Error', f'Audio could not be saved\n{e}'))
            finally:
                self.status_label.grid_forget()

class AudioPlayer(Frame):
    def __init__(self, root, audio_file_path):
        super().__init__(root)

        self.slider_width = 150
        self.knob_radius = 5

        self.window = root
        self.audio_file = audio_file_path

        pygame.mixer.music.load(self.audio_file)
        self.track_length = MP3(self.audio_file).info.length

        self.move_interval = self.slider_width / self.track_length

        self.is_paused = False
        self.is_playing = False
        self.is_slider_dragging = False

        self.start_pos = 0
        self.start_time = 0

        self.pause_img = ImageTk.PhotoImage(file='assets/a-pause-button.png')
        self.play_img = ImageTk.PhotoImage(file='assets/a-play-button.png')
        self.replay_img = ImageTk.PhotoImage(file='assets/a-replay-button.png')


    def create_widgets(self, row, column):
        self.config(bg=BG_COLOR)
        self.grid(row=row, column=column, columnspan=3)

        self.play_button = Button(self, image=self.play_img, command=self.toggle_audio, bg=BG_COLOR,
                                  relief='flat', state='normal', highlightthickness=0)
        self.play_button.image = self.play_img
        self.play_button.pack(side='left', padx=5)

        self.current_time = Label(self, text='0:00', bg=BG_COLOR)
        self.current_time.pack(side='left', padx=2)

        self.canvas = Canvas(self, bg=BG_COLOR, highlightthickness=0, height=20, width=self.slider_width+5, bd=0, relief='flat')
        self.canvas.pack(side='left', padx=5)

        self.line = self.canvas.create_line(10, 10, self.slider_width, 10, width=2, fill='#444')
        self.progress = self.canvas.create_line(10, 10, 10, 10, width=2, fill='#4fd1c5')
        self.knob = self.canvas.create_oval(10-self.knob_radius, 10-self.knob_radius,
                                10+self.knob_radius, 10+self.knob_radius, fill='white', outline='')
        self.canvas.bind('<Button-1>', self.start_drag)
        self.canvas.bind('<B1-Motion>', self.move_knob)
        self.canvas.bind('<ButtonRelease-1>', self.stop_drag)

        self.total_time = Label(self, text=self.format_time(self.track_length), bg=BG_COLOR)
        self.total_time.pack(side='left', padx=5)

        self.update_slider()

    def move_knob(self, event):
        x = event.x
        x = max(10, min(self.slider_width, x))

        r = self.knob_radius
        self.canvas.coords(self.knob, x-r, 10-r, x+r, 10+r)
        self.canvas.coords(self.progress, 10, 10, x, 10)

        progress = (x - 10) / (self.slider_width - 10)
        self.start_pos = progress * self.track_length

    def toggle_audio(self):
        if self.is_playing:
            pygame.mixer.music.pause()

            elapsed = time.time() - self.start_time
            self.start_pos += elapsed

            self.is_playing = False
            self.is_paused = True

            self.play_button.config(image=self.play_img)

        elif self.is_paused:
            pygame.mixer.music.unpause()

            self.start_time = time.time()

            self.is_playing = True
            self.is_paused = False

            self.play_button.config(image=self.pause_img)
        else:
            self.canvas.coords(self.knob, 10-self.knob_radius, 10-self.knob_radius,
                                10+self.knob_radius, 10+self.knob_radius)
            self.start_pos = 0

            pygame.mixer.music.play(start=self.start_pos)
            self.play_button.config(image=self.pause_img)

            self.start_time = time.time()

            self.is_playing = True
            self.is_paused = False

    def start_drag(self, event):
        self.is_slider_dragging = True
        pygame.mixer.music.pause()
        self.move_knob(event)

    def stop_drag(self, event):
        self.is_slider_dragging = False

        pygame.mixer.music.play(start=self.start_pos)
        self.play_button.config(image=self.pause_img)

        self.start_time = time.time()

        self.is_playing = True
        self.is_paused = False

    def update_slider(self):
        if self.is_playing and not self.is_slider_dragging:
            elapsed = time.time() - self.start_time
            position = self.start_pos + elapsed
            knob_current_pos = 10 + (position / self.track_length) * self.slider_width
            knob_current_pos = max(10, min(self.slider_width, knob_current_pos))

            self.canvas.coords(self.progress, 10, 10, knob_current_pos, 10)

            self.canvas.coords(self.knob, knob_current_pos - self.knob_radius, 10 - self.knob_radius,
                               knob_current_pos + self.knob_radius, 10 + self.knob_radius)

            self.current_time.config(text=self.format_time(position))

            if position >= self.track_length:
                self.canvas.coords(self.knob, self.slider_width - self.knob_radius, 10 - self.knob_radius,
                               self.slider_width + self.knob_radius, 10 + self.knob_radius)

                self.canvas.coords(10, 10, 10, 10)

                self.is_playing = False
                self.is_paused = False
                self.start_pos = 0

                self.play_button.config(image=self.replay_img)
        self.window.after(50, self.update_slider)

    def format_time(self, seconds):
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f'{minutes}:{seconds:02d}'
