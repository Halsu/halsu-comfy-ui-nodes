class LoadImageSequentially:
    """
    A minimal node for loading images sequentially from an uploaded list.

    Users can upload multiple images, and the node displays them one after another, triggered by a dummy input.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGEUPLOAD", {  # Enables multiple image uploads
                    "image_upload": True
                }),
                "dummy": ("INT", {  # Dummy input to trigger the next image load
                    "default": 0,
                    "min": 0,
                    "max": 10000,
                    "step": 1,
                    "display": "number"
                }),
            },
        }

    RETURN_TYPES = ("IMAGE",)  # The return type is an image
    FUNCTION = "load_next_image"
    CATEGORY = "Image Operations"

    def __init__(self):
        self.current_image_index = 0
        self.images = []

    def load_next_image(self, images, dummy):
        # Update images if new ones are uploaded
        if not self.images or self.images != images:
            self.images = images
            self.current_image_index = 0

        # Load the next image in the sequence
        if self.images:
            current_image = self.images[self.current_image_index]
            self.current_image_index = (self.current_image_index + 1) % len(self.images)
            return (current_image,)
        else:
            return ("No images uploaded",)

NODE_CLASS_MAPPINGS = {
    "LoadImageSequentially": LoadImageSequentially
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LoadImageSequentially": "Load Image Sequentially"
}
