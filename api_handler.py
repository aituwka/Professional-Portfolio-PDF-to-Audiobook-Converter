import requests
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv
import os
import tempfile
import pygame

NEEDED_MODEL_ID = 'eleven_multilingual_v2'

class ElevenlabsAPI:
    def __init__(self):
        load_dotenv()
        self.elevenlabs = ElevenLabs(api_key = os.getenv("API_KEY"))
        self.endpoint = os.getenv("ENDPOINT")


        self.available_voices = []

        self.header = {'xi-api-key': os.getenv("API_KEY")}

        self.get_all_voices()

    def convert(self, text, selected_voice):
        voice_data = self.get_details(selected_voice)
        headers = {
            'xi-api-key': os.getenv("API_KEY"),
            'Content-Type': 'application/json',
            'Accept': 'audio/mpeg'
        }

        data = {
            'text': text,
            'model_id': NEEDED_MODEL_ID
        }
        try:
            response = requests.post(f'{self.endpoint}text-to-speech/{voice_data.voice_id}', headers=headers, json=data)
        except requests.exceptions.RequestException as e:
            print(e)
            save_path = 'error'

        else:
            save_path = 'output.mp3'

            with open(save_path, 'wb') as file:
                file.write(response.content)

        return save_path


    def get_all_voices(self):
        response = requests.get(f'{self.endpoint}voices', headers=self.header, params={'page_size': 30})
        response.raise_for_status()
        voices = response.json()['voices']

        for voice in voices:
            voice_name = voice['name'].split('-')
            formatted_data = {
                'id': voice['voice_id'],
                'name': voice_name[0].strip(),
                'description': voice_name[1].strip(),
                'gender': voice['labels']['gender'].capitalize(),
                'languages': voice['verified_languages']
            }
            self.available_voices.append(Voice(formatted_data))

    def get_genders(self):
        genders = sorted(list(set((voice.gender for voice in self.available_voices))))
        return genders

    def get_languages(self, gender):
        available_languages = []
        for voice in self.available_voices:
            if voice.gender == gender:
                for language in voice.languages:
                    if not language.locale in available_languages:
                        available_languages.append(language.locale)

        print(available_languages)
        return available_languages


    def get_voices(self, gender, language):
        available_voices = []
        for voice in self.available_voices:
            if voice.gender == gender:
                for l in voice.languages:
                    if l.locale == language:
                        available_voices.append(voice.name)
                        break
        return available_voices

    def get_details(self, voice):
        for voice_data in self.available_voices:
            if voice_data.name == voice:
                return voice_data

    def get_preview_voice(self, voice, language):
        for voice_data in self.available_voices:
            if voice_data.name == voice:
                for l in voice_data.languages:
                    if l.locale == language:
                        response = requests.get(l.preview_url)

                        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as file:
                            file.write(response.content)
                            path = file.name
                            return path


class Voice:
    def __init__(self, voice_data):
        self.name = voice_data['name']
        self.voice_id = voice_data['id']
        self.gender = voice_data['gender']
        self.description = voice_data['description']
        self.languages = []
        for lang_data in voice_data['languages']:
            if lang_data['model_id'] == NEEDED_MODEL_ID:
                language = Language(lang_data)
                self.languages.append(language)


class Language:
    def __init__(self, language_data):
        self.name = language_data['language']
        self.model_id = language_data['model_id']
        self.locale = language_data['locale']
        self.preview_url = language_data['preview_url']
        self.accent = language_data['accent']

