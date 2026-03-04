from tkinter import *
from tkinter import filedialog
from tkinter.ttk import Progressbar, Combobox
from tkinter import messagebox
import shutil
from api_handler import ElevenlabsAPI
from pypdf import PdfReader
import os

PLACEHOLDER_TEXT = "Start typing..."
BG_COLOR = '#FF88BA'

class TTSApp:
    def __init__(self):
        self.text = None
        self.api = ElevenlabsAPI()
        self.window = Tk()
        self.window.title('TTS App')
        self.window.geometry('600x500')
        self.window.config(padx=50, pady=20, bg=BG_COLOR)

        self.title_label = Label(self.window,
                                 text="Let's convert text to speech",
                                 font=('Comic Sans MS', 27, 'bold'),
                                 bg=BG_COLOR)
        self.title_label.grid(row=0, columnspan=5, pady=20)

        self.text_entry = Text(self.window, width=40, height=5, fg='grey', bg='#ffb5d4', font=('Ariel', 14))
        self.text_entry.insert('1.0', PLACEHOLDER_TEXT, 'center')
        self.text_entry.tag_configure("center", justify='center')
        self.text_entry.bind('<FocusIn>', self.on_entry_click)
        self.text_entry.bind('<FocusOut>', self.on_focusout)
        self.text_entry.bind('<KeyRelease>', self.on_typing)
        self.text_entry.grid(row=1, columnspan=5, pady=5)

        self.submit_button = Button(self.window, text="Submit".title(), state='disabled',
                                    command=self.submit, bg='#66D0BC')
        self.submit_button.grid(row=2, column=4, pady=10)

        self.or_label = Label(self.window, text="OR", font=('Ariel', 13), bg=BG_COLOR)
        self.or_label.grid(row=3, column=2)

        self.select_file_button = Button(self.window, text='Select File', bg='#3A8B95',
                                         command=self.select_file)
        self.select_file_button.grid(row=4, column=2, pady=15)

        self.gender_label = Label(self.window, text="Voice gender", font=('Ariel', 11), bg=BG_COLOR)
        self.gender_label.grid(row=5, column=1, sticky='w')

        self.gender_choice = Combobox(self.window, values=self.api.get_genders())
        self.gender_choice.current(0)
        self.gender_choice.bind('<<ComboboxSelected>>', self.on_gender_change)
        self.gender_choice.grid(row=5, column=2)

        self.lang_label = Label(self.window, text="Language", font=('Ariel', 11), bg=BG_COLOR)
        self.lang_label.grid(row=6, column=1, sticky='w')
        self.lang_choice = Combobox(self.window,
                                    values=self.api.get_languages(self.gender_choice.get()))
        self.lang_choice.current(0)
        self.lang_choice.bind('<<ComboboxSelected>>', self.on_lang_change)
        self.lang_choice.grid(row=6, column=2)

        self.voice_label = Label(self.window, text='Voice', font=('Ariel', 11), bg=BG_COLOR)
        self.voice_label.grid(row=7, column=1, sticky='w')
        self.voice_choice = Combobox(self.window,
                                     values=self.api.get_voices(self.gender_choice.get(), self.lang_choice.get()))
        self.voice_choice.current(0)
        self.voice_choice.grid(row=7, column=2)

        self.voice_info_label = Label(self.window, text='hey\nhow are you', bg=BG_COLOR, font=('Ariel', 9, 'italic'))
        self.voice_info_label.grid(row=7, column=3, sticky='w')

        self.status_label = Label(self.window, text="Waiting...", font=('Ariel', 13), bg=BG_COLOR)
        self.progress_bar = Progressbar(self.window, orient='horizontal', length=250, mode='determinate')
        self.download_button = Button(self.window, text='Download Audio', bg='#66D0BC', command=self.download_audio)

        self.window.mainloop()

    def on_gender_change(self, event):
        filtered_languages = self.api.get_languages(gender=self.gender_choice.get())
        self.lang_choice.config(values=filtered_languages)

        filtered_voices = self.api.get_voices(gender=self.gender_choice.get(), language=self.lang_choice.get())
        self.voice_choice.config(values=filtered_voices)

    def on_lang_change(self, event):
        filtered_voices = self.api.get_voices(gender=self.gender_choice.get(), language=self.lang_choice.get())
        self.voice_choice.config(values=filtered_voices)

    def on_voice_change(self, event):
        selected_voice = self.voice_choice.get()
        info = self.api.get_details(selected_voice)
        text = (f'description: {info.description}\n'
                f'')
        self.voice_info_label.config(text='')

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
        if self.text_entry.get('1.0', 'end-1c') == '' or self.text_entry.get('1.0', 'end-1c') == PLACEHOLDER_TEXT:
            self.submit_button.config(state='disabled', bg='#66D0BC')
        else:
            self.submit_button.config(state='normal', bg='#3A8B95')

    def submit(self):
        self.text = self.text_entry.get('1.0', 'end-1c')
        self.convert()

    def convert(self):
        self.progress_bar.grid(row=6, columnspan=3, pady=10)
        self.status_label.grid(row=5, columnspan=2)
        self.progress_bar['value'] = 10
        print(f'The input text: {self.text}')
        self.api.convert(self.text, self.voice_choice.get())
        # try:
        #     audio = self.elevenlabs.text_to_speech.convert(
        #         text=self.text,
        #         voice_id="JBFqnCBsd6RMkjVDRZzb",
        #         model_id="eleven_multilingual_v2",
        #         output_format="mp3_44100_128"
        #     )
        #     self.progress_bar['value'] = 70
        # except errors as e:
        #     print(f"Status code: {e.status_code}")
        #     self.status_label.config(text='Error', fg='red')
        # else:
        #     save(audio, 'output.mp3')
        #     self.progress_bar['value'] = 100
        # if os.path.exists('output.mp3'):
        #     self.finish_processing()
        #     print('Audio saved successfully')

    def select_file(self):
        filetypes = [("PDF files", "*.pdf")]
        filename = filedialog.askopenfilename(title='Select a file', initialdir=os.getcwd(), filetypes=filetypes)

        if filename:
            self.select_file_button.config(state='disabled')
            self.text = self.extract_text_from_pdf(filename)
            self.convert()

    def extract_text_from_pdf(self, filename):
        reader = PdfReader(filename)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:  # Ensure text was successfully extracted
                text += page_text + "\n"

        return text

    def finish_processing(self):
        self.status_label.config(text='Audio is ready, you can save it', fg='green')
        self.progress_bar.stop()
        self.select_file_button.config(state='normal')
        self.download_button.grid(row=6, columnspan=3, pady=10)
        self.download_button.config(state='normal')

    def download_audio(self):
        file_path = filedialog.asksaveasfilename(defaultextension='.mp3',
                                                 filetypes=[('mp3 files', '*.mp3')],
                                                 title='Save audio as',
                                                 initialfile='tts.mp3')
        if file_path:
            try:
                source_path = 'output.mp3'
                shutil.copy2(source_path, file_path)
                messagebox.showinfo('Success', 'Audio saved successfully')
                os.remove(source_path)
            except Exception as e:
                print(f"Error copying file: {e}")
                self.window.after(0, lambda: messagebox.showerror('Error', 'Image could not be saved\n'.format(e)))
            finally:
                self.status_label.grid_forget()