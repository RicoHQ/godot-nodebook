# Nodebook

An unofficial Godot 4.8 course: the full manual as 470 step-by-step lessons in 35 stages, with common issues, causes and fixes for each lesson.

**Site:** https://ricohq.github.io/godot-nodebook/

- **Course:** from installing Godot to two finished games, then every topic in the manual.
- **Common issues:** 844 entries (symptom, why, fix), shown inside the lesson and searchable on one page.
- **API:** all 1,112 class pages, with search across methods, properties and signals.
- GDScript and C# tabs, saved progress, light and dark themes, phone layout. No tracking.

## How it is published

Every push to `main` runs `.github/workflows/pages.yml`. It downloads the Godot docs at a fixed commit, builds the site, checks every internal link and publishes to GitHub Pages.

## Edit a common issue

Issues are plain text in `content/issues/`:

```
@getting_started/first_2d_game/03.coding_the_player   the lesson
! What you will do in this lesson                      its goal
+ How you know it worked                               a check (optional)
? What you see                                         the symptom
= Why it happens
> How to fix it
~ Choosing animations                                  show it under this heading (optional)
```

`content/stages.py` sets the order of the stages and lessons.

## Build

```sh
git clone --depth 1 --branch 4.8 https://github.com/godotengine/godot-docs
pip install -r godot-docs/requirements.txt lxml pillow      # ffmpeg is also needed
sh build.sh godot-docs dist
python3 tools/check_links.py dist
```

## Licences and credit

- Lessons and images are adapted from the [Godot documentation](https://github.com/godotengine/godot-docs) by Juan Linietsky, Ariel Manzur and the Godot community, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Pages were reordered and restyled, images were compressed, and goals, checks and common issues were added.
- The class reference is by the same authors, under the MIT licence.
- The added text is also CC BY 3.0. The site's code is MIT.
- Fonts: Recursive and Atkinson Hyperlegible Next, SIL Open Font License.

Not affiliated with the Godot Foundation.
