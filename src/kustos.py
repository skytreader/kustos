import kivy
kivy.require("1.0.6")

import os

from kivy.app import App
from kivy.factory import Factory
from kivy.properties import ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from os.path import join, dirname
from glob import glob

class LoadDialog(FloatLayout):
    load = ObjectProperty(None)
    cancel = ObjectProperty(None)
    rootpath = os.getenv("HOME", os.getenv("PWD", "/"))

class KustosApp(App):
    
    SUPPORTED_IMG_EXTENSIONS = set(( "jpg", "jpeg", "png", "gif"))

    def build(self):
        root = self.root
        curdir = dirname(__file__)
        self.files = []
        
        self.image_idx = 0
        self._popup = None

    def on_pause(self):
        return True

    def next_image(self):
        self.image_idx = (self.image_idx + 1) % len(self.files)
        self.root.ids["main_img"].source = self.files[self.image_idx]

    def _is_img_filename(self, filename):
        parse = filename.rsplit(".", 1)
        if len(parse) == 2:
            return parse[0] in KustosApp.SUPPORTED_IMG_EXTENSIONS
        return False

    def show_load(self):
        content = LoadDialog()
        self._popup = Popup(title="Load Source Directory", content=content, size_hint=(0.9, 0.9))
        self._popup.open()

    def callback_load(self, path, filename):
        fullpath = join(path, filename[0])
        self.files = [filename for filename in glob(join(fullpath, "*")) if self._is_img_filename(filename)]
        if self.files:
            self.image_idx = 0
            self.root.ids["main_img"].source = self.files[self.image_idx]
            self.root.ids["txt_src_dir"].text = fullpath
            self._popup.dismiss()
        else:
            # FIXME Label can overflow the bounds of the popup. Long paths
            # should be properly truncated.
            Popup(
                title="Error",
                content=Label(text=f"No images found in {fullpath}."),
                size_hint=(0.7, 0.2)
            ).open()

    def close_popup(self):
        self._popup.dismiss()

Factory.register("LoadDialog", cls=LoadDialog)

if __name__ == "__main__":
    KustosApp().run()
