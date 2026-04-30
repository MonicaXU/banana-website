# Deploy Banana Bliss as a static site

This project can now be deployed as a static site.

## What changed

- No backend is required for the website to run.
- Customer feedback is saved with `localStorage`.
- Comments persist in the same browser, but are not shared across different users or devices.

## Render static site setup

Create a **Static Site** on Render and use:

- **Build Command:** leave blank
- **Publish Directory:** `.`

## Important limitation

Because this is now a static website:

- there is no real database
- comments are stored only in each visitor's browser

If you want shared public comments later, connect the site to a hosted backend such as Supabase or Firebase.
