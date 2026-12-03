# Gee Gym — website redesign

A modern, dark/pink single-page redesign of [gee-gym.com](https://www.gee-gym.com), the 24/7 gym in Hallandale Beach, FL.

- `index.html` — page structure (same sections as the current homepage, plus memberships and short-term passes)
- `styles.css` — theme, layout and animations
- `script.js` — scroll reveals, membership toggle, mobile menu, contact + newsletter forms
- `assets/` — photos, logo, awards and hero video from the current site

## Preview locally

Open `index.html` in a browser, or run the small static server:

```powershell
powershell -ExecutionPolicy Bypass -File .claude/serve.ps1
```

then visit http://localhost:5173.

## Forms

- **Contact form** opens the visitor's email app addressed to support@gee-gym.com.
- **Newsletter** posts to FormSubmit, which emails each signup to support@gee-gym.com. The first live signup triggers a one-time activation email that must be confirmed.
