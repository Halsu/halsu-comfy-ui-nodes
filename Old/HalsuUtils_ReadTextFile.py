# HalsuUtils_ReadTextFile.py

# Global state so it survives across node instances / executions
_readtext_state = {}

class ReadTextFile:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {
                    "multiline": False,
                    "default": "path/to/your/file.txt"
                }),
            },
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "read_text_file"
    CATEGORY = "Halsu Utils"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        # Always re-run, bypass ComfyUI output cache
        return float("nan")

    def read_text_file(self, file_path):
        global _readtext_state

        # Initialize or reload file for this path
        st = _readtext_state.get(file_path)
        if st is None or not st.get("lines"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
            except Exception as e:
                return (f"Error reading file: {e}",)

            if not lines:
                return ("File is empty or not found",)

            st = {
                "lines": lines,
                "idx": 0,
            }
            _readtext_state[file_path] = st

        lines = st["lines"]
        idx = st["idx"]

        line = lines[idx].rstrip("\r\n")
        idx = (idx + 1) % len(lines)   # wrap after EOF

        st["idx"] = idx
        _readtext_state[file_path] = st

        return (line,)


NODE_CLASS_MAPPINGS = {
    "ReadTextFile": ReadTextFile
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ReadTextFile": "Read Text File"
}
