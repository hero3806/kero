import os

class Resource():
    
    def get_image(IMG:str):
        return f"resources/images/{IMG}.png"

    def get_font(font: str):
        return f"resources/fonts/{font}.ttf"

    def get_video(video:str):
        return f"resources/videos/{video}.mp4"