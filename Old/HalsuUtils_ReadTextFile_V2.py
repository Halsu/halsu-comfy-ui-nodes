# HalsuUtils_ReadTextFile_V2.py

# Global state so it survives across node instances / executions
_readtext_state = {}

class ReadTextFile_V2:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {
                    "multiline": False,
                    "default": "path/to/your/file.txt"
                }),
                "runs_per_line": ("INT", {
                    "default": 1,
                    "min": 1,
                    "max": 1000,
                    "step": 1
                }),
            },
            "optional": {
                "add_before": ("STRING", {
                    "multiline": True,
                    "default": ""
                }),
                "add_after": ("STRING", {
                    "multiline": True,
                    "default": ""
                }),
            },
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "read_text_file_V2"
    CATEGORY = "Halsu Utils"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        # Always re-run, bypass ComfyUI output cache
        return float("nan")

    def read_text_file_V2(self, file_path, runs_per_line, add_before="", add_after=""):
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
                "run_count": 0,
            }
            _readtext_state[file_path] = st

        lines = st["lines"]
        idx = st["idx"]
        run_count = st.get("run_count", 0)

        # Get current line
        line = lines[idx].rstrip("\r\n")
        
        # Build the result with add_before and add_after
        result_parts = []
        if add_before:
            result_parts.append(add_before)
        result_parts.append(line)
        if add_after:
            result_parts.append(add_after)
        
        result = "\n".join(result_parts)
        
        # Increment run counter
        run_count += 1
        
        # Check if we should advance to next line
        if run_count >= runs_per_line:
            idx = (idx + 1) % len(lines)   # wrap after EOF
            run_count = 0  # reset counter

        # Update state
        st["idx"] = idx
        st["run_count"] = run_count
        _readtext_state[file_path] = st

        return (result,)


NODE_CLASS_MAPPINGS = {
    "ReadTextFile_V2": ReadTextFile_V2
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ReadTextFile": "Read Text File"
}