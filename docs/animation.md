# Profile SVG animation notes

The profile hero, project-card borders, and activity strip use inline CSS animations in local SVG assets. Each animated asset has a stable static rendering and includes a prefers-reduced-motion: reduce rule.

## Why a desktop browser may show no motion

On Windows, the operating-system animation preference is exposed to browsers through the CSS prefers-reduced-motion media feature. When it is set to reduce, the profile intentionally stops non-essential animation while preserving the text, project cards, graph bars, and activity numbers.

- **Windows 11:** Settings → Accessibility → Visual Effects → Animation effects.
- **Windows 10:** Settings → Ease of Access → Display → Show animations in Windows.

The activity numbers are refreshed by the scheduled GitHub Actions workflow. A daily number change is separate from the decorative SVG animation and does not prove that CSS motion is enabled.

## Check the browser preference

In Chrome or Edge:

1. Open the profile page and press F12.
2. Open the DevTools Command Menu with Ctrl+Shift+P.
3. Search for **Emulate CSS prefers-reduced-motion**.
4. Set the emulation to **No emulation**, then reload the profile page.

If the system's reduced-motion preference is intentionally enabled, leave it enabled. The static rendering is the expected accessible behavior. Do not remove the reduced-motion rule just to force motion.

## Maintain the SVG cards

The project cards are generated from scripts/build_cards.py. Update the card data there, then regenerate the SVG files from the repository root by running:

    python scripts/build_cards.py

Run the automated checks before opening a pull request:

    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests -v
