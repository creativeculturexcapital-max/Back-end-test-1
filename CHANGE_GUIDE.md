# Change guide for future-you and programmers

## Add a field safely
1. Open `backend/core/models.py`.
2. Find the model (for example, `Entity`).
3. Add the field with a clear name and help text.
4. Run `docker compose exec web python manage.py makemigrations`.
5. Review the new file in `backend/core/migrations/`.
6. Run `docker compose exec web python manage.py migrate`.
7. Run `docker compose exec web python manage.py test`.
8. Check the admin screen and commit the code plus migration to Git.

Never edit a migration that has already been applied to a shared database. Create a new migration instead. Before production changes, back up and test on a copy.
