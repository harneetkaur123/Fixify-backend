GUIDE: Profile image upload and API changes

This document explains the changes made to support profile image uploads and how to use them.

Modified files
- `models/user.py`: uses `profile_photo` as the canonical profile image column.
- `controllers/auth_controller.py`: augmented login response to include `profile_photo_url`.
- `services/auth_service.py`: `apply_profile_data` writes `profile_photo` and legacy avatar support remains.
- `config.py`: increased `MAX_PROFILE_PHOTO_SIZE` default to 5MB.
- `utils/validators.py`: validator message updated to reflect configured max size.
- `app.py`: already serves `/uploads/profile/<filename>` using `send_from_directory`.

Database
- Profile images are stored in the existing `profile_photo` column in the `users` table.
- No new database column is required for this fix.
- If your database is missing `profile_photo`, use the existing migration `d33a12fbd3c7_add_user_professional_profile_fields.py`.

```bash
# Activate your Python venv first
flask db upgrade
```

This will keep the existing `profile_photo` column as the source of truth for profile images.

Uploads folder
- Files are saved to path configured by `PROFILE_UPLOAD_FOLDER` in `config.py` (default: `<backend>/uploads/profile`).
- Ensure the folder exists (the app creates it on startup):

```bash
mkdir -p backend/uploads/profile
```

Upload rules
- Allowed extensions: `jpg`, `jpeg`, `png`, `webp`.
- Max size: `5 MB` (configurable via `.env` `MAX_PROFILE_PHOTO_SIZE`).
- Filenames: stored using UUID + secure filename to avoid collisions.

Signup flow
- `POST /api/auth/signup` still accepts JSON and multipart/form-data.
- If a file field named `profile_photo` is included, it is validated and saved to `uploads/profile` and its relative path stored in DB (`profile_photo`).
- Existing signup response is unchanged.

Login response
- `POST /api/auth/login` returns `token` and `user`.
- `user` now includes:
  - `profile_photo`: relative path saved in DB (e.g. `/uploads/profile/abc.jpg`)
  - `profile_photo_url`: full URL built from request host (e.g. `http://localhost:5000/uploads/profile/abc.jpg`)

Profile update
- Endpoint to update profile photo: use existing signup upload logic or profile endpoints if available. If you need a dedicated endpoint, we can add `PUT /api/profile/photo` (authenticated) to replace the image and delete the old file.

Frontend usage
- When the user logs in, the response `user` object includes:
  - `profile_photo`: relative image path stored in DB, e.g. `/uploads/profile/abc.jpg`
  - `profile_photo_url`: full public URL, e.g. `http://localhost:5000/uploads/profile/abc.jpg`
- In the frontend, use `profile.profile_photo_url` as the `src` for `<img>`.

Example display:
```html
<img src="{{ user.profile_photo_url }}" alt="Profile photo" />
```

Example React usage:
```js
function ProfileCard({ user }) {
  return (
    <div>
      <img
        src={user.profile_photo_url || '/images/default-avatar.png'}
        alt="Profile"
        width={120}
        height={120}
      />
      <h2>{user.full_name}</h2>
      <p>{user.email}</p>
    </div>
  );
}
```

Upload from frontend
- Send `multipart/form-data` to `POST /api/auth/signup` with a file field named `profile_photo`.
- Example form field name:
  - `profile_photo` for the image file
- If your app is separate from the backend, make sure the backend host and port are allowed by CORS and the full `profile_photo_url` is reachable from the browser.

Notes & Safety
- The changes were implemented to avoid breaking existing flows. Signup output is unchanged.
- If you prefer the DB column to be `profile_photo` only, we can keep a single column and map it consistently — current code maintains both for compatibility.

If you want, I can:
- Add the `PUT /api/profile/photo` endpoint (authenticated) to replace images and delete old files.
- Run `flask db upgrade` here if you allow me to execute commands in your environment.
