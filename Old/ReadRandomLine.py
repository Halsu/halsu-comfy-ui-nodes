import random

class ReadRandomLine:
    def __init__(self):
        self.lines = []
        self.file_path = ""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {
                    "multiline": False,
                    "default": "path/to/your/file.txt"
                }),
                "random_trigger": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 10000,
                    "step": 1,
                    "display": "number"
                }),
            },
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "read_random_line"
    CATEGORY = "File Operations"

    def read_random_line(self, file_path, random_trigger):
        if self.file_path != file_path:
            self.file_path = file_path
            with open(file_path, 'r') as file:
                self.lines = file.readlines()

        if self.lines:
            line_number = random.randint(0, len(self.lines) - 1)
            output = self.lines[line_number].rstrip('\r\n')
            return (output,)
        else:
            return ("File is empty or not found",)

NODE_CLASS_MAPPINGS = {
    "ReadRandomLine": ReadRandomLine
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ReadRandomLine": "Read Random Line"
}
