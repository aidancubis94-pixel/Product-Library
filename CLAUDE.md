# Product Library: house rules

## Pictures in documents

* **Product pictures must be original manufacturer images**, never renders. This covers FF&E selection
  pages, spec sheets and any other place a product is shown on its own. Take them from the manufacturer or
  distributor (or an image the user supplies). The datasheets in `spec-sheets/` are the first place to
  look: their embedded product photos can be extracted with pymupdf. Keep the file in the project's `ffe/pictures/` folder.
  If no original image can be found, leave the "Product picture to follow" frame and list it for the user;
  do not fall back to a render.
* **Renders are only for the landscape room scenes** (the wide in-situ pictures made with the Blender
  library and the room-scene workflow). The models in `models/` exist for those scenes.

## Colour options on FF&E selection pages

* **Every selection page shows the colours available**, in a "Colours available" card beside the product
  picture (made with `templates/ffe-schedule/colour_chart.py`; the quoted colour is outlined "As quoted").
* Use the **manufacturer's own colour images** (one per colour, e.g. from the datasheets in `spec-sheets/`)
  whenever they exist. Otherwise draw samples, and caption the card "Indicative tones, confirm against samples".
* Colours, names and codes come only from the manufacturer's data. If the options aren't known, show the quoted
  finish and add "[Colour options ... to confirm]" to the page's to-confirm list; never guess a range.
