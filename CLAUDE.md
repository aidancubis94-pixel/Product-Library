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

* **Every selection page lists the other colours available**, in an "Other colours" card beside the product
  picture (made with `templates/ffe-schedule/colour_chart.py`). Show only the alternatives: the quoted colour is
  already the product picture, and leaving it out keeps the alternatives large enough to read.
* Use the **manufacturer's own colour images** (one per colour, e.g. from the datasheets in `spec-sheets/`)
  whenever they exist. Otherwise draw samples, and caption the card "Indicative tones, confirm against samples".
  Many colours (more than about five): use a double-width card (`wide: true`).
* Colours, names and codes come only from the manufacturer's data. If the product comes in one colour only, there
  is no card: say so in the product picture's caption ("White, the only colour Bosch lists"). If the options
  aren't known, add "[Colour options ... to confirm]" to the page's to-confirm list; never guess a range.

## Placement in room scenes

* **Motion sensors (PIRs) always go tucked into a room corner**, about 100 mm below the ceiling, never on a flat
  wall. Use a plate that looks into a corner, and crop close enough that the sensor reads at its true size.
* Where the manufacturer's image shows the product better than our model (a front-on view on a wall), place
  that image in the scene with `projects/5-marine-parade-avalon/scripts/composite_image.py` instead of the render.

