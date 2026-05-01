import re
from typing import Dict, List, Set, Tuple

import comfy.sd
import comfy.utils
import folder_paths


class KeywordPromptLoRA:
    """Replace [keyword] macros in prompt and conditionally apply LoRAs in slot order."""

    CATEGORY = "halsu"
    FUNCTION = "process"
    RETURN_TYPES = ("MODEL", "CLIP", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("model", "clip", "prompt", "matched_keys", "missing_keys")

    _lora_cache: Dict[str, object] = {}

    @classmethod
    def INPUT_TYPES(cls):
        loras = ["None"] + folder_paths.get_filename_list("loras")

        required = {
            "model": ("MODEL",),
            "clip": ("CLIP",),
            "prompt": ("STRING", {"multiline": True, "default": ""}),
        }

        for i in range(1, 11):
            prefix = f"slot{i}_"
            required.update(
                {
                    f"{prefix}enabled": ("BOOLEAN", {"default": False}),
                    f"{prefix}key": ("STRING", {"default": ""}),
                    f"{prefix}replacement_text": ("STRING", {"multiline": True, "default": ""}),
                    f"{prefix}lora_name": (loras,),
                    f"{prefix}strength_model": (
                        "FLOAT",
                        {"default": 1.0, "min": -20.0, "max": 20.0, "step": 0.05},
                    ),
                    f"{prefix}strength_clip": (
                        "FLOAT",
                        {"default": 1.0, "min": -20.0, "max": 20.0, "step": 0.05},
                    ),
                    f"{prefix}case_sensitive": ("BOOLEAN", {"default": False}),
                }
            )

        return {"required": required}

    def _all_bracket_tokens(self, text: str) -> List[str]:
        return re.findall(r"\[([^\[\]]+)\]", text)

    def _token_present(self, text: str, key: str, case_sensitive: bool) -> bool:
        pattern = rf"\[{re.escape(key)}\]"
        flags = 0 if case_sensitive else re.IGNORECASE
        return re.search(pattern, text, flags) is not None

    def _replace_token(self, text: str, key: str, replacement: str, case_sensitive: bool) -> str:
        pattern = rf"\[{re.escape(key)}\]"
        flags = 0 if case_sensitive else re.IGNORECASE
        return re.sub(pattern, replacement, text, flags=flags)

    def _load_lora(self, lora_name: str):
        if lora_name in self._lora_cache:
            return self._lora_cache[lora_name]

        lora_path = folder_paths.get_full_path("loras", lora_name)
        if not lora_path:
            raise ValueError(f"LoRA not found: {lora_name}")

        lora = comfy.utils.load_torch_file(lora_path, safe_load=True)
        self._lora_cache[lora_name] = lora
        return lora

    def process(self, model, clip, prompt, **kwargs):
        updated_prompt = prompt
        updated_model = model
        updated_clip = clip

        matched_keys: List[str] = []
        matched_bracket_tokens: Set[str] = set()

        for i in range(1, 11):
            prefix = f"slot{i}_"
            enabled = kwargs[f"{prefix}enabled"]
            if not enabled:
                continue

            key = kwargs[f"{prefix}key"].strip()
            if not key:
                continue

            case_sensitive = kwargs[f"{prefix}case_sensitive"]
            if not self._token_present(updated_prompt, key, case_sensitive):
                continue

            replacement_text = kwargs[f"{prefix}replacement_text"]
            replacement = replacement_text if replacement_text != "" else key
            updated_prompt = self._replace_token(updated_prompt, key, replacement, case_sensitive)

            matched_keys.append(key)
            matched_bracket_tokens.add(key if case_sensitive else key.lower())

            lora_name = kwargs[f"{prefix}lora_name"]
            if lora_name and lora_name != "None":
                strength_model = kwargs[f"{prefix}strength_model"]
                strength_clip = kwargs[f"{prefix}strength_clip"]
                lora = self._load_lora(lora_name)
                updated_model, updated_clip = comfy.sd.load_lora_for_models(
                    updated_model, updated_clip, lora, strength_model, strength_clip
                )

        missing_tokens: List[str] = []
        for token in self._all_bracket_tokens(prompt):
            token_key = token
            if token_key in matched_bracket_tokens or token_key.lower() in matched_bracket_tokens:
                continue
            if token not in missing_tokens:
                missing_tokens.append(token)

        matched_keys_str = ",".join(matched_keys)
        missing_keys_str = ",".join(missing_tokens)
        return (updated_model, updated_clip, updated_prompt, matched_keys_str, missing_keys_str)


NODE_CLASS_MAPPINGS = {
    "KeywordPromptLoRA": KeywordPromptLoRA,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "KeywordPromptLoRA": "Keyword → Prompt + LoRA",
}
