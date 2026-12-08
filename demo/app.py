"""Small demo: draw a box around a lesion on a mouth photo, get a mask proposal from SAM.

The mask is a proposal to speed up annotation. It is not a diagnosis and it is not checked:
an expert must look at it and correct it.

Nothing is saved on purpose and nothing is sent anywhere: the app only runs on this computer
(no public link), Gradio's usage statistics are off, and the photo stays in memory. Gradio still
keeps uploaded files in its temporary folder while the app runs.

    python demo/app.py                    # fine-tuned decoder from weights/ if it is there
    python demo/app.py --weights PATH     # another decoder
    python demo/app.py --original         # SAM with no fine-tuning only

The first run downloads SAM (facebook/sam-vit-base, about 375 MB) from Hugging Face.
On a computer without a GPU, the first box on a new photo takes some seconds (the image encoder runs
once per photo), the next boxes on the same photo are fast.
"""
import argparse
import os
from pathlib import Path

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageOps

SIZE = 1024  # long side of the photo, what SAM works with
MEAN = np.array([123.675, 116.28, 103.53])  # SAM's colour normalisation
STD = np.array([58.395, 57.12, 57.375])
DEFAULT_WEIGHTS = Path(__file__).resolve().parent.parent / "weights" / "sam_mask_decoder_lr3e-05_seed0.pt"
FINE_TUNED, ORIGINAL = "SAM fine-tuned (recommended)", "SAM, no fine-tuning"
WARNING = ("**This mask is an AI proposal for annotation, not a diagnosis.** "
           "It must be checked and corrected by an expert before any use.")


def prepare(image):
    """Photo turned the right way, RGB, long side 1024 px, as a numpy array (same as the notebook)."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    scale = SIZE / max(image.size)
    size = (round(image.width * scale), round(image.height * scale))
    return np.asarray(image.resize(size, Image.BICUBIC))


class Segmenter:
    """SAM ViT-B with the original mask decoder and, if given, a fine-tuned one."""

    def __init__(self, weights=None, device=None):
        from transformers import SamModel

        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = SamModel.from_pretrained("facebook/sam-vit-base").to(self.device).eval()
        self.decoders = {ORIGINAL: {k: v.clone() for k, v in self.model.mask_decoder.state_dict().items()}}
        if weights is not None:
            self.decoders[FINE_TUNED] = torch.load(weights, map_location=self.device)
        self.active = None
        self.cache = (None, None)  # (photo key, embedding): the encoder runs once per photo

    @torch.no_grad()
    def embedding(self, photo):
        key = (photo.shape, hash(photo.tobytes()))
        if self.cache[0] != key:
            h, w = photo.shape[:2]
            x = np.zeros((SIZE, SIZE, 3), np.float32)  # pad to a square, like the notebook does for SAM
            x[:h, :w] = (photo - MEAN) / STD
            x = torch.from_numpy(x).permute(2, 0, 1)[None].to(self.device)
            self.cache = (key, self.model.get_image_embeddings(x))
        return self.cache[1]

    @torch.no_grad()
    def segment(self, photo, box, decoder):
        """Mask (h, w) and the model's own quality guess (pred_iou) for one box (x0, y0, x1, y1) in photo pixels."""
        if self.active != decoder:
            self.model.mask_decoder.load_state_dict(self.decoders[decoder])
            self.active = decoder
        h, w = photo.shape[:2]
        sparse, dense = self.model.prompt_encoder(
            input_points=None, input_labels=None, input_masks=None,
            input_boxes=torch.tensor([[box]], dtype=torch.float32, device=self.device))
        raw, confidence = self.model.mask_decoder(
            image_embeddings=self.embedding(photo),
            image_positional_embeddings=self.model.get_image_wide_positional_embeddings(),
            sparse_prompt_embeddings=sparse, dense_prompt_embeddings=dense, multimask_output=False,
        )
        mask = F.interpolate(raw[:, 0], (SIZE, SIZE), mode="bilinear", align_corners=False)[0, 0, :h, :w] > 0
        return mask.cpu().numpy(), float(confidence[0, 0, 0])


