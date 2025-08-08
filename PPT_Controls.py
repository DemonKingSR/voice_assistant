import os
import win32com.client  # type: ignore

class PPTControl:
    def __init__(self):
        self.application = None
        self.presentation = None

    def open_ppt(self, filepath):  # ok
        if not os.path.exists(filepath):
            raise FileNotFoundError("Specified file does not exist.")
        self.application = win32com.client.Dispatch("PowerPoint.Application")
        self.application.Visible = True
        self.presentation = self.application.Presentations.Open(filepath)

    def close_ppt(self):  # ok
        if self.presentation:
            self.presentation.Close()
            self.presentation = None
        if self.application:
            self.application.Quit()
            self.application = None

    def start_presentation(self):  # ok
        if self.presentation:
            self.presentation.SlideShowSettings.Run()

    def close_presentation(self):  # ok
        if self.application and self.presentation:
            slide_show = self.application.SlideShowWindows(1)
            slide_show.View.Exit()

    def next_slide(self):  # ok
        if self.application:
            self.application.SlideShowWindows(1).View.Next()

    def previous_slide(self):  # ok
        if self.application:
            self.application.SlideShowWindows(1).View.Previous()

    def go_to_slide(self, slide_number):  # ok
        if self.application:
            self.application.SlideShowWindows(1).View.GotoSlide(slide_number)

    def get_active_slide(self):
        """Retrieve the currently active slide during the presentation."""
        if self.application and self.presentation:
            slide_show = self.application.SlideShowWindows(1)
            return slide_show.View.Slide
        return None