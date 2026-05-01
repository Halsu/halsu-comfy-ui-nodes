class ReadLineByLine:
    def __init__(self):
        self.lines = []
        self.file_path = ""
        self.current_line = 0

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {
                    "multiline": False,
                    "default": "path/to/your/file.txt"
                }),
                "dummy": ("INT", {  # Renamed to "dummy"
                    "default": 0,
                    "min": 0,
                    "max": 10000,
                    "step": 1,
                    "display": "number"
                }),
            },
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "read_line_by_line"
    CATEGORY = "File Operations"

    def read_line_by_line(self, file_path, dummy):
        if self.file_path != file_path:
            self.file_path = file_path
            with open(file_path, 'r') as file:
                self.lines = file.readlines()
            self.current_line = 0

        if self.lines:
            output = self.lines[self.current_line].rstrip('\r\n')
            self.current_line = (self.current_line + 1) % len(self.lines)
            return (output,)
        else:
            return ("File is empty or not found",)

NODE_CLASS_MAPPINGS = {
    "ReadLineByLine": ReadLineByLine
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ReadLineByLine": "Read Line by Line"
}