def draw(photo, box=None, corner=None, mask=None):
    """The photo with the mask in colour, its border, the box and the first corner."""
    image = photo.astype(np.float32)
    if mask is not None:
        image[mask] = 0.55 * image[mask] + 0.45 * np.array([0, 224, 192])
    out = Image.fromarray(image.astype(np.uint8))
    pen = ImageDraw.Draw(out)
    if mask is not None:
        edge = mask & ~np.pad(mask, 1)[2:, 1:-1] | mask & ~np.pad(mask, 1)[:-2, 1:-1] \
            | mask & ~np.pad(mask, 1)[1:-1, 2:] | mask & ~np.pad(mask, 1)[1:-1, :-2]
        ys, xs = np.nonzero(edge)
        pen.point(list(zip(xs.tolist(), ys.tolist())), fill=(255, 255, 255))
    if box is not None:
        pen.rectangle(box, outline=(255, 200, 0), width=3)
    if corner is not None:
        x, y = corner
        pen.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(255, 200, 0), width=3)
    return out


def build_demo(segmenter):
    import gradio as gr

    choices = [name for name in (FINE_TUNED, ORIGINAL) if name in segmenter.decoders]

    def new_photo(image):
        if image is None:
            return None, None, None, "Upload a photo to start."
        photo = prepare(image)
        return photo, None, draw(photo), "Click the **first corner** of a box around the lesion."

    def click(photo, corner, decoder, event: gr.SelectData):
        if photo is None:
            return corner, None, "Upload a photo first."
        x, y = (int(v) for v in event.index)
        if corner is None:
            return (x, y), draw(photo, corner=(x, y)), "Now click the **opposite corner** of the box."
        box = [min(corner[0], x), min(corner[1], y), max(corner[0], x), max(corner[1], y)]
        if box[2] - box[0] < 5 or box[3] - box[1] < 5:
            return None, draw(photo), "The box is too small. Click the **first corner** again."
        mask, quality = segmenter.segment(photo, box, decoder)
        text = (f"{WARNING}\n\nModel: {decoder}. Mask area: {100 * mask.mean():.1f}% of the photo. "
                f"The model's own guess of the mask quality (`pred_iou`, shown from 0 to 1): **{min(quality, 1):.2f}**. "
                "In our tests this number helped to find bad masks but missed many of them, so check every mask. "
                "Click a new first corner to try another box.")
        return None, draw(photo, box=box, mask=mask), text

    with gr.Blocks(title="Oral lesion annotation helper") as demo:
        gr.Markdown("# Oral lesion annotation helper (SAM)\n"
                    "Upload a mouth photo, then click two opposite corners of a box around one lesion. "
                    "The model proposes the outline of the lesion inside the box.\n\n" + WARNING)
        photo, corner = gr.State(None), gr.State(None)
        with gr.Row():
            upload = gr.Image(label="Photo", type="pil", sources=["upload"], height=420)
            canvas = gr.Image(label="Click here: two corners of the box", type="pil", interactive=False, height=420)
        decoder = gr.Radio(choices, value=choices[0], label="Model")
        status = gr.Markdown("Upload a photo to start.")
        upload.change(new_photo, upload, [photo, corner, canvas, status])
        canvas.select(click, [photo, corner, decoder], [corner, canvas, status])
    return demo


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--weights", type=Path, default=DEFAULT_WEIGHTS, help="fine-tuned mask decoder (.pt)")
    parser.add_argument("--original", action="store_true", help="only SAM with no fine-tuning")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    weights = None
    if not args.original:
        if args.weights.exists():
            weights = args.weights
        else:
            print(f"no fine-tuned decoder at {args.weights}, only the original SAM is available")
    build_demo(Segmenter(weights)).launch(server_name="127.0.0.1", server_port=args.port, share=False)


if __name__ == "__main__":
    main()
