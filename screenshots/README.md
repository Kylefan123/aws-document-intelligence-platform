# Screenshots

Screenshots are taken after deploying locally with Docker Compose.

## How to take screenshots

```bash
# Start the full local stack
make dev

# Open http://localhost:5173 in a browser
# Use the sample credentials loaded by:
make seed-docker
# alice@example.com / password123
```

## Planned screenshots

| Filename | Page | What to capture |
|----------|------|-----------------|
| `01-login.png` | `/login` | Login form, clean state |
| `02-register.png` | `/register` | Registration form |
| `03-dashboard-empty.png` | `/dashboard` | Empty state with upload CTA |
| `04-dashboard-populated.png` | `/dashboard` | Stats cards + document table with mixed statuses |
| `05-upload-modal.png` | `/dashboard` | Upload modal with a file selected |
| `06-upload-progress.png` | `/dashboard` | Upload modal showing progress bar |
| `07-document-processing.png` | `/documents/:id` | Detail page with `processing` badge |
| `08-document-completed.png` | `/documents/:id` | Detail page with extracted text and summary |
| `09-document-failed.png` | `/documents/:id` | Detail page showing error message |

## Adding screenshots to the README

Once captured, add them to the Screenshots section in the root `README.md`:

```markdown
### Login
![Login page](screenshots/01-login.png)

### Dashboard
![Dashboard](screenshots/04-dashboard-populated.png)
```
