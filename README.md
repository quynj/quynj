<p align="center">
  <img src="./profile.gif" alt="quynj profile" width="1000" />
</p>

# GitHub Profile GIF

This project generates an animated CRT-style profile GIF using public GitHub profile data.

## Configure

Edit `config/profile.json`:

```json
{
  "github": "your-github-username",
  "language": ["Python", "TypeScript"],
  "skills": ["Backend", "Frontend"]
}
```

`github` is required. `language` and `skills` are optional lists shown in the animation. The avatar, display name, repository count, followers, and following are fetched from the GitHub API.

## Generate locally

Requires Python 3.12 or later:

```bash
python3 -m pip install -r requirements.txt
python3 src/generator.py
```

The GIF is written to `dist/profile.gif`. Public profiles can be fetched without a token. If you hit the GitHub API rate limit, set `GH_TOKEN` before running the generator.

## Publish with GitHub Actions

Edit `config/profile.json` on the `source` branch and push your changes. The workflow generates the GIF and publishes the README and GIF to `main`.
The profile README on `main` contains only the generated GIF; project documentation remains on `source`.

For automated publishing, enable Actions in the repository settings and add a repository Actions secret named `PUBLISH_TOKEN`. Use a fine-grained token restricted to this repository with **Contents: Read and write** and **Workflows: Read and write** permissions.

## Reference

Visual inspiration: [yetone](https://github.com/yetone/yetone).
